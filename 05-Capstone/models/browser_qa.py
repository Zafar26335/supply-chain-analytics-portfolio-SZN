from playwright.sync_api import sync_playwright
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as w:
 b=w.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(p.read_text(),wait_until='load');page.wait_for_selector('.hero');page.screenshot(path='lucky_preview.png',full_page=False)
 print('baseline',page.evaluate('(()=>{let s=model();return [s.stockouts.length,s.high.length,s.replenish,s.exposure,s.inv,s.release,s.fill]})()'))
 for k in ['company','demand','inventory','procurement','network','risk','ml','scenario','finance','boardroom','method']:
  page.evaluate(f"go('{k}')"); assert page.locator('#app .card').count()>0,k
 for k in ['demand','lead','reduce','delay','five']:
  page.evaluate("go('scenario');preset('"+k+"')"); print(k,page.evaluate('(()=>{let s=model();return [s.stockouts.length,s.high.length,s.replenish,s.exposure,s.inv,s.release,s.fill,state.poFilter,poFilter(s).length]})()'))
 page.evaluate("go('inventory');reset();plant('Karachi')"); assert page.locator('#inv tbody tr').count()==12
 page.locator('input[type=search]').fill('coal');assert page.locator('#inv tbody tr').count()==2
 page.evaluate("go('ml');plant('All');state.poFilter='Top five';render()");assert page.locator('#po tbody tr').count()==5
 with page.expect_download() as d:page.get_by_role('button',name='Export risk register').click()
 print('download',d.value.suggested_filename,'errors',errors);assert not errors
 b.close()
