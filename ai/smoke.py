import requests, os, json, uuid
users=json.loads(os.environ['IOTA_USERS'])
a,b=list(users)[:2]
def call(user,path='',method='GET',code=200,**kwargs):
    r=requests.request(method,'http://127.0.0.1:8080/'+path,auth=(user,users[user]),timeout=150,**kwargs)
    assert r.status_code==code,(path,r.status_code,r.text[:120])
    return r
for user,other in [(a,b),(b,a)]:
    me=call(user,'api/me').json()
    for _ in range(2):
        p='api/chats/'+call(user,'api/chats','POST',201,json={}).json()['id']
    call(other,p,code=404)
    call(other,p,'DELETE',404)
    call(user,p,'PATCH',json={'title':'Example','archived':False})
    call(user,p,'POST',403,json={'model':'blocked','text':'hi'})
    h={'Idempotency-Key':uuid.uuid4().hex}
    data={'model':me['models'][0],'text':'Say hello'}
    print(call(user,p,'POST',headers=h,json=data).text)
    call(user,p,'POST',400,headers=h,json=data)
    assert len(call(user,p).json())==2
    assert call(user,'api/me').json()['usage']==me['usage']+1
call(a,'admin/data')
call(b,'admin/data',code=403)
call(a,'.git/config',code=404)
print('PASS')
