from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for w,mode in [(390,'dark'),(1300,'light')]:
  page=b.new_page(viewport={'width':w,'height':850},color_scheme=mode)
  def route(r):
   if r.request.url.endswith('/admin/data'):
    return r.fulfill(json=dict(users=[dict(user='foo'),dict(user='bar')],models=['abc'],events=[dict(action='test',time='now',user='foo')],links={'ok':'https://example.org','bad':'javascript:alert(1)'}))
   if r.request.url.endswith('/admin'):
    return r.fulfill(path='admin.html',content_type='text/html')
   r.abort()
  page.route('**/*',route)
  page.goto('https://example.test/admin')
  page.locator('#query').fill('foo',timeout=2500)
  assert page.locator('#users tr').count()==1 and page.locator('a').count()==1
  assert page.evaluate("document.body.scrollWidth <= innerWidth")
  page.route('**/admin/data',lambda r:r.fulfill(status=403))
  page.locator('#reload').click()
  page.locator('main').wait_for(state='hidden')
  print(w,mode,'OK')
