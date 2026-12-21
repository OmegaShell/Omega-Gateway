import os,json
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium')
    user,password=next(iter(json.loads(os.environ['IOTA_USERS']).items()))
    page=browser.new_page(http_credentials=dict(username=user,password=password))
    page.set_default_timeout(45000)
    page.goto('http://127.0.0.1:8080/')
    with page.expect_response(lambda r:r.request.method=='POST' and '/api/chats/' in r.url) as pending:
        page.fill('.prompt input','Say hello')
        page.press('.prompt input','Enter')
    response=pending.value
    assert response.status==200
    page.locator("#log article:not(.user) span span").first.wait_for()
    answer=page.request.get(response.url).json()[-1]["text"]
    page.locator("#log").get_by_text(answer[:12]).first.wait_for()
    assert answer.strip()
    print(answer)
    page.locator('omega-agent-chat a').click()
    page.wait_for_url('**/ai.html')
    page.reload()
    page.locator('#log').get_by_text(answer[:12]).first.wait_for()
    print('PASS')
    browser.close()
