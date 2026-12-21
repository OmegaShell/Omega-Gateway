import os, json, sqlite3, uuid, re, mimetypes, threading, logging
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
import iota, phi, engine

root = Path(os.getenv('PUBLIC','rpcnode.ir')).resolve()
models = os.getenv('MODELS','smollm').split(',')
db = os.getenv('CHAT_DB','chat.sqlite')
busy = set()
lock = threading.Lock()

def connect():
    c = sqlite3.connect(db,timeout=10)
    c.row_factory = sqlite3.Row
    return c

with connect() as c:
    c.executescript("""
    CREATE TABLE IF NOT EXISTS chats(id TEXT PRIMARY KEY,user TEXT,title TEXT,category TEXT,archived INTEGER);
    CREATE TABLE IF NOT EXISTS messages(chat TEXT,role TEXT,text TEXT);
    CREATE TABLE IF NOT EXISTS events(user TEXT,action TEXT,time TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS pending(id TEXT PRIMARY KEY,user TEXT,model TEXT,stats TEXT);
    """)

def replay():
    with connect() as c:
        for row in c.execute('SELECT * FROM pending WHERE stats IS NOT NULL'):
            phi.settle(row['user'],row['id'],row['model'],json.loads(row['stats']))
            c.execute('DELETE FROM pending WHERE id=?',(row['id'],))

