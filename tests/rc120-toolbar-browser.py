"""Actual toolbar markup and styles; simulated MapLibre rendering and network."""
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
html=(root/'index.html').read_text(); soup=BeautifulSoup(html,'html.parser')
controls=soup.select_one('.map-controls'); assert controls
for id in ('toggle3d','onlineTerrain','onlineReliefStatus'):
 assert len(soup.select('#'+id))==1 and controls.select_one('#'+id) and not soup.select_one('#settingsDialog').select_one('#'+id)
relief=next(x.string for x in soup.find_all('script') if x.string and 'window.OnlineRelief=' in x.string)
build=html[html.index('function setBuildings('):].split('\n',1)[0]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox'])
 for w,h,mh in [(1440,900,900),(390,844,300),(360,640,192)]:
  page=b.new_page(viewport={'width':w,'height':h}); errors=[];page.set_default_timeout(5000);page.on('pageerror',lambda e:errors.append(str(e)))
  page.set_content('<div class="app"><div class="map-wrap" style="position:relative;overflow:hidden;width:100%;height:'+str(mh)+'px">'+str(controls)+'</div></div>')
  for sty in soup.find_all('style'):
   page.add_style_tag(content=sty.get_text())
  page.add_style_tag(path=str(root/'assets/interface-v86.css'));page.add_style_tag(content=soup.select_one('#rc119-map-toolbar').get_text())
  page.add_style_tag(content='body{margin:0}.app{display:block}.app .map-wrap{height:'+str(mh)+'px}')
  page.add_script_tag(content=relief)
  page.add_script_tag(content='''const $=id=>document.getElementById(id);let is3d=false,tilt=false,mapProvider='vector',pitch=0,zoom=12,terrain=null,extruded=false;const sources={},events={};function status(t){};window.SmartHooks={active:()=>false};const map={getLayer:()=>({}),getZoom:()=>zoom,getPitch:()=>pitch,setLayoutProperty:(id,k,v)=>extruded=v==='visible',easeTo:o=>{pitch=o.pitch;if(o.zoom)zoom=o.zoom},getSource:id=>sources[id],addSource:(id,s)=>sources[id]=s,removeSource:id=>delete sources[id],getTerrain:()=>terrain,setTerrain:t=>terrain=t,getCenter:()=>({lng:101.7,lat:3.1}),queryTerrainElevation:()=>45,isSourceLoaded:()=>true,on:(n,f)=>events[n]=f};'''+build+''';$('toggle3d').disabled=false;$('toggle3d').onclick=()=>setBuildings(!is3d);window.relief=OnlineRelief.attach(map,$('onlineTerrain'),$('onlineReliefStatus'),{online:()=>true});''')
  page.add_script_tag(content=soup.select_one('#rc119-map-toolbar-feedback').string)
  wrap=page.locator('.map-wrap').bounding_box()
  for id in ('zoomIn','zoomOut','toggle3d','onlineTerrain'):
   loc=page.locator('#'+id);box=loc.bounding_box();assert loc.is_visible() and box['height']==44 and box['width']==44,(w,id,box);assert box['y']+box['height']<=wrap['y']+wrap['height'],(w,id,box,wrap)
  for id in ('toggle3d','onlineTerrain'):
   assert page.locator('#'+id+' svg').count()==1 and page.locator('#'+id).get_attribute('aria-label')
  statusbox=page.locator('#mapReliefFeedback summary').bounding_box();assert statusbox['width']==44 and statusbox['height']==44
  page.locator('#toggle3d').click();assert page.evaluate('extruded && pitch===60 && zoom===17');assert page.locator('#toggle3d').get_attribute('aria-pressed')=='true';assert page.locator('#onlineReliefStatus').is_visible()
  page.locator('#onlineTerrain').click();assert page.evaluate('terrain.source')=='rc114-online-dem'
  page.locator('#toggle3d').click();assert page.evaluate('!extruded && pitch>=55 && !!terrain');assert page.locator('#onlineTerrain').get_attribute('aria-pressed')=='true'
  page.locator('#toggle3d').click();page.locator('#onlineTerrain').click();assert page.evaluate('extruded && pitch>=55 && !terrain')
  page.locator('#toggle3d').click();assert page.evaluate('!extruded && pitch===0');assert not errors,errors;assert page.locator('#toggle3d svg').count()==1 and page.locator('#onlineTerrain svg').count()==1
  page.close()
 b.close()
print('PASS: RC120 compact toolbar desktop, mobile, short mobile; independent building/terrain toggles and 44px targets (mock map).')
