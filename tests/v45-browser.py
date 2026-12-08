from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
from browser_config import browser_options
p=Path(__file__).resolve().parents[1]
s=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(p)));Thread(target=s.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{s.server_port}/offline.html'
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);ctx=b.new_context(viewport={'width':360,'height':640});page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(url);page.evaluate('''async()=>{OfflineJourney.save(localStorage,{legs:[{kind:'rail',route:'MRT',from:'Alpha',to:'Beta',direction:'North',boardingPlatform:'2',alightingPlatform:'1',stops:['Alpha','Beta']}]});await navigator.serviceWorker.register('./offline-worker.js');await navigator.serviceWorker.ready;await new Promise(resolve=>{if(navigator.serviceWorker.controller)resolve();else navigator.serviceWorker.addEventListener('controllerchange',resolve,{once:true})})}''');ctx.set_offline(True);page.reload();page.get_by_role('button',name='Open',exact=True).click();assert page.locator('#platform').inner_text()=='Platform 2';assert page.locator('#next').is_enabled();page.locator('#next').click();assert 'Arrival platform/bay 1' in page.locator('#timing').inner_text();page.get_by_role('button',name='Delete').click();assert 'No saved journeys' in page.locator('#state').inner_text();assert not errors,errors;b.close();print('V45 cached viewer reload in offline browser, Next-only boarding, arrival platform and deletion passed')
finally:s.shutdown()
