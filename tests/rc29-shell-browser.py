"""Desktop/mobile browser layout and interaction test with synthetic saved-map data."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
from bs4 import BeautifulSoup
root=Path(__file__).resolve().parents[1]
fixture='''()=>{const c={id:'a',center:[100.65,4.24],size:3300,mapDetailVersion:2};window.reads=0;window.network=0;window.fetch=()=>{network++;throw Error('Network disallowed')};const poly=(x,y,w,h)=>[[x,y],[x+w,y],[x+w,y+h],[x,y+h],[x,y]];let f=[{kind:'area',subtype:'water',label:'Strait',points:poly(100.620,4.210,.023,.065)},{kind:'area',subtype:'park',label:'Park',points:poly(100.656,4.244,.008,.007)}];for(let i=0;i<7;i++){let x=100.644+i*.003,y=4.227+i*.004;f.push({kind:'road',subtype:'residential',label:'Jalan '+(i+1),points:[[x,4.221],[x,4.258]]},{kind:'road',subtype:'residential',label:'Jalan Taman '+(i+1),points:[[100.641,y],[100.674,y]]});for(let j=0;j<6;j++)f.push({kind:'building',subtype:'building',label:'',height:(i+j)%3===0?15:0,heightSource:'mapped',points:poly(x+.0005,4.228+j*.004+.0005,.0012,.0017)})}f.push({kind:'road',subtype:'primary',label:'Jalan Utama',points:[[100.638,4.226],[100.662,4.252]]},{kind:'point',subtype:'town',label:'Lumut fixture',points:[[100.65,4.24]]});window.viewer=RegionalView.mount(document.querySelector('#regionMapView'),{pack:{id:'fixture',revision:'1',name:'Lumut · test data',sourceDate:'2026-12-01',chunks:[c]},chunks:[c],read:async()=>{reads++;return {box:RegionalView.bounds(c),features:f}}});}'''
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':1366,'height':820});p.set_default_timeout(8000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 for page,width,height in [('offline-area.html',1366,820),('index.html',390,844)]:
  p.set_viewport_size({'width':width,'height':height});soup=BeautifulSoup((root/page).read_text(),'html.parser');p.set_content('<html><head></head><body><main id="underlying"><button>Original interface</button>'+str(soup.find(id='regionMapView'))+'</main></body></html>');
  if page=='index.html':
   for style in soup.find_all('style'):p.add_style_tag(content=style.get_text())
  else:p.add_style_tag(path=str(root/'assets/offline-nav.css'))
  p.add_style_tag(path=str(root/'assets/regional-shell.css'));p.add_script_tag(path=str(root/'assets/regional-view.js'));p.evaluate(fixture)
  p.wait_for_function('!viewer.view().loading');p.wait_for_function("document.querySelector('#regionDetailStatus').textContent.includes('building footprints')")
  view=p.locator('#regionMapView').bounding_box();canvas=p.locator('#regionCanvas').bounding_box();bar=p.locator('.regional-brand').bounding_box();sidebar=p.locator('.regional-side').bounding_box();zoom=p.locator('#regionZoomIn').bounding_box()
  assert view['width']==width and view['height']==height,(page,view)
  assert canvas['width']>=width*.65 and canvas['height']>=height*.49,(page,canvas)
  assert zoom['x']>canvas['x'] and zoom['y']>=canvas['y'],(zoom,canvas)
  assert p.locator('#regionAdvanced').get_attribute('open') is None and p.locator('#regionDetailStatus').is_hidden()
  assert p.locator('#regionPitch').is_hidden() and p.locator('#region3D').get_attribute('aria-pressed')=='false'
  assert p.locator('#underlying').evaluate('el=>el.inert')
  if width>760:assert sidebar['x']<canvas['x'] and canvas['height']==height
  else:assert sidebar['y']>canvas['y'] and bar['y']==0 and canvas['width']==width
  p.screenshot(path='/tmp/rc65-legacy-rc29-'+('desktop' if width>760 else 'mobile')+'-preview.png')
  if width<=760:
   p.locator('#regionalPanelToggle').click();assert p.locator('#regionQuery').is_visible() and p.locator('#regionAdvanced').is_hidden();assert p.locator('#regionCanvas').bounding_box()['height']>canvas['height'];p.locator('#regionalPanelToggle').click();assert p.locator('#regionQuery').is_visible()
  p.locator('#region3D').click();assert p.locator('#regionPitch').is_visible();p.wait_for_function('!viewer.view().loading');p.wait_for_timeout(300);p.screenshot(path='/tmp/rc65-legacy-offline-3d-'+('desktop' if width>760 else 'mobile')+'.png');p.locator('#region3D').click();assert p.locator('#regionPitch').is_hidden()
  p.locator('#regionQuery').fill('Jalan Utama');p.locator('#regionQuery').press('Enter');p.wait_for_function("document.querySelector('#regionSearchStatus').textContent.includes(' result')")
  p.locator('#regionResults button').first.click();p.locator('#regionAdvanced > summary').click();assert p.locator('#regionDetailStatus').is_visible();p.locator('#regionRotateRight').click();assert p.evaluate('viewer.view().bearing')==15;p.locator('#regionNorth').click();assert p.evaluate('viewer.view().bearing')==0
  assert p.evaluate('network===0');p.locator('#regionMapClose').click();assert p.locator('#regionMapView').is_hidden();assert not p.locator('#underlying').evaluate('el=>el.inert');assert not errors,errors
 print('PASS: full-screen desktop and mobile, map-first mobile layout, floating controls, collapsed advanced settings, 3D tilt only when enabled, search via Enter, rotation, no network requests, modal restoration')
 b.close()
