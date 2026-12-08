"""Real setup markup and UI controller with mocked AMap SDK. No provider calls."""
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]; soup=BeautifulSoup((root/'index.html').read_text(),'html.parser')
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox'])
 page=b.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content('<div class="map-wrap" style="position:relative;height:600px">'+str(soup.select_one('#amapDriveSurface'))+'</div>'+''.join(str(soup.select_one('#'+i)) for i in ['amapDriveSetup','amapDriveToggle','amapDriveNotice']))
 page.add_style_tag(content=next(x.get_text() for x in soup.find_all("style") if "#amapDriveSurface{" in x.get_text()))
 # Intercept SDK insertion without transmitting any request; fake credentials only.
 page.add_script_tag(content='''window.SmartHooks={active:()=>false};window.maps=[];const original=document.head.append.bind(document.head);document.head.append=function(s){if(s.src?.startsWith('https://sg-webapi.opnavi.com/')){window.sdkLoads=(window.sdkLoads||0)+1;if(window.sdkLoads===1){setTimeout(()=>s.onerror(),0);return;}window.AMap={Map:class{constructor(id,o){this.options=o;this.events={};maps.push(this);setTimeout(()=>this.events.complete?.(),10)}on(n,f){this.events[n]=f}add(){}remove(){}setZoomAndCenter(z,p){this.position=p}setRotation(r){this.rotation=r}destroy(){this.destroyed=true}},Polyline:class{},Marker:class{setPosition(){}}};setTimeout(()=>s.onload(),0);return;}return original(s)};window.testRoute={provider:'AMap',geometry:{coordinates:[[101.7,3.1],[101.71,3.11]]}};window.frame=()=>({route:testRoute,point:[101.7,3.1],bearing:90,zoom:17,time:Date.now()});''')
 page.add_script_tag(path=str(root/'assets'/'amap-navigation.js'))
 # Mock the local origin and response because this environment disallows loopback navigation.
 page.evaluate("""source=>{new Function('location','fetch',source)({protocol:'http:',hostname:'127.0.0.1'},async(url,opts)=>{if(url!=='/__local-grid/amap-display'||opts.method!=='POST'||opts.cache!=='no-store'||opts.headers['X-Marauder-Local']!=='amap-display')throw Error('Incorrect config request');return {ok:true,json:async()=>({enabled:true,key:'a'.repeat(32),code:'b'.repeat(32)})}})}""",(root/'assets'/'amap-navigation-ui.js').read_text())
 page.wait_for_function('document.getElementById("amapDriveToggle").getAttribute("aria-pressed")==="true"')
 assert page.evaluate('!window.sdkLoads')
 page.evaluate('AMapNav.sync({...frame(),route:{...testRoute,provider:"OSRM"}})');assert page.evaluate('!window.sdkLoads')
 page.evaluate('AMapNav.sync(frame())');page.wait_for_function('sdkLoads===1 && document.getElementById("amapDriveNotice").textContent.includes("unavailable")');assert not page.locator('#amapDriveSurface').is_visible()
 page.locator('#amapDriveToggle').click();page.evaluate('AMapNav.sync(frame())');page.wait_for_function('AMapNav.visible');assert page.evaluate('sdkLoads===2')
 page.locator('#amapDriveToggle').click();assert not page.locator('#amapDriveSurface').is_visible();assert not errors,errors
 page.locator('#amapDiagnostics summary').click();page.locator('#amapDiagnosticRefresh').click();assert 'Standard map' in page.locator('#amapDiagnosticText').inner_text();assert 'SDK loaded' in page.locator('#amapDiagnosticText').inner_text();assert page.evaluate('sdkLoads===2')
 b.close()
print('PASS: failed SDK download retains standard map and can be retried explicitly (mock SDK).')
