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
 p.evaluate('''code=>{const Original=Worker;window.workerCount=0;window.Worker=function(){workerCount++;const url=URL.createObjectURL(new Blob([code],{type:'text/javascript'}));const w=new Original(url);URL.revokeObjectURL(url);if(workerCount===2){window.delayedWorker=w;const wrapper={terminate(){window.replacementTerminated=true;w.terminate()},postMessage(m){w.postMessage(m)}};w.onmessage=e=>{window.delayedResult=()=>wrapper.onmessage?.(e)};w.onerror=e=>wrapper.onerror?.(e);return wrapper;}return w;};window.fetch=()=>{throw Error('Unexpected network')};}''',worker)
 p.evaluate('''()=>{let coords=Array.from({length:9},(_,i)=>[Number((101.7+i*.001).toFixed(6)),3.1]);let chunks=coords.slice(0,-1).map((p,i)=>({id:'s'+i,center:[(p[0]+coords[i+1][0])/2,3.1],size:500}));let areas=chunks.map((c,i)=>OfflineArea.normalize({elements:[{type:'way',id:i+1,nodes:[i+1,i+2],tags:{highway:'residential',name:'Road '+i},geometry:[coords[i],coords[i+1]].map(([lon,lat])=>({lon,lat}))},{type:'node',id:100+i,lon:coords[i][0],lat:coords[i][1],tags:{amenity:'clinic',name:i===0?'Start clinic':'Clinic '+i}},...(i===7?[{type:'node',id:999,lon:coords[8][0],lat:coords[8][1],tags:{amenity:'clinic',name:'End clinic'}}]:[])]},c.center,c.size,c.id));window.viewer=RegionalView.mount(document.querySelector('#regionMapView'),{pack:{name:'Eight sections',sourceDate:'2026-11-30',chunks},chunks,read:async c=>areas[Number(c.id.slice(1))]});}''')
 p.locator('#regionRouteTools summary').click()
 for name,button in [('Start clinic','#regionRouteStart'),('End clinic','#regionRouteEnd')]:
  p.locator('#regionQuery').fill(name);p.locator('#regionFind').click();p.locator('#regionResults button').first.click();p.locator(button).click()
 p.locator('#regionRouteCalculate').click();p.wait_for_function("document.querySelector('#regionRouteStatus').textContent.includes('km mapped roads')")
 assert p.locator('#regionSavedRoute').input_value()=='preview';assert p.evaluate('workerCount')==1;original_endpoints=p.locator('#regionRouteEndpoints').inner_text()
 # The shared route progress must remain visible even with route planning closed.
 p.locator('#regionRouteTools summary').click()
 p.evaluate("""()=>{Object.defineProperty(navigator,'geolocation',{configurable:true,value:{watchPosition:cb=>{window.gpsCB=cb;return 1;},clearWatch:()=>{window.gpsCB=null;}}});window.emitFix=(lon,stamp,accuracy=5)=>gpsCB({coords:{longitude:lon,latitude:3.1,accuracy,speed:0},timestamp:stamp});}""")
 p.locator('#regionGPS').click()
 p.evaluate('window.originalCentre=viewer.view().center;emitFix(101.701,Date.now()-9000,90)')
 assert p.evaluate('JSON.stringify(viewer.view().center)===JSON.stringify(originalCentre)')
 p.evaluate('emitFix(101.701,Date.now()-8500)')
 assert p.locator('#regionTrackProgress').is_visible()
 assert 'remaining mapped distance' in p.locator('#regionTrackStatus').inner_text()
 p.wait_for_function("document.querySelector('#regionGpsStatus').textContent==='GPS update expired'",timeout=3500)
 assert not p.locator('#regionTrackProgress').is_visible()
 assert p.locator('#regionReplanHere').is_disabled()
 p.evaluate('window.recoveryStart=Date.now();emitFix(101.702,recoveryStart)')
 assert not p.locator('#regionTrackProgress').is_visible()
 assert 'GPS recovering' in p.locator('#regionGpsStatus').text_content(), (p.locator('#regionGpsStatus').text_content(),errors)
 p.evaluate('emitFix(101.702,recoveryStart+10)')
 assert not p.locator('#regionTrackProgress').is_visible()
 p.wait_for_timeout(1100)
 p.evaluate('emitFix(101.702,Date.now())')
 assert p.locator('#regionTrackProgress').is_visible()
 assert not errors,errors
 b.close()
print('PASS: progress outside planner, poor first fix ignored for centring, aged fix expires on capture timestamp, fresh GPS restores progress.')
