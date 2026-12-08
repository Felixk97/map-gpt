from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from browser_config import browser_options
from PIL import Image
from io import BytesIO
root=Path(__file__).resolve().parents[1]; soup=BeautifulSoup((root/'index.html').read_text(),'html.parser')
markup=''.join(str(soup.find(id=i)) for i in ['mapRescueOpen','mapRescue','mapAvailability','offlineMainMap'])
buf=BytesIO();Image.new('RGB',(256,256),'#abc8a3').save(buf,'PNG');tile=buf.getvalue()
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox'])
 for width,height in [(1366,820),(390,844)]:
  page=b.new_page(viewport={'width':width,'height':height}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.route('https://tile.openstreetmap.org/**',lambda r:r.fulfill(status=200,content_type='image/png',body=tile));page.route('**/*',lambda r:r.fallback() if 'tile.openstreetmap.org' in r.request.url else r.abort())
  page.set_content('<div class="app map-starting"><aside class="sidebar">Main controls</aside><div class="map-wrap"><div class="map maplibregl-map" id="map"><canvas id="test" width="256" height="256"></canvas></div>'+markup+'</div></div>')
  page.add_style_tag(content='.app{height:95vh;display:grid;grid-template-columns:30% 70%}.map-wrap{position:relative;min-height:0}.map{position:absolute;inset:0}.map-availability{position:absolute;inset:0}@media(max-width:760px){.app{grid-template-columns:1fr;grid-template-rows:30% 70%}}')
  page.add_style_tag(path=str(root/'assets/interface-v86.css'));page.add_style_tag(path=str(root/'assets/map-rescue.css'));page.add_style_tag(content='.maplibregl-map{position:relative;overflow:hidden}')
  assert page.locator('#map').evaluate("e=>getComputedStyle(e).position==='absolute' && e.clientHeight===e.parentElement.clientHeight && e.clientWidth===e.parentElement.clientWidth")
  page.add_script_tag(path=str(root/'assets/map-health.js'));page.add_script_tag(path=str(root/'assets/map-rescue.js'))
  assert page.evaluate("MapHealth.samplePixels(document.getElementById('test')).colors===0")
  page.evaluate("let c=document.getElementById('test').getContext('2d');c.fillStyle='#abcdef';c.fillRect(0,0,256,256)")
  assert page.evaluate("MapHealth.samplePixels(document.getElementById('test')).colors===1")
  page.evaluate("let c=document.getElementById('test').getContext('2d');for(let i=0;i<16;i++){c.fillStyle=`rgb(${i*16},${255-i*16},64)`;c.fillRect(i*16,0,16,256)}")
  assert page.evaluate("MapHealth.samplePixels(document.getElementById('test')).colors>12")
  page.wait_for_function("document.querySelector('#mapRescueStatus').textContent.includes('visible tiles')",timeout=10000)
  assert page.locator('#mapRescue').is_visible()
  page.evaluate("window.dispatchEvent(new Event('marauder-map-ready'))")
  assert page.locator('#mapRescue').is_hidden();assert page.locator('.sidebar').evaluate('e=>!e.inert')
  page.evaluate("window.dispatchEvent(new Event('marauder-map-failed'))")
  assert page.locator('#mapRescue').is_visible()
  page.evaluate("window.dispatchEvent(new Event('offline'))")
  assert page.locator('#mapRescue').is_hidden();assert not errors,errors;page.close()
 b.close()
print('PASS: late vendor positioning override prevented; real canvas blank/color sampling; delayed image fallback and verified-ready handoff on desktop/mobile')
