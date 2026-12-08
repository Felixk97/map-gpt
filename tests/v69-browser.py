from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
import re, json
root=Path(__file__).resolve().parents[1]
fixture={'elements':[{'type':'way','nodes':[101,102,103],'tags':{'highway':'footway','name':'Test footpath'},'geometry':[{'lon':101.699,'lat':3.1},{'lon':101.7,'lat':3.1},{'lon':101.701,'lat':3.1}]}]}
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);page.set_default_timeout(6000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 html=re.sub(r'<script\b[^>]*>.*?</script>','',(root/'offline-area.html').read_text(),flags=re.S)
 page.set_content(html)
 # Simulated persistent object store for opaque-origin test environments.
 page.evaluate('''()=>{const store={};Object.defineProperty(window,'indexedDB',{configurable:true,value:{open(){let req={};queueMicrotask(()=>{req.result={close(){},transaction(){const tx={objectStore(){const done=(v)=>{const r={result:v};queueMicrotask(()=>tx.oncomplete?.());return r};return {get:k=>done(store[k]),put:(v,k)=>{store[k]=v;return done(k)},delete:k=>{delete store[k];return done(undefined)}}}};return tx}};req.onsuccess?.()});return req}}});const data={};Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>data[k]||null,setItem:(k,v)=>data[k]=v}});Object.defineProperty(navigator,'geolocation',{configurable:true,value:{watchPosition(fn){window.fakeGPS=fn;return 1},clearWatch(){}}});}''')
 page.evaluate('(fixture)=>{window.fetch=async()=>({ok:true,text:async()=>JSON.stringify(fixture)})}',fixture)
 for f in ['smart-tools.js','lanes.js','offline-nav.js','offline-area.js','area-gestures.js']:page.add_script_tag(path=str(root/'assets'/f))
 page.evaluate('''()=>OfflineNav.save(localStorage,{mode:'walk',from:'Start',to:'Finish',points:[[101.699,3.1],[101.701,3.1]]})''')
 page.add_script_tag(path=str(root/'assets'/'offline-area-ui.js'))

 page.evaluate("""()=>{window.maplibregl={Map:class{constructor(o){this.center={lng:o.center[0],lat:o.center[1]};this.width=1000;this.callbacks={};this.touchZoomRotate={disableRotation(){}};this.touchPitch={disable(){}};window.mockMap=this;queueMicrotask(()=>this.callbacks.load?.())}on(k,f){this.callbacks[k]=f}getCenter(){return this.center}unproject([x,y]){const e=document.querySelector('#areaPickerMap'),w=e.clientWidth;return {lng:this.center.lng+(x/w-.5)*this.width/.8/111195,lat:this.center.lat}}zoomIn(){this.width/=2;this.callbacks.move?.()}zoomOut(){this.width*=2;this.callbacks.move?.()}remove(){}}};let old=window.fetch;window.downloadCount=0;window.fetch=(...a)=>{window.downloadCount++;return old(...a)}}""")
 page.add_script_tag(path=str(root/'assets'/'offline-area-picker.js'))
 page.locator('#areaPickerOpen').click();page.locator('#areaPickerUse').wait_for();page.wait_for_function("!document.querySelector('#areaPickerUse').disabled");assert page.evaluate('downloadCount')==0
 page.evaluate("mockMap.width=8500;mockMap.callbacks.move()");assert page.locator('#areaPickerUse').is_disabled();page.evaluate("mockMap.width=823;mockMap.center={lng:101.7,lat:3.1};mockMap.callbacks.move()");page.locator('#areaPickerUse').click();assert page.evaluate('downloadCount')==0
 page.locator('#areaName').fill('Selected district');page.locator('#areaDownload').click();page.get_by_text('Downloaded map saved.',exact=False).wait_for();assert page.evaluate('downloadCount')==1
 # Actual pointer event handler on downloaded SVG, using two touch pointer IDs.
 page.evaluate("""()=>{let e=document.querySelector('#areaMap'),r=e.getBoundingClientRect(),send=(type,id,x,y)=>e.dispatchEvent(new PointerEvent(type,{pointerId:id,pointerType:'touch',clientX:r.left+x,clientY:r.top+y,bubbles:true}));send('pointerdown',1,100,100);send('pointerdown',2,200,100);send('pointermove',2,300,100);send('pointerup',2,300,100);send('pointerup',1,100,100)}""");assert float(page.locator('#areaMap').get_attribute('viewBox').split()[2])<1000
 page.once('dialog',lambda d:d.accept());page.locator('#areaUpdate').click();page.get_by_text('Downloaded map refreshed.',exact=True).wait_for();assert page.locator('#areaSelect option').count()==1
 page.evaluate("()=>{window.fetch=(url,opts)=>new Promise((resolve,reject)=>opts.signal.addEventListener('abort',()=>reject(new Error('aborted')),{once:true}))}");page.locator('#areaSetup > summary').click();page.locator('#areaDownload').click();page.locator('#areaCancel').click();page.get_by_text('Download cancelled. Previous maps kept.',exact=True).wait_for();assert page.locator('#areaSelect option').count()==1
 # New RC9 coverage: larger region, mode-specific picker bound, rate-limit cooldown.
 page.locator('#areaDetail').select_option('regional');page.locator('#areaPickerOpen').click();page.wait_for_function("!document.querySelector('#areaPickerUse').disabled");page.evaluate("mockMap.width=19000;mockMap.center={lng:101.7,lat:3.1};mockMap.callbacks.move()");assert page.locator('#areaPickerUse').is_enabled();page.evaluate("mockMap.width=21000;mockMap.callbacks.move()");assert page.locator('#areaPickerUse').is_disabled();page.evaluate("mockMap.width=19000;mockMap.callbacks.move()");page.locator('#areaPickerUse').click();assert int(page.locator('#areaSize').input_value())>18000
 page.evaluate("()=>{window.rateCalls=0;window.fetch=async()=>{window.rateCalls++;return {ok:false,status:429,headers:{get:()=>null}}}}")
 page.locator('#areaDownload').click();page.get_by_text('Map service busy (rate limit).',exact=False).wait_for();page.locator('#areaDownload').click();page.get_by_text('Map service cooling down.',exact=False).wait_for();assert page.evaluate('rateCalls')==1;assert page.locator('#areaSelect option').count()==1
 assert not errors,errors;b.close()
print('V69 mocked picker selection, explicit download, touch pinch, refresh, cancellation, 19 km selection and rate-limit cooldown passed')
