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
 page.add_script_tag(content='''window.SmartHooks={active:()=>false};window.maps=[];const original=document.head.append.bind(document.head);document.head.append=function(s){if(s.src?.startsWith('https://sg-webapi.opnavi.com/')){window.sdkLoads=(window.sdkLoads||0)+1;window.AMap={Map:class{constructor(id,o){this.options=o;this.events={};maps.push(this);setTimeout(()=>this.events.complete?.(),10)}on(n,f){this.events[n]=f}add(){}remove(){}setZoomAndCenter(z,p){this.position=p}setRotation(r){this.rotation=r}destroy(){this.destroyed=true}},Polyline:class{},Marker:class{setPosition(){}}};setTimeout(()=>s.onload(),0);return;}return original(s)};window.testRoute={provider:'AMap',geometry:{coordinates:[[101.7,3.1],[101.71,3.11]]}};window.frame=()=>({route:testRoute,point:[101.7,3.1],bearing:90,zoom:17,time:Date.now()});''')
 page.add_script_tag(path=str(root/'assets'/'amap-navigation.js'))
 # Mock hosted origin, no real provider traffic. Start offline and reconnect.
 page.evaluate("""source=>{window.net={onLine:false};window.configCalls=0;new Function('location','fetch','navigator',source)({protocol:'https:',hostname:'map.example.test',origin:'https://map.example.test'},async(url,opts)=>{configCalls++;if(url!=='/.netlify/functions/amap-config'||opts.method!=='POST'||opts.cache!=='no-store'||opts.headers['X-Marauder-Hosted']!=='amap')throw Error('Incorrect config request');return {ok:true,json:async()=>({enabled:true,searchEnabled:true,key:'a'.repeat(32),serviceHost:'https://map.example.test/_AMapService'})}},net)}""",(root/'assets'/'amap-navigation-ui.js').read_text())
 assert page.evaluate('configCalls===0');assert not page.locator('#amapDriveKey').is_visible();assert not page.locator('#amapDriveSetup button[type=submit]').is_visible()
 page.evaluate('net.onLine=true;window.dispatchEvent(new Event("online"))')
 page.wait_for_function('document.getElementById("amapDriveToggle").getAttribute("aria-pressed")==="true"')
 assert page.evaluate('!window.sdkLoads')
 page.evaluate('AMapNav.sync({...frame(),route:{...testRoute,provider:"OSRM"}})');assert page.evaluate('!window.sdkLoads')
 page.evaluate('AMapNav.sync(frame())');page.wait_for_function('AMapNav.visible');assert page.locator('#amapDriveSurface').is_visible();assert page.evaluate('sdkLoads===1 && configCalls===1 && AMapHostedSearchEnabled && _AMapSecurityConfig.serviceHost==="https://map.example.test/_AMapService" && !("securityJsCode" in _AMapSecurityConfig)')
 page.evaluate('window.dispatchEvent(new Event("offline"))');assert not page.locator('#amapDriveSurface').is_visible();assert page.locator('#amapDriveToggle').get_attribute('aria-pressed')=='true'
 page.evaluate('AMapNav.sync(frame())');page.wait_for_function('AMapNav.visible');assert page.evaluate('sdkLoads===1')
 page.locator('#amapDriveToggle').click();assert not page.locator('#amapDriveSurface').is_visible();page.evaluate('AMapNav.sync(frame())');assert not page.locator('#amapDriveSurface').is_visible();assert not errors,errors
 b.close()
print('PASS: hosted configuration after reconnect, hidden credentials, proxy-based SDK configuration, fallback and override (mock SDK).')
