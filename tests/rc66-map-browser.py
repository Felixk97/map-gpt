"""Desktop/mobile browser layout and interaction test with synthetic saved-map data."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
from bs4 import BeautifulSoup
root=Path(__file__).resolve().parents[1]
fixture='''()=>{const c={id:'a',center:[100.65,4.24],size:3300,mapDetailVersion:2};window.reads=0;window.network=0;window.fetch=()=>{network++;throw Error('Network disallowed')};const xy=(x,y)=>[100.65+x/111000,4.24+y/111000],poly=ps=>ps.map(p=>xy(...p)),f=[];const area=(subtype,label,ps)=>f.push({kind:'area',subtype,label,points:poly(ps)}),road=(subtype,label,ps)=>f.push({kind:'road',subtype,label,points:poly(ps)});area('water','Fixture lake',[[-1500,-1500],[-280,-1500],[-330,-500],[-280,200],[-400,1500],[-1500,1500],[-1500,-1500]]);area('park','Fixture park',[[95,100],[360,100],[370,315],[80,350],[95,100]]);area('forest','Fixture woodland',[[360,420],[700,390],[900,900],[350,900],[360,420]]);area('grass','',[[-230,-370],[-85,-370],[-85,-245],[-230,-245],[-230,-370]]);for(let y=-800;y<=800;y+=155)road('residential','Fixture street '+(y+800),[[-270,y],[650,y+35]]);for(let x=-190;x<=650;x+=130)road('residential','Fixture road '+(x+190),[[x,-1000],[x+25,1000]]);road('primary','Jalan Utama',[[-280,-900],[-150,-300],[0,0],[350,380],[650,900]]);road('footway','',[ [105,130],[245,220],[350,300] ]);f.push({kind:'rail',subtype:'rail',label:'Fixture rail',points:poly([[480,-1000],[510,1000]])});for(let row=-4;row<=4;row++)for(let col=0;col<6;col++){const x=-255+col*130+(row%2)*6,y=row*155+20+(col%2)*12;if(x>=75&&x<=360&&y>=90&&y<=350)continue;const w=28+((row+5)*7+col*3)%36,h=34+(col*11)%45,pts=[[x,y],[x+w,y],[x+w,y+h*.55],[x+w*.65,y+h*.55],[x+w*.65,y+h],[x,y+h],[x,y]];f.push({kind:'building',subtype:'building',label:'',height:((row+4+col)%5===0?0:18+((row+4)*11+col*17)%64),heightSource:(row+4+col)%5===0?'unknown':col%3===0?'estimated-levels':'mapped',points:poly(pts)});}f.push({kind:'point',subtype:'parking',label:'Fixture parking',points:[xy(65,-100)]},{kind:'point',subtype:'station',label:'Fixture station',points:[xy(510,30)]});window.viewer=RegionalView.mount(document.querySelector('#regionMapView'),{pack:{id:'fixture',revision:'1',name:'Synthetic city · test data',sourceDate:'2026-12-01',chunks:[c]},chunks:[c],read:async()=>{reads++;return {box:RegionalView.bounds(c),features:f}},initialRoute:{points:poly([[-260,-600],[-150,-300],[0,0],[350,380]])}});}''' 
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
  pass
  if width<=760:
   p.locator('#regionalPanelToggle').click();assert p.locator('#regionQuery').is_visible() and p.locator('#regionAdvanced').is_hidden();assert p.locator('#regionCanvas').bounding_box()['height']>canvas['height'];p.locator('#regionQuery').fill('Jalan Utama');p.locator('#regionQuery').press('Enter');p.wait_for_function("document.querySelector('#regionSearchStatus').textContent.includes(' result')");assert p.locator('#regionAdvanced').is_visible()
  p.locator('#regionalControlsToggle').click();assert p.locator('#regionZoomIn').is_hidden();p.locator('#regionalControlsToggle').click();assert p.locator('#regionZoomIn').is_visible();assert p.locator('#regionScaleText').inner_text();
  p.locator('#region3D').click();assert p.locator('#regionPitch').is_visible();assert p.evaluate('viewer.view().span')<=max(450,min(1200,canvas['width']/.6))+1;p.wait_for_function('!viewer.view().loading');p.wait_for_timeout(300);p.screenshot(path='/mnt/data/RC66-map-'+('desktop' if width>760 else 'mobile')+'.png');p.locator('#region3D').click();assert p.locator('#regionPitch').is_hidden()
  p.locator('#regionQuery').fill('Jalan Utama');p.locator('#regionQuery').press('Enter');p.wait_for_function("document.querySelector('#regionSearchStatus').textContent.includes(' result')")
  p.locator('#regionResults button').first.click();p.locator('#regionAdvanced > summary').click();assert p.locator('#regionDetailStatus').is_visible();p.locator('#regionRotateRight').click();assert p.evaluate('viewer.view().bearing')==15;p.locator('#regionNorth').click();assert p.evaluate('viewer.view().bearing')==0
  assert p.evaluate('network===0');p.locator('#regionMapClose').click();assert p.locator('#regionMapView').is_hidden();assert not p.locator('#underlying').evaluate('el=>el.inert');assert not errors,errors
 print('PASS: full-screen desktop and mobile, map-first mobile layout, floating controls, collapsed advanced settings, 3D tilt only when enabled, search via Enter, rotation, no network requests, modal restoration')
 b.close()
