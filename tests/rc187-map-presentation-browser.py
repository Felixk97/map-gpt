"""Actual shared and Android-staged marker, relief controls and search ordering. No live provider requests."""
from pathlib import Path
import re
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox'])
 for path in [root/'index.html',root/'android/app/build/generated/offlineAssets/workspace/home/index.html']:
  html=path.read_text();logic=html[html.index('window.MapLocationUI='):html.index('function addMarker(')]
  css=html[html.index('/* RC187 map presentation:'):html.index('</style>',html.index('/* RC187 map presentation:'))]
  controls=html[html.index('/* Compact transient status,'):html.index("$('mapBasic').onclick")]
  ranking=html[html.index('function searchText('):html.index('let amapSearchCooldownUntil=')]
  p=b.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
  p.set_content('''<div class="app"><div id="marker" style="width:15px;height:15px;position:absolute;transform:translate(50px,60px);background:green;border:3px solid white"></div><button id="mapRescueOpen">Recover</button><button id="mapRecoverySettings">Settings recovery</button><dialog id="settingsDialog"></dialog><button id="toggle3d">Buildings</button><button id="onlineTerrain">Terrain</button><details id="mapReliefFeedback"><summary>Info</summary><p>Terrain details</p></details></div>''')
  p.add_style_tag(content=css)
  p.add_script_tag(path=str(root/'assets/explore-batch.js'))
  p.add_script_tag(content="const $=id=>document.getElementById(id);function status(s){};"+logic+controls+ranking)
  p.evaluate("window.el=$('marker');window.fake={getElement:()=>el,setRotationAlignment:v=>window.alignment=v,setRotation:v=>window.rotation=v};window.fix={accuracy:8,time:Date.now()};MapLocationUI.decorate(fake,fix,{})")
  assert p.evaluate("el.style.transform==='translate(50px, 60px)'&&el.style.position==='absolute'&&el.querySelector('.gps-heading').hidden&&el.getBoundingClientRect().width===22")
  p.evaluate("MapLocationUI.decorate(fake,{...fix,heading:90},{})")
  assert p.evaluate("rotation===90&&alignment==='map'&&!el.querySelector('.gps-heading').hidden")
  p.evaluate("MapLocationUI.decorate(fake,{...fix,time:Date.now()-16000,heading:90},{})")
  assert p.evaluate("el.classList.contains('gps-last-known')&&el.querySelector('.gps-heading').hidden")
  p.locator('#onlineTerrain').click();assert p.locator('#mapReliefFeedback').get_attribute('open') is not None
  p.wait_for_timeout(2200);assert p.locator('#mapReliefFeedback').get_attribute('open') is None
  p.locator('#mapReliefFeedback summary').click();p.wait_for_timeout(2200);assert p.locator('#mapReliefFeedback').get_attribute('open') is not None
  assert p.locator('#mapRescueOpen').is_hidden();p.evaluate("document.querySelector('.app').classList.add('map-blocked')");assert p.locator('#mapRescueOpen').is_visible()
  result=p.evaluate('''()=>{const f=(name,mode,xy)=>({properties:{name,mode},geometry:{coordinates:xy}});let rows=[f('KLCC','rail',[101.71,3.15]),f('Suria KLCC','shop',[101.71,3.15]),f('KLCC Park','park',[101.71,3.15])];return {general:searchRank(rows,'KLCC','explore',[101.7,3.1]).map(x=>x.properties.name),rail:searchRank(rows,'KLCC','rail',[101.7,3.1])[0].properties.mode,street:searchRank([f('Jalan Kuching Serian 2','road',[110.5,1.2]),f('Jalan Kuching','road',[101.68,3.16]),f('Jalan Kuching','road',[110.5,1.2])],'Jalan Kuching','explore',[101.7,3.1])[0].geometry.coordinates}}''')
  assert result['general'][-1]=='KLCC' and result['rail']=='rail' and result['street']==[101.68,3.16],result
  assert not errors,errors
  print('PASS',path,'marker transform, heading freshness, transient relief, manual info, recovery visibility and general/rail/street ranking')
  p.close()
 b.close()
