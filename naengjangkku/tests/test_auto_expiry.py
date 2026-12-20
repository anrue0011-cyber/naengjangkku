from playwright.sync_api import sync_playwright
from pathlib import Path
F=(Path(__file__).resolve().parent.parent/'index.html').as_uri()
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':390,'height':844});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(F);pg.click('text=건너뛰기');pg.click('text=첫 재료 넣기');pg.click('text=직접 입력하기')
    d=lambda:pg.input_value('[aria-label="소비·유통기한"]');tag=lambda:(pg.locator('.autoTag').is_visible() and pg.inner_text('.autoTag'))
    print('오늘',pg.evaluate('day()'))
    pg.fill('[aria-label=재료명]','두부');print('[1] 두부 →',d(),tag())
    pg.fill('[aria-label=재료명]','우유');print('[2] 우유로 고치면 →',d(),tag())
    pg.fill('[aria-label=재료명]','라이스페이퍼');print('[3] 사전에 없음 →',d(),tag())
    pg.fill('[aria-label="소비·유통기한"]','2027-03-01');pg.fill('[aria-label=재료명]','두부');print('[4] 직접 고친 뒤 이름 바꿔도 →',d(),tag())
    pg.click('text=＋ 한 줄 더');rows=pg.locator('#entries .entry');r2=rows.nth(1)
    r2.locator('[aria-label=재료명]').fill('대파');print('[5] 둘째 줄 대파 →',r2.locator('[aria-label="소비·유통기한"]').input_value())
    pg.click('text=냉장고에 넣기');pg.wait_for_timeout(200)
    print('[6] 저장:',pg.evaluate("JSON.stringify(db.items.map(x=>[x.n,x.d,!!x.auto]))"))
    pg.click('.row >> nth=0');pg.click('text=다 먹었어요');pg.click('.fab');pg.click('.fav button >> nth=0');pg.click('#favGo');pg.wait_for_timeout(100)
    print('[7] 다시 산 재료 바로 채움:',pg.input_value('[aria-label=재료명]'),d(),tag())
    print('errors',errs)
