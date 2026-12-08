from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
import json
root=Path(__file__).resolve().parents[1]
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);ctx=b.new_context(viewport={'width':390,'height':844});page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(url+'offline-nav.html');page.evaluate('''async()=>{await navigator.serviceWorker.register('./offline-worker.js');await navigator.serviceWorker.ready;await new Promise(r=>{if(navigator.serviceWorker.controller)r();else navigator.serviceWorker.addEventListener('controllerchange',r,{once:true})});OfflineNav.save(localStorage,{mode:'wheelchair',from:'Test station',to:'Test entrance',points:[[101.7,3.1],[101.702,3.1],[101.704,3.1]],steps:[{point:[101.702,3.1],instruction:'Turn left'}],target:[101.704,3.1]});}''')
  ctx.set_offline(True);page.reload();page.get_by_role('button',name='Open route').click();assert 'wheelchair' in page.locator('#routeInfo').inner_text()
  page.evaluate('''()=>{Object.defineProperty(navigator,'geolocation',{configurable:true,value:{watchPosition(fn){window.fakeGPS=fn;return 1},clearWatch(){}}});}''')
  page.locator('#gpsStart').click();page.evaluate('''()=>fakeGPS({coords:{longitude:101.701,latitude:3.1,accuracy:5},timestamp:Date.now()})''');assert '25%' in page.locator('#routeProgress').inner_text();assert 'Turn left' in page.locator('#routeNext').inner_text()
  page.evaluate('''()=>fakeGPS({coords:{longitude:101.71,latitude:3.11,accuracy:5},timestamp:Date.now()})''');assert 'Away from saved path' in page.locator('#gpsStatus').inner_text();assert not page.locator('#routeNext').inner_text()
  page.locator('#gpsStop').click();page.get_by_role('link',name='Rail planner').click();page.locator('#railFrom').select_option('KGL:16');page.locator('#railTo').select_option('KJ:18');page.locator('#railPlan').click();assert 'service(s)' in page.locator('#railStatus').inner_text();assert 'MRT Kajang Line' in page.locator('#railOutput').inner_text()
  page.goto(url);assert 'Saved walking' in page.locator('h1').inner_text();assert page.locator('a[href="tel:999"]').count()==1;assert not errors,errors;b.close()
 print('V66 actual localhost service worker offline reload, cached rail routing, simulated GPS match and off-route safety checks passed')
finally: server.shutdown()
