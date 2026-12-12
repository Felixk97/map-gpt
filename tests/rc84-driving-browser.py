from pathlib import Path
import re,sys
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]; source=(root/'index.html').read_text(); panel=re.search(r'<section id="lanePanel".*?</section>',source,re.S).group()
styles='\n'.join(re.findall(r'<style[^>]*>(.*?)</style>',source,re.S))+''.join((root/'assets'/x).read_text() for x in ['navigation-v19.css','design-v21.css','navigation-v30.css','interface-v86.css','emergency.css'])
html='<html><head><meta name="viewport" content="width=device-width, initial-scale=1"><style>'+styles+'</style></head><body><div class="app nav-active"><aside class="sidebar"><div class="brand"></div></aside><div class="map-wrap"><div id="map" class="map" style="background:#dfe6df"></div>'+panel+'</div></div></body></html>'
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox'])
 for width,height in [(390,844),(1280,800),(320,640)]:
  p=b.new_page(viewport={'width':width,'height':height});p.set_content(html);p.add_script_tag(path=str(root/'assets/emergency-ui.js'));p.add_script_tag(path=str(root/'assets/navigation-visuals.js'))
  p.evaluate('''()=>{document.querySelector('#lanePanel').hidden=false;document.querySelector('#laneDistance').textContent='120 m';document.querySelector('#laneRoad').textContent='Make a U-turn at the end of the road · Jalan Jejaka 2';document.querySelector('#navMode').textContent='PREVIEW';document.querySelector('#navManeuver').append(NavVisuals.maneuver({title:'end of road uturn'}));document.querySelector('#navDestination').textContent='Jalan Jejaka 2';document.querySelector('#navArrival').textContent='ETA ~12:15';document.querySelector('#navDuration').textContent='8 min';document.querySelector('#navDistance').textContent='2.4 km';document.querySelector('#navNextTurn').hidden=false;document.querySelector('#navNextText').textContent='Then in 140 m · Turn right';document.querySelector('#navFollowingTurn').hidden=false;document.querySelector('#navFollowingText').textContent='Then 80 m later · Turn right';document.querySelector('#junctionView').hidden=false;document.querySelector('#junctionView').append(NavVisuals.routeJunction({path:[[120,148],[120,40],[90,40],[90,83]]}));document.querySelector('#laneCounter').textContent='1 / 27 · Lane data unavailable';}''')
  assert p.locator('#lanePanel .nav-top .em-trigger').count()==0
  sos=p.locator('#lanePanel .nav-main-actions .em-trigger');assert sos.is_visible() and sos.get_attribute('href')=='tel:999';assert sos.bounding_box()['height']>=44
  assert p.locator('#lanePanel .lane-strip').is_hidden(); box=p.locator('#junctionView');svg=box.locator('svg');assert svg.bounding_box()['height']>=52;assert box.bounding_box()['height']>=svg.bounding_box()['height'];assert svg.locator('path[transform]').count()>=4
  assert p.evaluate('document.querySelector(".nav-top").scrollWidth <= document.querySelector(".nav-top").clientWidth+1')
  if len(sys.argv)>1 and width==390:p.screenshot(path=str(Path(sys.argv[1])/'RC84-driving-mobile.png'))
  p.close()
 b.close()
print('PASS: mobile, desktop, narrow layout; SOS outside banner, 44px target, complete junction geometry and directional arrows (simulated navigation)')
