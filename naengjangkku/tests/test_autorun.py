from playwright.sync_api import sync_playwright
from pathlib import Path
F=(Path(__file__).resolve().parent.parent/'index.html').as_uri()
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':390,'height':844});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(F);pg.click('text=건너뛰기');pg.evaluate("db.items.push({n:'두부',p:1800,d:addDays(day(),3),left:100,id:1,u:1});save();render()")
    pg.click('#autoBtn');pg.wait_for_timeout(2500);print('[1] 튜토리얼 표시:',pg.locator('#tour').is_visible(),pg.inner_text('.bigNum'))
    pg.wait_for_timeout(3500);print('[2] 튜토리얼 끝나고 냉장고로:',pg.locator('#tour').is_hidden())
    pg.wait_for_timeout(22000);pg.click('text=내 기록으로 돌아가기');pg.wait_for_timeout(300)
    print('[3] 내 기록 그대로:',pg.evaluate("db.items.map(x=>x.n).join()"),'| tw,tp 복원:',pg.evaluate("[tw,tp].join()"))
    # 튜토리얼 도중 끝내기
    pg.click('#autoBtn');pg.wait_for_timeout(1200);pg.evaluate("exitAuto()");pg.wait_for_timeout(300)
    print('[4] 도중 끝내기:',pg.locator('#tour').is_hidden(),pg.evaluate("db.items.map(x=>x.n).join()"),'demo',pg.evaluate('demo'))
    print('errors',errs)
