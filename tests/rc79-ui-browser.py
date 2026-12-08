"""RC79 interface simulations with synthetic geometry, no live provider claims."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
from bs4 import BeautifulSoup
import re
root=Path(__file__).resolve().parents[1]
source=(root/'tests/rc77-map-browser.py').read_text()
fixture=re.search(r"fixture='''(.*?)'''",source,re.S).group(1)
fixture=fixture.replace("window.viewer=RegionalView.mount", "road('tertiary','Jalan Utama',[[0,0],[100,100]]);window.lastView=null;window.viewer=RegionalView.mount").replace("initialRoute:{points:","onView:v=>window.lastView=v,initialRoute:{points:")
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page();p.set_default_timeout(6000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 for name,width,height in [('offline-area.html',1100,820),('index.html',390,844)]:
  p.set_viewport_size({'width':width,'height':height});soup=BeautifulSoup((root/name).read_text(),'html.parser');p.set_content('<html><body><main>'+str(soup.find(id='regionMapView'))+'</main></body></html>');p.add_style_tag(path=str(root/'assets/offline-nav.css'));p.add_style_tag(path=str(root/'assets/regional-shell.css'));p.add_script_tag(path=str(root/'assets/regional-view.js'));p.evaluate(fixture)
  p.wait_for_function('!viewer.view().loading');p.locator('#regionQuery').fill('Jalan Utama');p.locator('#regionQuery').press('Enter');p.wait_for_function("document.querySelector('#regionSearchStatus').textContent.includes('1 result')");assert p.locator('#regionResults button').count()==1
  p.locator('#regionResults button').first.click();p.wait_for_function('lastView && lastView.span===1500');assert p.locator('#regionTextureTools').count()==0;assert p.locator('#regionRelief').count()==0
  p.locator('#regionRouteTools summary').click();p.locator('#regionRouteStart').click();p.locator('#regionZoomIn').click();p.locator('#regionCanvas').press('ArrowRight');p.locator('#regionRouteEnd').click();assert p.locator('#regionRouteEndpoints').inner_text()=='Start: selected · Destination: selected';assert p.locator('#regionRouteCalculate').is_enabled()
  p.locator('#regionRouteClear').click();assert p.locator('#regionRouteCalculate').is_disabled();p.locator('#region3D').click();p.locator('#regionTerrain').click();assert p.evaluate('viewer.view().threeD && viewer.view().terrain');p.locator('#regionMapClose').click();assert not errors,errors
 # Typeable station chooser against actual bundled rail data.
 soup=BeautifulSoup((root/'offline-rail.html').read_text(),'html.parser');[tag.decompose() for tag in soup.find_all('script')];p.set_content(str(soup));p.add_style_tag(path=str(root/'assets/offline-nav.css'))
 for js in ['rail-backup','ktm-offline','offline-rail-ui']:p.add_script_tag(path=str(root/'assets'/f'{js}.js'))
 p.get_by_role('searchbox',name='Search boarding station').fill('KL Sentral');assert p.locator('#railFrom option').count()>0
 p.get_by_role('searchbox',name='Search destination station').fill('Bukit Bintang');assert p.locator('#railTo option').count()>0
 p.locator('#railPlan').click();assert p.locator('#railOutput article').count()>0
 p.get_by_role('searchbox',name='Search destination station').fill('TRX');assert p.locator('#railTo option').count()>=2
 assert not errors,errors
 b.close()
 print('PASS: desktop/mobile grouped road results, view-state callback, route markers/selection, combined terrain/3D, removed controls, searchable offline rail planning')
