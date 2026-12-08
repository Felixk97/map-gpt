"""Local real-browser service worker install and offline reload, no live map/API requests."""
from pathlib import Path
import json, re, ast
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
meta=json.loads((root/'RELEASE_VERSION.json').read_text());cache=meta['offlineCache'];files=ast.literal_eval(re.search(r'FILES=(\[[^\]]+\])',(root/'offline-worker.js').read_text()).group(1))
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
try:
    with sync_playwright() as pw:
        b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox','--no-proxy-server'])
        context=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True)
        p=context.new_page();p.set_default_timeout(6000)
        p.goto(base+'offline-nav.html',wait_until='domcontentloaded',timeout=6000)
        assert p.title().startswith('Offline routes')
        p.evaluate("""async()=>{localStorage.setItem('rc104-test-preservation','saved');await new Promise((resolve,reject)=>{const r=indexedDB.open('rc104-test-preservation',1);r.onupgradeneeded=()=>r.result.createObjectStore('maps');r.onerror=reject;r.onsuccess=()=>{const db=r.result,t=db.transaction('maps','readwrite');t.objectStore('maps').put('saved-map','sample');t.oncomplete=()=>{db.close();resolve()};t.onerror=reject;};});await (await caches.open('marauder-offline-v192')).put('offline-nav.html',new Response('old shell'));}""")
        p.evaluate("""async()=>{await navigator.serviceWorker.register('./offline-worker.js');await navigator.serviceWorker.ready;}""")
        p.wait_for_function('navigator.serviceWorker.controller!==null',timeout=8000)
        assert p.evaluate("""async({cache,files})=>{const c=await caches.open(cache);return (await c.keys()).length===files.length&&(await Promise.all(files.map(f=>c.match(f)))).every(Boolean)&&!(await caches.keys()).includes('marauder-offline-v192')}""",{'cache':cache,'files':files})
        assert p.evaluate("""async()=>localStorage.getItem('rc104-test-preservation')==='saved'&&await new Promise((resolve,reject)=>{const r=indexedDB.open('rc104-test-preservation',1);r.onerror=reject;r.onsuccess=()=>{const db=r.result,q=db.transaction('maps').objectStore('maps').get('sample');q.onsuccess=()=>{db.close();resolve(q.result==='saved-map')};q.onerror=reject;};})""")
        context.set_offline(True)
        p.reload(wait_until='domcontentloaded',timeout=6000)
        assert p.locator('#routeLibrary').is_visible()
        p.goto(base+'offline-rail.html',wait_until='domcontentloaded',timeout=6000)
        assert 'rail' in p.title().lower()
        p.goto(base,wait_until='domcontentloaded',timeout=6000)
        assert p.locator('#regionSelect').count()==1
        b.close()
    print('Service-worker cache generation, old shell cleanup, local storage and IndexedDB preservation, offline reload, railway page and regional startup fallback passed')
finally:server.shutdown()
