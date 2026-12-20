from playwright.sync_api import sync_playwright
from pathlib import Path
F=(Path(__file__).resolve().parent.parent/'index.html').as_uri()
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context(viewport={'width':390,'height':844},accept_downloads=True);pg=ctx.new_page()
    errs=[];net=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('request',lambda r:net.append(r.url) if not r.url.startswith(('file:','blob:','data:')) else None)
    pg.goto(F);pg.wait_for_timeout(300);pg.click('text=건너뛰기')
    print('[1] 추가 시트:',end=' ');pg.click('text=첫 재료 넣기');print(pg.inner_text('#sheet').replace('\n',' | ')[:120])
    pg.click('text=직접 입력하기');pg.fill('[aria-label=재료명]','두부');pg.fill('[aria-label=가격]','1800');pg.click('text=냉장고에 넣기');pg.wait_for_timeout(200)
    print('[2] 저장:',pg.evaluate("JSON.stringify(db.items.map(x=>[x.n,x.d]))"),'| localStorage:',pg.evaluate("JSON.parse(localStorage.myFood).items.length"))
    pg.click('.toMenu');print('[3] AI 버튼 없음:',pg.locator('.aiBtn').count()==0);pg.click('#tabs >> text=냉장고')
    pg.click('#tabs >> text=기록');pg.wait_for_timeout(150)
    with pg.expect_download() as d: pg.click('text=💾 백업')
    path=d.value.path();print('[4] 백업:',d.value.suggested_filename)
    with pg.expect_download() as d2: pg.click('text=캘린더 알림 받기')
    print('[5] 캘린더:',d2.value.suggested_filename)
    # 새로 열어도 남아있나
    pg.reload();pg.wait_for_timeout(300);print('[6] 새로고침 후:',pg.evaluate("db.items.map(x=>x.n).join()"),'| 튜토리얼 다시 안 뜸:',pg.locator('#tour').is_hidden())
    # 기록 지우고 백업 불러오기
    pg.evaluate("localStorage.myFood=JSON.stringify({items:[],log:[]});load()");pg.click('#tabs >> text=기록');pg.wait_for_timeout(150)
    pg.set_input_files('#restoreFile',path) if pg.locator('#restoreFile').count() else None
    if pg.locator('#restoreFile').count()==0:
        pg.evaluate("render()")
    pg.wait_for_selector('#sheet[open]');pg.click('text=백업으로 바꾸기');pg.wait_for_timeout(200)
    print('[7] 복원:',pg.evaluate("db.items.map(x=>x.n).join()"))
    pg.click('#tabs >> text=냉장고');pg.click('#autoBtn');pg.wait_for_timeout(26000);pg.click('text=내 기록으로 돌아가기');pg.wait_for_timeout(200)
    print('[8] 자동 진행 후 내 기록:',pg.evaluate("db.items.map(x=>x.n).join()"))
    pg.screenshot(path='/tmp/njk_shot.png',full_page=True)
    print('외부 요청:',net);print('errors',errs)
