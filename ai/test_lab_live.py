"""Explicit live lab test. Creates one billable trial chat per account."""
import json, os, requests
url='https://omegashell.omegadn.ir/lab/phase03/'
def call(s,path,data=None,status=200):
    r=s.request('GET' if data is None else 'POST',url+path,json=data,timeout=150)
    assert r.status_code==status,(path,r.status_code)
    if r.content and status<300:
        return r.json()

if __name__=='__main__':
    clients=[]
    for name,password in json.loads(os.environ['OMEGA_TEST_USERS']).items():
        s=requests.Session()
        s.headers['Origin']='https://omegashell.omegadn.ir'
        call(s,'api/me',status=401)
        call(s,'auth/login',dict(username=name,password=password))
        account=call(s,'api/account')
        me=call(s,'api/me')
        assert me['user']==account['subject'] and me['models']==['smollm']
        print(name,'login',me['usage'],me['balance'])
        path='api/chats/'+call(s,'api/chats',{'title':'OmegaLab test'},201)['id']
        call(s,path,dict(text='hello',model='unknown'),403)
        r=s.post(url+path,json=dict(text='What is the capital of France?',model='smollm'),timeout=150)
        assert r.ok and r.text.strip(),r.status_code
        assert call(s,path)[-1]['text']==r.text
        f=call(s,'api/account')['finance']
        assert f['balance']==me['balance']-1 and f['usage']==me['usage']+1
        print(name,'history, usage, remaining',f['usage'],f['balance'])
        clients.append((s,path))
    assert len(clients)==2
    for s,path in clients:
        for other,p in clients:
            if other!=s:
                call(s,p,status=404)
        call(s,'auth/logout',{})
        call(s,'api/me',status=401)
    print('ownership and logout OK')
