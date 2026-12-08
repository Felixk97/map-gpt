"""Native passenger overlay / active ride transition with mock AMap SDK."""
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]; soup=BeautifulSoup((root/'index.html').read_text(),'html.parser')
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']); p=b.new_page(); errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 ids=['amapExploreSurface','amapExploreSwitch','toggle3d','onlineTerrain','onlineReliefStatus','transitGuide','routeCameras','speedLimits','offlineMainMap','mapRescue'];p.set_content('<div class="app"><div class="map-wrap" style="position:relative;height:400px">'+''.join(str(soup.select_one('#'+i)) for i in ids)+'</div></div>')
 p.add_script_tag(content='''window.$=id=>document.getElementById(id);window.mapReady=true;window.activeMode='rail';window.amapPreviewData=null;window.hasTransitJourney=false;window.networkVisible=true;window.amapNetworkOverlay=null;window.map={getCenter:()=>({lng:101.7,lat:3.1}),getZoom:()=>14,jumpTo(){}};window.maps=[];window.opened=[];window.MapRouteDrawer={openStation(n){opened.push(n);return true}};window.sdk={Map:class{constructor(id,o){this.c=o.center;this.z=o.zoom;this.events={};this.items=new Set;maps.push(this);setTimeout(()=>this.events.complete?.(),5)}on(n,f){this.events[n]=f}add(x){for(const v of [].concat(x))this.items.add(v)}remove(x){for(const v of [].concat(x))this.items.delete(v)}getCenter(){return {lng:this.c[0],lat:this.c[1]}}getZoom(){return this.z}setZoomAndCenter(z,c){this.z=z;this.c=c}setFeatures(){}setPitch(){}destroy(){this.destroyed=true}},Polyline:class{constructor(o){this.options=o;this.events={}}on(n,f){this.events[n]=f}},Marker:class{constructor(o){this.options=o;this.events={}}on(n,f){this.events[n]=f}getMap(){return maps.at(-1)}getPosition(){return this.options.position}},InfoWindow:class{constructor(o){this.content=o.content}open(){document.body.append(this.content)}close(){this.content.remove()}}};''')
 # The real eligibility hook (rather than a replacement predicate).
 source=next(s.get_text() for s in soup.find_all('script') if s.get_text().startswith('window.AMapExploreHooks='));p.add_script_tag(content=source)
 for f in ['amap-explore.js','amap-explore-ui.js']:p.add_script_tag(path=str(root/'assets'/f))
 p.evaluate('AMapExploreUI.approve(async()=>sdk)');assert not p.evaluate('AMapExploreUI.visible')
 p.evaluate('''window.amapNetworkOverlay=AMapExplore.passengerNetwork([{properties:{geometry:'shape',color:'#123456'},geometry:{type:'LineString',coordinates:[[101.7,3.1],[101.8,3.2]]}},{properties:{geometry:'station',name:'Maluri'},geometry:{type:'Point',coordinates:[101.7,3.1]}}]);AMapExploreUI.setNetwork(amapNetworkOverlay)''');p.wait_for_function('AMapExploreUI.visible');assert p.evaluate('maps[0].items.size===2')
 p.evaluate('[...maps[0].items].find(x=>x.options.content).events.click()');p.get_by_role('button',name='Station details',exact=True).last.click();assert p.evaluate('opened[0]==="Maluri"')
 p.evaluate('''hasTransitJourney=true;amapPreviewData=AMapExplore.previewLines({type:'FeatureCollection',features:[{properties:{kind:'rail'},geometry:{type:'LineString',coordinates:[[101.7,3.1],[101.8,3.2]]}}]},'rail');AMapExploreUI.setPreview(amapPreviewData);$('transitGuide').dataset.phase='ride';$('transitGuide').hidden=false''');p.wait_for_function('AMapExploreUI.visible');assert p.evaluate('maps[0].items.size===3')
 p.evaluate("$('transitGuide').dataset.phase='transfer'");p.wait_for_function('!AMapExploreUI.visible');assert p.evaluate('maps[0].destroyed')
 p.evaluate("$('transitGuide').dataset.phase='ride'");p.wait_for_function('AMapExploreUI.visible');assert p.evaluate('maps[1].items.size===3')
 p.evaluate('amapNetworkOverlay=null;AMapExploreUI.setNetwork(null)');p.wait_for_function('!AMapExploreUI.visible');assert not errors,errors;b.close()
print('PASS: passenger network, station details, active ride, transfer fallback, restore, full infrastructure fallback (mock SDK)')
