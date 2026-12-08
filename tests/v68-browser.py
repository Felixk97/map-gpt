from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
import re, json
root=Path(__file__).resolve().parents[1]
fixture={'elements':[{'type':'way','nodes':[101,102,103],'tags':{'highway':'footway','name':'Test footpath'},'geometry':[{'lon':101.699,'lat':3.1},{'lon':101.7,'lat':3.1},{'lon':101.701,'lat':3.1}]}]}
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':390,'height':844});page.set_default_timeout(6000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 html=re.sub(r'<script\b[^>]*>.*?</script>','',(root/'offline-area.html').read_text(),flags=re.S)
 page.set_content(html)
 # Simulated persistent object store for opaque-origin test environments.
 page.evaluate('''()=>{const store={};Object.defineProperty(window,'indexedDB',{configurable:true,value:{open(){let req={};queueMicrotask(()=>{req.result={close(){},transaction(){const tx={objectStore(){const done=(v)=>{const r={result:v};queueMicrotask(()=>tx.oncomplete?.());return r};return {get:k=>done(store[k]),put:(v,k)=>{store[k]=v;return done(k)},delete:k=>{delete store[k];return done(undefined)}}}};return tx}};req.onsuccess?.()});return req}}});const data={};Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>data[k]||null,setItem:(k,v)=>data[k]=v}});Object.defineProperty(navigator,'geolocation',{configurable:true,value:{watchPosition(fn){window.fakeGPS=fn;return 1},clearWatch(){}}});}''')
 page.evaluate('(fixture)=>{window.fetch=async()=>({ok:true,text:async()=>JSON.stringify(fixture)})}',fixture)
 for f in ['smart-tools.js','lanes.js','offline-nav.js','offline-area.js','area-gestures.js']:page.add_script_tag(path=str(root/'assets'/f))
 page.evaluate('''()=>OfflineNav.save(localStorage,{mode:'walk',from:'Start',to:'Finish',points:[[101.699,3.1],[101.701,3.1]]})''')
 page.add_script_tag(path=str(root/'assets'/'offline-area-ui.js'))
 page.locator('#areaManual summary').click();page.locator('#areaCentre').fill('3.1, 101.7');page.locator('#areaName').fill('First district');page.locator('#areaDownload').click();page.get_by_text('Downloaded map saved.',exact=False).wait_for()
 page.locator('#areaSetup > summary').click();page.locator('#areaName').fill('Second district');page.locator('#areaDownload').click();page.get_by_text('Downloaded map saved.',exact=False).wait_for();assert page.locator('#areaSelect option').count()==2
 page.locator('#areaSelect').select_option(index=1);assert page.locator('#areaTitle').inner_text()=='First district'
 page.locator('#areaPlan summary').click();page.locator('#areaWalkFrom').fill('3.1, 101.699');page.locator('#areaWalkTo').fill('3.1, 101.701');page.locator('#areaWalkCalc').click();assert 'Mapped pedestrian path:' in page.locator('#areaWalkStatus').inner_text();assert page.locator('#areaMap polyline').count()==2
 page.locator('#areaWalkTo').fill('3.1, 101.8');page.locator('#areaWalkCalc').click();assert 'inside downloaded coverage' in page.locator('#areaWalkStatus').inner_text();assert page.locator('#areaMap polyline').count()==1;assert page.locator('#areaSavePath').is_disabled()
 page.once('dialog',lambda d:d.accept());page.locator('#areaDelete').click();page.get_by_text('Downloaded map deleted.',exact=True).wait_for();assert page.locator('#areaSelect option').count()==1;assert page.locator('#areaTitle').inner_text()=='Second district';assert not errors,errors;b.close()
print('V68 simulated phone map library, path preview and invalid-path clearing passed (mock network and storage)')
