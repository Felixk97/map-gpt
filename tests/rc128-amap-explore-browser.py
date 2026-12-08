"""Exercise shipped Explore UI and shared SDK with synthetic map, API and origin; no network."""
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]; soup=BeautifulSoup((root/'index.html').read_text(),'html.parser')
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);page=b.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 ids=['amapExploreSurface','amapExploreSwitch','amapDriveSurface','toggle3d','onlineTerrain','onlineReliefStatus','amapDriveSetup','amapDriveToggle','amapDriveNotice'];page.set_content('<div class="map-wrap" style="position:relative;height:400px">'+''.join(str(soup.select_one('#'+i)) for i in ids)+'</div>')
 for style in soup.find_all('style'):
  if '#amapExploreSurface{' in style.get_text() or '#amapDriveSurface{' in style.get_text():page.add_style_tag(content=style.get_text())
 page.add_script_tag(content='''window.mode='explore';window.cam={center:[101.7,3.1],zoom:12};window.AMapExploreHooks={eligible:()=>mode==='explore',readCamera:()=>cam,writeCamera:c=>{cam=c;AMapExploreUI.fromStandard()}};window.SmartHooks={active:()=>false};window.maps=[];const original=document.head.append.bind(document.head);document.head.append=function(s){if(s.src?.startsWith('https://sg-webapi.opnavi.com/')){window.sdkLoads=(window.sdkLoads||0)+1;window.AMap={Map:class{constructor(id,o){this.id=id;this.c=o.center;this.z=o.zoom;this.events={};this.markers=new Set;maps.push(this);setTimeout(()=>this.events.complete?.(),10)}on(n,f){this.events[n]=f}add(m){for(let x of [].concat(m))this.markers.add(x)}remove(m){for(let x of [].concat(m))this.markers.delete(x)}getCenter(){return {lng:this.c[0],lat:this.c[1]}}getZoom(){return this.z}setZoomAndCenter(z,p){this.z=z;this.c=p;this.events.moveend?.()}setFeatures(f){this.features=f}setPitch(p){this.pitch=p}setRotation(r){this.rotation=r}destroy(){this.destroyed=true}},Polyline:class{},Marker:class{constructor(o){this.options=o}setPosition(){}}};setTimeout(()=>s.onload(),0);return;}return original(s)};window.testRoute={provider:'AMap',geometry:{coordinates:[[101.7,3.1],[101.71,3.11]]}};window.frame=()=>({route:testRoute,point:[101.7,3.1],bearing:90,zoom:17,time:Date.now()});''')
 for f in ['amap-explore.js','amap-explore-ui.js','amap-navigation.js']:page.add_script_tag(path=str(root/'assets'/f))
 assert not page.locator('#amapExploreSurface').is_visible();assert page.evaluate('!window.sdkLoads')
 page.evaluate('AMapExploreUI.add("p",{coord:[101.7,3.1],color:"blue",popupText:"KLCC"})')
 page.evaluate("""source=>{new Function('location','fetch',source)({protocol:'http:',hostname:'127.0.0.1'},async()=>({ok:true,json:async()=>({enabled:true,key:'a'.repeat(32),code:'b'.repeat(32)})}))}""",(root/'assets'/'amap-navigation-ui.js').read_text())
 page.wait_for_function('AMapExploreUI.visible');assert page.locator('#amapExploreSurface').is_visible();assert page.evaluate('maps[0].markers.size===1 && sdkLoads===1')
 page.evaluate('cam={center:[101.8,3.2],zoom:15};AMapExploreUI.fromStandard()');assert page.evaluate('maps[0].c[0]===101.8')
 page.evaluate('maps[0].c=[101.9,3.3];maps[0].events.moveend()');assert page.evaluate('cam.center[0]===101.9')
 page.evaluate('AMapExploreUI.toggleBuildings()');assert page.evaluate('maps[0].pitch===50 && maps[0].features.includes("building") && maps[0].z===17')
 page.evaluate('AMapExploreUI.remove("p")');assert page.evaluate('maps[0].markers.size===0')
 page.evaluate('mode="drive";AMapExploreUI.refresh();AMapNav.sync(frame())');page.wait_for_function('AMapNav.visible');assert not page.locator('#amapExploreSurface').is_visible();assert page.evaluate('sdkLoads===1 && maps[0].destroyed && maps[1].id==="amapDriveSurface"')
 page.evaluate('AMapNav.pause();mode="explore";AMapExploreUI.refresh()');page.wait_for_function('AMapExploreUI.visible');page.evaluate('maps[2].events.error()');assert not page.locator('#amapExploreSurface').is_visible();assert not errors,errors
 b.close()
print('PASS: automatic Explore, native marker and camera sync, 3D toggle, shared SDK for driving, provider fallback (mock SDK).')
