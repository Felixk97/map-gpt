from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
from bs4 import BeautifulSoup
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);

 for page in ['index.html','offline-area.html']:
  p=b.new_page(viewport={'width':1200,'height':800});p.set_default_timeout(5000)
  soup=BeautifulSoup((root/page).read_text(),'html.parser');controls=soup.find(id='regionMapView').select('.regional-float-controls')[0];p.set_content('<body><div style="position:fixed;right:12px;top:12px;display:flex;gap:8px">'+str(controls)+'</div><button id="dynamic">Dynamic action</button><p id="existing">Description</p><button id="another" aria-describedby="existing">Another</button></body>');p.add_script_tag(path=str(root/'assets/button-help.js'))
  for id,part in [('regionZoomIn','Zoom in'),('regionZoomOut','Zoom out'),('regionNorth','north'),('regionGPS','GPS'),('region3D','3D buildings')]:
   p.locator('#'+id).hover();tip=p.get_by_role('tooltip');tip.wait_for();assert part in tip.inner_text(),(id,tip.inner_text());box=tip.bounding_box();assert box['x']>=0 and box['x']+box['width']<=1200 and box['y']>=0 and box['y']+box['height']<=800;p.mouse.move(500,450);tip.wait_for(state='detached')
  p.locator('#dynamic').hover();p.get_by_role('tooltip').wait_for();assert p.get_by_role('tooltip').inner_text()=='Dynamic action';p.keyboard.press('Escape');p.get_by_role('tooltip').wait_for(state='detached')
  p.mouse.move(500,450);p.keyboard.press('Tab');p.wait_for_timeout(200);p.keyboard.press('Tab');p.wait_for_timeout(200);assert p.get_by_role('tooltip').count()==1
  p.mouse.move(500,450);p.locator('#another').hover();p.get_by_role('tooltip').wait_for();assert 'existing' in p.locator('#another').get_attribute('aria-describedby');p.mouse.move(500,450);assert p.locator('#another').get_attribute('aria-describedby')=='existing'
 b.close();print('Shared offline/home control hover, screen bounds, Escape, keyboard focus, dynamic labels and existing accessibility descriptions passed')
