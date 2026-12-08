from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
from bs4 import BeautifulSoup
root=Path(__file__).resolve().parents[1]
fixture='<html><body><style>canvas{width:100%;height:350px}</style>'+str(BeautifulSoup((root/'offline-area.html').read_text(),'html.parser').find(id='regionMapView'))+'</body></html>'
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':1100,'height':900});p.set_default_timeout(12000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(fixture)
 for js in ['smart-tools','offline-area','regional-route','regional-rehearsal','regional-progress','regional-view']:p.add_script_tag(path=str(root/'assets'/f'{js}.js'))
 # In-memory worker fixture, using the actual engine and handler without network or origin dependency.
 worker='\n'.join((root/'assets'/f'{n}.js').read_text() for n in ['smart-tools','offline-area','regional-route'])+'\n'+(root/'assets/regional-route-worker.js').read_text().replace("importScripts('smart-tools.js','offline-area.js','regional-route.js');",'')
 p.evaluate('''code=>{const Original=Worker;window.workerCount=0;window.Worker=function(){workerCount++;const url=URL.createObjectURL(new Blob([code],{type:'text/javascript'}));const w=new Original(url);URL.revokeObjectURL(url);if(workerCount===4){const wrapper={terminate(){window.cancelled=true;w.terminate()},postMessage(m){w.postMessage(m)}};w.onmessage=e=>{window.late=()=>wrapper.onmessage?.(e)};w.onerror=e=>wrapper.onerror?.(e);return wrapper;}return w;};window.fetch=()=>{throw Error('Unexpected network')};}''',worker)
 p.add_script_tag(path=str(root/'tests/rc47-fixture.js'))
 p.evaluate("""()=>{const f=detourFixture(RegionalRoute,RegionalView,OfflineArea);window.viewer=RegionalView.mount(document.querySelector('#regionMapView'),{pack:{name:'108 sections',sourceDate:'2026-11-30',chunks:f.grid},chunks:f.grid,read:async c=>f.areas[+c.id]});}""")
 p.locator('#regionRouteTools summary').click()
 for name,button in [('Start clinic','#regionRouteStart'),('End clinic','#regionRouteEnd')]:
  p.locator('#regionQuery').fill(name);p.locator('#regionFind').click();p.locator('#regionResults button').first.click();p.locator(button).click()
 p.locator('#regionRouteCalculate').click();p.wait_for_function("document.querySelector('#regionRouteStatus').textContent.includes('km mapped roads')")
 assert p.locator('#regionSavedRoute').input_value()=='preview';assert p.evaluate('workerCount')==2;assert 'Alternative corridor' in p.locator('#regionRouteStatus').inner_text()
 p.locator('#regionRouteCalculate').click();p.wait_for_function("typeof late==='function'");p.locator('#regionRouteCancel').click();p.evaluate('late()');assert p.evaluate('cancelled');assert 'cancelled' in p.locator('#regionRouteStatus').inner_text();assert p.locator('#regionSavedRoute').input_value()!='preview';assert not errors,errors
 b.close()
print('PASS: actual worker retries alternative corridor, cancels pending alternative and rejects stale result; synthetic 108-section road graph.')
