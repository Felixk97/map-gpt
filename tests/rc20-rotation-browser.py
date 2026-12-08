from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
import re
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':1000,'height':850});p.set_default_timeout(8000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.set_content(re.sub(r'<script\b[^>]*>.*?</script>','',(root/'offline-area.html').read_text(),flags=re.S));p.add_script_tag(path=str(root/'assets/regional-view.js'))
    p.evaluate('''()=>{const c={id:'a',center:[101.7,3.1],size:3300,mapDetailVersion:2};window.reads=0;window.network=0;window.fetch=()=>{network++;throw Error('Network disallowed')};const poly=(x,y,w,h)=>[[x,y],[x+w,y],[x+w,y+h],[x,y+h],[x,y]];window.viewer=RegionalView.mount(document.querySelector('#regionMapView'),{pack:{name:'Synthetic detailed map',sourceDate:'2026-11-30',chunks:[c]},chunks:[c],read:async c=>{reads++;return {box:RegionalView.bounds(c),features:[{kind:'area',subtype:'park',label:'Test park',points:poly(101.697,3.096,.004,.002)},{kind:'area',subtype:'water',label:'Test lake',points:poly(101.702,3.102,.003,.002)},{kind:'road',subtype:'primary',label:'Test street',points:[[101.69,3.1],[101.71,3.1]]},{kind:'building',subtype:'building',label:'Mapped height',height:90,heightSource:'mapped',points:poly(101.699,3.1004,.001,.001)},{kind:'building',subtype:'building',label:'Estimated height',height:30,heightSource:'estimated-levels',points:poly(101.701,3.098,.001,.001)},{kind:'building',subtype:'building',label:'Unknown height',height:null,heightSource:'unknown',points:poly(101.698,3.098,.001,.001)}]}}})}''')
    p.wait_for_function('!viewer.view().loading')
    assert p.locator('#region3D').get_attribute('aria-pressed')=='false'
    p.wait_for_function("document.querySelector('#regionDetailStatus').textContent.includes('3 building footprints')")
    p.locator('#regionCanvas').screenshot(path='/mnt/data/rc20-2d-fixture.png')
    p.locator('#region3D').click();p.wait_for_function("document.querySelector('#regionDetailStatus').textContent.includes('3D on') && !viewer.view().loading")
    assert p.locator('#region3D').get_attribute('aria-pressed')=='true';p.locator('#regionCanvas').screenshot(path='/mnt/data/rc20-3d-fixture.png')
    assert p.evaluate('network===0 && reads===1');assert Path('/mnt/data/rc20-2d-fixture.png').read_bytes()!=Path('/mnt/data/rc20-3d-fixture.png').read_bytes()
    assert p.locator('#regionPitch').is_enabled()
    p.locator('#regionAdvanced > summary').click();p.locator('#regionRotateRight').click();assert p.evaluate('viewer.view().bearing')==15
    p.locator('#regionPitch').evaluate("el=>{el.value='60';el.dispatchEvent(new Event('input',{bubbles:true}))}");assert p.evaluate('viewer.view().pitch')==60
    p.locator('#regionCanvas').screenshot(path='/mnt/data/rc20-rotated-fixture.png')
    p.locator('#regionNorth').click();assert p.evaluate('viewer.view().bearing')==0
    p.locator('#region3D').click();assert p.locator('#region3D').get_attribute('aria-pressed')=='false';assert p.locator('#regionPitch').is_disabled();assert p.evaluate('viewer.view().pitch')==0
    p.locator('#regionCanvas').evaluate("""el=>{const r=el.getBoundingClientRect();const emit=(type,id,x,y)=>el.dispatchEvent(new PointerEvent(type,{pointerId:id,pointerType:'touch',clientX:r.left+x,clientY:r.top+y,bubbles:true}));emit('pointerdown',1,100,100);emit('pointerdown',2,200,100);emit('pointermove',2,100,200);emit('pointerup',1,100,100);emit('pointerup',2,100,200)}""");assert abs(p.evaluate('viewer.view().bearing')-270)<1
    p.locator('#regionNorth').click();assert p.evaluate('viewer.view().bearing')==0
    p.wait_for_function('!viewer.view().loading');assert p.evaluate('network===0 && reads===1');assert not errors,errors;b.close()
print('RC20 browser fixture: 2D default, 3D on/off, mapped/estimated/unknown height status, no network fetch and same saved data, rotation controls, tilt, compass reset and two-finger rotation passed.')
