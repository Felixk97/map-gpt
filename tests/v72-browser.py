from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
import re
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 def markup(f): return re.sub(r'<script\b[^>]*>.*?</script>','',(root/f).read_text(),flags=re.S)
 def script(f): page.add_script_tag(path=str(root/'assets'/f))
 page.set_content(markup('offline-nav.html'));page.evaluate('''()=>{const data={};Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>data[k]||null,setItem:(k,v)=>data[k]=v}});Object.defineProperty(navigator,'geolocation',{configurable:true,value:{watchPosition(fn,err){window.fakeGPS=fn;window.fakeError=err;return 1},clearWatch(){}}});}''')
 for f in ['lanes.js','smart-tools.js','offline-nav.js','gps-recovery.js']:script(f)
 page.evaluate('''()=>OfflineNav.save(localStorage,{mode:'drive',from:'Test start',to:'Test end',points:[[101.7,3.1],[101.702,3.1],[101.704,3.1]],steps:[{point:[101.702,3.1],instruction:'Turn left'}],target:[101.704,3.1]})''');script('offline-nav-ui.js');page.get_by_role('button',name='Open route').click();page.locator('#gpsStart').click()
 page.evaluate('''()=>{window.t=Date.now()-5000;fakeGPS({coords:{longitude:101.701,latitude:3.1,accuracy:5},timestamp:t})}''');assert '25%' in page.locator('#routeProgress').inner_text()
 page.evaluate('''()=>fakeError({code:2})''');assert 'unavailable' in page.locator('#gpsStatus').inner_text();assert not page.locator('#routeNext').inner_text()
 page.evaluate('''()=>fakeGPS({coords:{longitude:101.7011,latitude:3.1,accuracy:5},timestamp:t+2000})''');assert 'recovering' in page.locator('#gpsStatus').inner_text()
 page.evaluate('''()=>fakeGPS({coords:{longitude:101.7012,latitude:3.1,accuracy:5},timestamp:t+4000})''');assert 'matched' in page.locator('#gpsStatus').inner_text();page.locator('#gpsStop').click()
 page.set_content(markup('offline-rail.html'))
 for f in ['rail-backup.js','ktm-offline.js','offline-rail-ui.js']:script(f)
 page.locator('#railFrom').select_option('KTMPK:0');page.locator('#railTo').select_option('KTMPK:33');page.locator('#railPlan').click();assert 'KTM Komuter' in page.locator('#railOutput').inner_text();assert 'Pelabuhan Klang' in page.locator('#railOutput').inner_text();page.get_by_text('Exclude lines',exact=True).click();page.locator('#railExclude input[value=KTMPK]').check();page.locator('#railPlan').click();assert not page.locator('#railOutput').inner_text();assert not errors,errors;b.close()
print('V72 simulated GPS signal loss/recovery and KTM route selection passed')