class Handler(BaseHTTPRequestHandler):
    sent = False
    def reply(self,value,status=200,mime='application/json'):
        data = value if isinstance(value,bytes) else json.dumps(value).encode()
        self.send_response(status)
        if status==401 and not os.getenv('IOTA_ISSUER'):
            self.send_header('WWW-Authenticate','Basic realm="Omega"')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.sent=True
        self.wfile.write(data)

    def route(self):
        p=urlsplit(self.path).path
        method=self.command
        get=method=='GET'
        authorization=self.headers.get('Authorization','')
        web=os.getenv('OMEGA_WEB')=='1'
        if web:
            import accounts
            authorization=accounts.session(self,p)
            if not authorization: return
        elif os.getenv('LAB_PRIVATE') == '1':
            if not iota.authenticate(self.headers.get('Authorization','')):
                return self.reply({},401)
        if p=='/health' and get:
            return self.reply({'alive':True})
        if get and not p.startswith(('/api','/admin')):
            file=(root/p.lstrip('/')).resolve()
            if file.is_dir(): file=(file/'index.html').resolve()
            if file.is_relative_to(root) and file.is_file() and not any(x.startswith('.') for x in file.relative_to(root).parts):
                return self.reply(file.read_bytes(),mime=mimetypes.guess_type(file)[0] or 'application/octet-stream')
            return self.reply({},404)
        if not get and not web:
            if self.headers.get('Sec-Fetch-Site','same-origin')!='same-origin' or self.headers.get('Origin', 'http://'+self.headers['Host']).split('://')[-1]!=self.headers['Host']:
                return self.reply({},403)
        u=iota.authenticate(authorization)
        if not u: return self.reply({},401)
        admin=p in ('/admin','/admin/data')
        if not iota.allowed(u,'product','admin' if admin else 'ai'): raise PermissionError()
        allowed=[m for m in models if iota.allowed(u,'model',m)]
        size=int(self.headers.get('Content-Length',0))
        if not 0<=size<=65536: return self.reply({},413)
        body=json.loads(self.rfile.read(size)) if size else {}
        if not isinstance(body,dict): raise ValueError()
        if web and p=='/api/account' and method in ('GET','POST'):
            return accounts.account(self,u,body)
        with connect() as c:
            def rows(sql,*args): return list(map(dict,c.execute(sql,args)))
            def audit(action): c.execute('INSERT INTO events(user,action) VALUES (?,?)',(u,action))
            if admin and get:
                audit('admin read')
                if p=='/admin': return self.reply(Path(__file__).with_name('admin.html').read_bytes(),mime='text/html; charset=utf-8')
                users=rows('SELECT user,count(*) chats FROM chats GROUP BY user')
                for x in users: x.update(phi.account(x['user']))
                return self.reply(dict(users=users,models=models,events=rows('SELECT * FROM events ORDER BY rowid DESC LIMIT 100'),links=json.loads(os.getenv('ADMIN_LINKS','{}'))))
            if p=='/api/me' and get:
                return self.reply(dict(user=u,models=allowed,**phi.account(u)))
            if p=='/api/chats':
                if get: return self.reply(rows('SELECT * FROM chats WHERE user=? ORDER BY rowid DESC',u))
                if method!='POST': return self.reply({},405)
                key=uuid.uuid4().hex
                c.execute('INSERT INTO chats VALUES(?,?,?,?,0)',(key,u,str(body.get('title') or 'Omega AI')[:120],str(body.get('category',''))[:60]))
                audit('create')
                return self.reply(rows('SELECT * FROM chats WHERE id=?',key)[0],201)
            if not re.fullmatch('/api/chats/[a-f0-9]{32}',p): return self.reply({},404)
            key=p.split('/')[-1]
            with lock:
                if key in busy and not get: return self.reply({},409)
                if not rows('SELECT id FROM chats WHERE id=? AND user=?',key,u): return self.reply({},404)
                history=rows('SELECT role,text FROM messages WHERE chat=? ORDER BY rowid',key)
                if get: return self.reply(history)
                if method=='DELETE':
                    c.execute('DELETE FROM messages WHERE chat=?',(key,))
                    c.execute('DELETE FROM chats WHERE id=?',(key,))
                    audit('delete')
                    c.commit()
                    return self.reply({})
                if method=='PATCH':
                    for field in ('title','category','archived'):
                        if field in body:
                            v=int(bool(body[field])) if field=='archived' else str(body[field])[:120]
                            c.execute(f'UPDATE chats SET {field}=? WHERE id=?',(v,key))
                    audit('update')
                    c.commit()
                    return self.reply(rows('SELECT * FROM chats WHERE id=?',key)[0])
                model=body.get('model')
                if model not in allowed: raise PermissionError()
                prompt=body['text'].strip()
                if not prompt: raise ValueError()
                busy.add(key)
            try:
                rid=self.headers.get('Idempotency-Key') or uuid.uuid4().hex
                if not re.fullmatch('[a-zA-Z0-9_-]{8,80}',rid): raise ValueError()
                if not phi.reserve(u,rid,model): raise PermissionError()
                c.execute('INSERT INTO pending VALUES(?,?,?,NULL)',(rid,u,model))
                c.commit()
                stats=None
                answer=''
                try:
                    for part in engine.stream(u,key,model,history+[dict(role='user',text=prompt)]):
                        if isinstance(part,dict):
                            stats=part
                            continue
                        if not self.sent:
                            self.send_response(200)
                            self.send_header('Content-Type','text/plain; charset=utf-8')
                            self.send_header('Cache-Control','no-store')
                            self.send_header('X-Request-ID',rid)
                            self.end_headers()
                            self.sent=True
                        answer+=part
                        self.wfile.write(part.encode())
                    if not answer or stats is None: raise RuntimeError()
                    c.executemany('INSERT INTO messages VALUES(?,?,?)',[(key,'user',prompt),(key,'assistant',answer)])
                    audit('reply '+rid)
                finally:
                    c.execute('UPDATE pending SET stats=? WHERE id=?',(json.dumps(stats),rid))
                    c.commit()
                    replay()
            finally:
                with lock: busy.remove(key)

    def do_GET(self):
        try: return self.route()
        except PermissionError: status=403
        except (ValueError,KeyError,AttributeError): status=400
        except Exception as e:
            logging.error('%s',type(e).__name__)
            status=502
        if not self.sent: self.reply({'error':status},status)
    do_POST=do_PATCH=do_DELETE=do_GET

if __name__=='__main__':
    replay()
    ThreadingHTTPServer((os.getenv('BIND','127.0.0.1'),int(os.getenv('PORT','8080'))),Handler).serve_forever()
