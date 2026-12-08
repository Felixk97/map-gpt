"""Mock SDK browser exercise for route preview and fallback; no live provider."""
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]; soup=BeautifulSoup((root/'index.html').read_text(),'html.parser')
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 ids=['amapExploreSurface','amapExploreSwitch','toggle3d','onlineTerrain','onlineReliefStatus','transitGuide','routeCameras','speedLimits'];p.set_content('<div class="app"><div class="map-wrap" style="position:relative;height:400px">'+''.join(str(soup.select_one('#'+i)) for i in ids)+'</div></div>')
 for style in soup.find_all('style'):
  if '#amapExploreSurface{' in style.get_text():p.add_style_tag(content=style.get_text())
 p.add_script_tag(content='''window.mode='drive';window.network=false;window.active=false;window.cam={center:[101.7,3.1],zoom:14};window.maps=[];window.chosen=[];window.AMapExploreHooks={eligible:()=>!network&&!active&&!document.getElementById('speedLimits').checked&&!document.getElementById('routeCameras').checked&&document.getElementById('transitGuide').hidden,readCamera:()=>cam,writeCamera:c=>{cam=c},selectRoute:i=>chosen.push(i)};window.sdk={Map:class{constructor(id,o){this.c=o.center;this.z=o.zoom;this.events={};this.items=new Set;maps.push(this);setTimeout(()=>this.events.complete?.(),5)}on(n,f){this.events[n]=f}add(x){for(const v of [].concat(x))this.items.add(v)}remove(x){for(const v of [].concat(x))this.items.delete(v)}getCenter(){return {lng:this.c[0],lat:this.c[1]}}getZoom(){return this.z}setZoomAndCenter(z,c){this.z=z;this.c=c}setFeatures(){}setPitch(){}destroy(){this.destroyed=true}},Polyline:class{constructor(o){this.options=o;this.events={}}on(n,f){this.events[n]=f}},Marker:class{constructor(o){this.options=o}}};window.feature=(p)=>({type:'Feature',properties:p,geometry:{type:'LineString',coordinates:[[101.7,3.1],[101.8,3.2]]}});window.preview=(...features)=>AMapExploreUI.setPreview(AMapExplore.previewLines({type:'FeatureCollection',features},mode));''')
 for f in ['amap-explore.js','amap-explore-ui.js']:p.add_script_tag(path=str(root/'assets'/f))
 p.evaluate('preview(feature({idx:0,selected:true,color:"#123456"}),feature({idx:1,selected:false,color:"#abcdef"}));AMapExploreUI.approve(async()=>sdk)');p.wait_for_function('AMapExploreUI.visible');assert p.evaluate('maps[0].items.size===2');p.evaluate('[...maps[0].items][0].events.click()');assert p.evaluate('chosen[0]===1')
 p.evaluate('preview(feature({idx:1,selected:true,color:"#abcdef"}))');assert p.evaluate('maps[0].items.size===1')
 p.locator('#speedLimits').evaluate('(e)=>{e.checked=true;e.dispatchEvent(new Event("change"))}');assert not p.locator('#amapExploreSurface').is_visible();assert p.evaluate('maps[0].destroyed')
 p.evaluate('mode="rail";network=true;document.getElementById("speedLimits").checked=false;preview(feature({kind:"rail",color:"#123456"}),feature({kind:"schematic",color:"#abcdef"}),feature({kind:"unmapped"}));AMapExploreUI.add("station",{coord:[101.7,3.1],color:"#123456",popupText:"Maluri",station:true})');assert not p.locator('#amapExploreSurface').is_visible()
 p.evaluate('network=false;AMapExploreUI.refresh()');p.wait_for_function('AMapExploreUI.visible');assert p.evaluate('maps[1].items.size===3 && [...maps[1].items].some(x=>x.options.strokeStyle==="dashed") && [...maps[1].items].some(x=>x.options.content?.textContent==="Maluri")')
 p.evaluate('document.getElementById("transitGuide").hidden=false');p.wait_for_function('!AMapExploreUI.visible');assert p.evaluate('maps[1].destroyed');assert not errors,errors;b.close()
print('PASS: native driving alternatives and selection, rail dashed geometry and station labels, speed-limit and active-guide fallback (mock SDK).')
