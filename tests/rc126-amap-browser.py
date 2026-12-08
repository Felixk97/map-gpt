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
 page.evaluate("source=>new Function('location','fetch',source)({protocol:'http:',hostname:'127.0.0.1'},async()=>({ok:false}))",(root/'assets'/'amap-navigation-ui.js').read_text())
 page.evaluate('AMapNav.sync(frame())');assert page.evaluate('!window.sdkLoads')
 page.locator('#amapDriveKey').fill('a'*32);page.locator('#amapDriveCode').fill('b'*32);page.locator('#amapDriveApproved').check();page.locator('#amapDriveSetup button[type=submit]').click();assert page.locator('#amapDriveKey').input_value()=='';assert page.locator('#amapDriveCode').input_value()=='';assert page.evaluate('!window.sdkLoads')
 page.evaluate('AMapNav.sync(frame())');page.wait_for_function('AMapNav.visible');assert page.locator('#amapDriveSurface').is_visible();assert page.evaluate('maps[0].options.viewMode==="3D" && maps[0].rotation===270 && sdkLoads===1')
 page.evaluate('AMapNav.pause()');assert not page.locator('#amapDriveSurface').is_visible();assert page.evaluate('maps[0].destroyed')
 page.evaluate('AMapNav.sync(frame())');page.wait_for_function('AMapNav.visible');page.evaluate('window.dispatchEvent(new Event("offline"))');assert not page.locator('#amapDriveSurface').is_visible();assert page.locator('#amapDriveToggle').get_attribute('aria-pressed')=='false';assert not errors,errors
 b.close()
print('PASS: AMap setup, consent, deferred loading, GPS overlay, pause, and offline fallback (mock SDK).')
