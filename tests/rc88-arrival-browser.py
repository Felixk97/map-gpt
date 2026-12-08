from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
import re
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox'])
    p=b.new_page(viewport={'width':360,'height':780});p.set_default_timeout(6000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.set_content(re.sub(r'<script\b[^>]*>.*?</script>','',(root/'offline-nav.html').read_text(),flags=re.S))
    p.add_style_tag(path=str(root/'assets/offline-nav.css'))
    p.evaluate('''()=>{const data={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>data[k]||null,setItem:(k,v)=>data[k]=v,removeItem:k=>delete data[k]}});window.watchCount=0;window.clearCount=0;Object.defineProperty(navigator,'geolocation',{value:{watchPosition(cb){window.fix=cb;window.fail=arguments[1];return ++watchCount},clearWatch(){clearCount++}}});}''')
    for f in ['lanes','smart-tools','offline-nav','gps-recovery','offline-area','offline-cues','offline-replan','region-pack','shared-map-store','offline-main-map','destination-access']:
        p.add_script_tag(path=str(root/'assets'/f'{f}.js'))
    p.evaluate('''()=>{window.pair=OfflineNav.savePair(localStorage,{mode:'drive',from:'Home',to:'Parking',points:[[101.698,3.1],[101.699,3.1]],target:[101.699,3.1],steps:[]},{mode:'walk',from:'Parking',to:'Door',points:[[101.699,3.1],[101.700,3.1]],target:[101.7,3.1],steps:[]});OfflineReplan.maps=async()=>[];OfflineMainMap.library=()=>({list:async()=>[]});}''')
    p.add_script_tag(path=str(root/'assets/offline-nav-ui.js'));p.get_by_role('button',name='Open route',exact=True).first.click();p.locator('#gpsStart').click()
    p.evaluate('''window.clock=Date.now();Date.now=()=>clock;window.emit=(speed=0,lon=101.699)=>{clock+=1500;fix({timestamp:clock,coords:{longitude:lon,latitude:3.1,accuracy:5,speed}})};emit();emit(2);''')
    assert p.locator('#arrivalWalk').is_hidden()
    p.evaluate('emit()');assert p.locator('#arrivalWalk').inner_text()=='Continue on foot';assert p.locator('#arrivalWalk').is_visible()
    p.once('dialog',lambda d:d.dismiss());p.locator('#arrivalWalk').click();assert 'Home → Parking' in p.locator('#routeName').inner_text()
    p.once('dialog',lambda d:d.accept());p.locator('#arrivalWalk').click();assert 'Parking → Door' in p.locator('#routeName').inner_text();assert p.locator('#arrivalWalk').is_hidden()
    assert p.evaluate('watchCount===1&&clearCount===0');assert p.evaluate('OfflineNav.read(localStorage).length===2');assert p.locator('#gpsStop').is_enabled()
    p.evaluate('emit(1);emit(1,101.69902);emit(1,101.69904)');assert p.locator('#routeProgress').inner_text();assert p.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors,errors
    b.close()
print('PASS: linked walking handoff, moving fix rejected, cancellation, continuous GPS, retained driving route')
