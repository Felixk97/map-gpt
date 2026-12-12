"""Actual localhost service worker test. Requires Python Playwright and a browser. No map/API requests."""
import os,re
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
worker=(root/'offline-worker.js').read_text()
cache=re.search(r"\bCACHE='([^']+)'",worker)[1]
count=len(re.findall(r"'[^']+'",re.search(r'FILES=(\[[^\]]+\])',worker)[1]))
state={'fail_home':False}
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
    def do_GET(self):
        if state['fail_home'] and self.path.split('?')[0] in ('/','/index.html'):
            self.send_error(503);return
        super().do_GET()
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
try:
    with sync_playwright() as pw:
        engine=os.environ.get('TEST_BROWSER','chromium')
        opts={'headless':True}
        if os.environ.get('TEST_BROWSER_PATH'):opts['executable_path']=os.environ['TEST_BROWSER_PATH']
        b=getattr(pw,engine).launch(**opts)
        context=b.new_context(viewport={'width':390,'height':844})
        p=context.new_page();p.set_default_timeout(20000)
        p.goto(base+'offline-nav.html',wait_until='domcontentloaded')
        p.evaluate("async()=>{await navigator.serviceWorker.register('./offline-worker.js');await navigator.serviceWorker.ready;}")
        p.wait_for_function('navigator.serviceWorker.controller!==null')
        assert p.evaluate('async ([name,count])=>(await (await caches.open(name)).keys()).length===count',[cache,count])
        assert p.evaluate('async name=>{const r=await (await caches.open(name)).match(new URL("assets/offline-area-ui.js",location.href));return (await r.text()).includes("marauder-offline-area-selection.v1");}',cache)
        p.evaluate("localStorage.setItem('local-test-checkpoint','retained')")
        context.set_offline(True)
        for url in ['offline-nav.html','offline-nav.html?source=test','offline-rail.html','offline.html','']:
            p.goto(base+url,wait_until='domcontentloaded')
            assert p.evaluate("localStorage.getItem('local-test-checkpoint')")=='retained'
            assert 'ERR_' not in p.title()
        assert p.locator('#areaStatus').is_visible()
        p.goto(base+'stations.html',wait_until='domcontentloaded')
        assert p.locator('#results details').count()==40
        p.locator('#results summary').first.click()
        p.locator('#more').click()
        assert p.locator('#results details').count()==80
        assert p.locator('#results details').first.get_attribute('open') is not None
        context.set_offline(False);state['fail_home']=True
        p.goto(base+'index.html',wait_until='domcontentloaded');assert p.locator('#areaStatus').is_visible()
        b.close()
    print(f'{engine}: actual offline cache installation ({count} files), reload, query links, preserved local state and 503 fallback passed')
finally:server.shutdown();server.server_close()
