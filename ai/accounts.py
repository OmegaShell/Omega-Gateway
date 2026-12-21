"""Browser facade for the isolated OmegaLab realm."""
import json, os, secrets, sqlite3, time, threading
from http.cookies import SimpleCookie
from pathlib import Path
import iota, phi

sessions = {}
lock = threading.RLock()
prefix = '/lab/phase03/'
cookie = 'omega03session'
origin = 'https://omegashell.omegadn.ir'


def reply_session(h, sid, status=200):
    h.send_response(status)
    ttl = 870 if sid else 0
    h.send_header('Set-Cookie', f'{cookie}={sid}; Max-Age={ttl}; Path={prefix}; Secure; HttpOnly; SameSite=Lax')
    h.send_header('Cache-Control','no-store')
    h.end_headers()
    h.sent = True


def session(h, path):
    source = h.headers.get('Origin')
    same_site = h.headers.get('Sec-Fetch-Site') == 'same-origin'
    fallback = source is None and same_site and h.headers.get('X-Omega-Lab') == '1'
    if h.command != 'GET' and source != origin and not fallback:
        raise PermissionError()
    c = SimpleCookie()
    c.load(h.headers.get('Cookie',''))
    sid = c[cookie].value if cookie in c else ''
    with lock:
        for k in list(sessions):
            if sessions[k]['until'] < time.time():
                sessions.pop(k)
        item = sessions.get(sid)
    if path == '/auth/login' and h.command == 'POST':
        data = body(h)
        try:
            token = iota.password_login(data['username'],data['password'])
        except (OSError, ValueError, KeyError):
            return reply_session(h,'',401)
        auth = 'Bearer '+token['access_token']
        user = iota.authenticate(auth)
        if not user or not iota.allowed(user,'product','ai'):
            raise PermissionError()
        new = secrets.token_urlsafe(32)
        with lock:
            sessions.pop(sid,None)
            sessions[new] = dict(auth=auth, refresh=token['refresh_token'], user=user,
                name=data['username'], until=time.time()+min(870,token['expires_in']),
                device=h.headers.get('User-Agent','')[:100], ref=secrets.token_hex(10))
        return reply_session(h,new)
    if not item:
        if h.command == 'GET' and not path.startswith('/api/'):
            return h.reply(Path(__file__).with_name('login.html').read_bytes(),mime='text/html; charset=utf-8')
        return h.reply({},401)
    if h.command == 'GET' and not path.startswith(('/api','/admin')):
        return item['auth']
    if path == '/auth/logout' and h.command == 'POST':
        with lock:
            sessions.pop(sid,None)
        try:
            iota.end_session(item['refresh'])
        finally:
            reply_session(h,'')
        return
    h.session = item
    return item['auth']


def body(h):
    size = int(h.headers.get('Content-Length',0))
    if not 0 < size <= 4096:
        raise ValueError()
    return json.loads(h.rfile.read(size))


def account(h, user, data):
    item=h.session
    with lock:
        if h.command == 'POST' and 'revoke' in data:
            for k,v in list(sessions.items()):
                if v['user']==user and v['ref']==data['revoke'] and v!=item:
                    sessions.pop(k)
                    iota.end_session(v['refresh'])
        devices=[dict(device=v['device'],ref=v['ref'],current=v==item,until=v['until'])
                 for v in sessions.values() if v['user']==user]
    with sqlite3.connect(os.environ['CHAT_DB']) as c:
        c.execute('CREATE TABLE IF NOT EXISTS profiles(subject TEXT PRIMARY KEY, name TEXT, lang TEXT, wallet TEXT)')
        if h.command=='POST' and 'name' in data:
            import re
            wallet=data.get('wallet','')
            if wallet and not re.fullmatch('0x[a-fA-F0-9]{40}',wallet):
                raise ValueError()
            c.execute('INSERT OR REPLACE INTO profiles VALUES(?,?,?,?)',
                (user,str(data['name'])[:60],data['lang'] if data['lang'] in ['fa','en','ar'] else 'fa',wallet))
        profile=c.execute('SELECT name,lang,wallet FROM profiles WHERE subject=?',(user,)).fetchone()
    return h.reply(dict(username=item['name'],subject=user,profile=profile or [item['name'],'fa',''],
        sessions=devices,finance=phi.statement(user,h.command=='POST' and data.get('claim') is True)))
