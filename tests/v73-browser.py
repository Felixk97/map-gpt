from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content('<main id="host"></main>')
 p.evaluate('''()=>{Object.defineProperty(navigator,'geolocation',{configurable:true,value:{watchPosition(fn,err){window.fakeGPS=fn;window.fakeError=err;return 1},clearWatch(){window.stopped=true}}});Object.defineProperty(navigator,'onLine',{configurable:true,value:true});}''')
 for f in ['lanes.js','smart-tools.js','offline-nav.js','gps-recovery.js','mobility-guide.js','mobility-guide-ui.js']:p.add_script_tag(path=str(root/'assets'/f))
 p.evaluate('''()=>{const a=[101.7,3.1],b=[101.701,3.1],c=[101.702,3.1],d=[101.703,3.1];window.r={mode:'cycle',from:'A',to:'D',points:[a,b,c,d],steps:[{point:b,instruction:'Turn right'},{point:c,instruction:'Continue'}],minutes:4,provider:'mock',target:d};window.calls=0;window.fail=true;MobilityGuideUI.mount(document.getElementById('host'),r,{request:async point=>{calls++;if(fail)throw Error('mock failure');return {...r,points:[point,c,d],steps:[{point:c,instruction:'Continue'}]}},draw(x){window.updated=x;},marker(){}});}''')
 p.get_by_role('button',name='Start GPS guidance').click()
 p.evaluate('''()=>{window.t=Date.now()-10000;fakeGPS({coords:{longitude:101.7,latitude:3.1,accuracy:5},timestamp:t});}''')
 assert 'Turn right' in p.locator('.mobility-guide strong').inner_text();assert 'Then: Continue' in p.locator('.mobility-guide').inner_text()
 p.get_by_role('button',name='Replan from current GPS').click();assert 'previous route retained' in p.locator('[role=status]').inner_text()
 p.get_by_role('button',name='Stop GPS guidance').click();assert p.evaluate('stopped')
 p.evaluate('''()=>{fail=false;MobilityGuideUI.mount(document.getElementById('host'),r,{request:async point=>({...r,points:[point,[101.702,3.1],r.target]}),draw(x){window.updated=x;},marker(){}});}''')
 p.get_by_role('button',name='Start GPS guidance').last.click();p.evaluate('''()=>fakeGPS({coords:{longitude:101.7001,latitude:3.1,accuracy:5},timestamp:Date.now()})''');p.get_by_role('button',name='Replan from current GPS').last.click();assert p.evaluate('updated.mode')=='cycle';assert p.evaluate('updated.target[0]')==101.703
 p.evaluate('MobilityGuideUI.stop()');assert not errors,errors;b.close()
print('V73 simulated mobility guide, failed/successful replan and stop passed')
