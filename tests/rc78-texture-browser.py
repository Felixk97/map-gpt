"""Real IndexedDB texture persistence on an intercepted, isolated test origin."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page();p.set_default_timeout(8000)
 p.route('https://texture-fixture.test/**',lambda route:route.fulfill(status=200,content_type='text/html',body='<html><body>Texture fixture</body></html>'))
 p.goto('https://texture-fixture.test/')
 p.add_script_tag(path=str(root/'assets/regional-view.js'))
 p.evaluate('''async()=>{const a=RegionalView.textureLibrary(indexedDB);await a.clear();const c=document.createElement('canvas');c.width=c.height=16;const png=await new Promise(r=>c.toBlob(r,'image/png'));await a.save('brick',png);await a.save('wood',png);}''')
 p.reload();p.add_script_tag(path=str(root/'assets/regional-view.js'))
 assert p.evaluate('''async()=>{const a=RegionalView.textureLibrary(indexedDB);const records=await a.list();const images=await Promise.all(records.map(r=>createImageBitmap(r.blob)));const ok=records.map(r=>r.material).join(',')==='brick,wood'&&images.every(i=>i.width===16);images.forEach(i=>i.close());await a.remove('brick');return ok&&(await a.list()).length===1;}''')
 p.reload();p.add_script_tag(path=str(root/'assets/regional-view.js'))
 assert p.evaluate('''async()=>{const a=RegionalView.textureLibrary(indexedDB);if((await a.list())[0]?.material!=='wood')return false;await a.clear();return (await a.list()).length===0;}''')
 print('PASS: actual IndexedDB texture persistence, image decoding after reload, individual removal, clear all')
 b.close()
