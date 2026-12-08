"""Rail preview handoff and display using local fixture, no real WebGL claims."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
from bs4 import BeautifulSoup
import re
root=Path(__file__).resolve().parents[1]
fixture=re.search(r"fixture='''(.*?)'''",(root/'tests/rc77-map-browser.py').read_text(),re.S).group(1)
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844});p.set_default_timeout(6000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 # Test embedded rail planner station filter and map action visibility.
 p.set_content(re.sub(r'<script\b[^>]*>.*?</script>','',(root/'offline-rail.html').read_text(),flags=re.S))
 p.evaluate("""()=>{const Original=URLSearchParams;window.URLSearchParams=class extends Original{constructor(s){super(s===''?'embedded=1&map=1&from=TRX':s)}};}""")
 for f in ['rail-backup.js','ktm-offline.js','transit-guide.js','rapid-fares.js','fare-data.js','workbook-fares.js','journey-fares.js','offline-rail-details.js','offline-rail-ui.js']:p.add_script_tag(path=str(root/'assets'/f))
 assert p.get_by_label('Search boarding station').input_value()=='TRX';assert p.locator('#railFrom option').count()==2
 p.evaluate("""()=>{const from=document.getElementById('railFrom'),to=document.getElementById('railTo');from.value=[...from.options].find(o=>o.value.startsWith('KGL:')).value;to.value=[...to.options].find(o=>o.value.startsWith('KGL:')&&o.textContent==='BUKIT BINTANG').value;}""")
 p.locator('#railPlan').click();assert p.get_by_role('button',name='Show on map').is_visible();assert p.locator('.rail-fare-summary').is_visible()
 p.evaluate("""()=>{const from=document.getElementById('railFrom'),to=document.getElementById('railTo');document.querySelector('input[aria-label=\"Search boarding station\"]').value='';document.querySelector('input[aria-label=\"Search boarding station\"]').dispatchEvent(new Event('input'));from.value=[...from.options].find(o=>o.value.startsWith('KJ:')&&o.textContent.startsWith('KL SENTRAL')).value;to.value=[...to.options].find(o=>o.value.startsWith('KGL:')&&o.textContent==='BUKIT BINTANG').value;}""");p.locator('#railPlan').click();assert p.get_by_text('Transfer guidance',exact=True).is_visible();p.get_by_text('Transfer guidance',exact=True).click();assert 'MRT link' in p.locator('#railOutput').inner_text()
 # Both viewer entry points, same-origin frame message simulated, actual canvas drawing.
 for name,width,height in [('offline-area.html',1100,820),('index.html',390,844)]:
  p.set_viewport_size({'width':width,'height':height});soup=BeautifulSoup((root/name).read_text(),'html.parser');p.set_content('<html><head><base href="https://fixture.invalid/app/"></head><body><main>'+str(soup.find(id='regionMapView'))+'</main></body></html>');p.add_style_tag(path=str(root/'assets/offline-nav.css'));p.add_style_tag(path=str(root/'assets/regional-shell.css'))
  for f in ['offline-rail-details.js','regional-view.js','map-route-drawer.js']:p.add_script_tag(path=str(root/'assets'/f))
  p.evaluate(fixture);p.wait_for_function('!viewer.view().loading');p.evaluate("""()=>{viewer.setCurrentRoute({points:[[100.65,4.24],[100.651,4.241]]});const s=document.querySelector('#regionSavedRoute');s.value='current';s.onchange();}""")
  p.evaluate("""()=>{window.railFixture={legs:[{route:'Fixture rail',color:'#047940',stops:[{name:'First station',coord:[100.65,4.24]},{name:'Second station',coord:[100.65+510/111000,4.24+30/111000]},{name:'Outside station',coord:[101.7,3.1]}]}]};window.captured=0;const real=OfflineRailDetails.drawPreview;OfflineRailDetails.drawPreview=(...a)=>{captured++;return real(...a)};}""")
  assert p.evaluate("MapRouteDrawer.open('#rail')");p.evaluate("""()=>{const f=document.querySelector('iframe');f.removeAttribute('src');f.srcdoc='<p>Fixture rail planner</p>';window.dispatchEvent(new MessageEvent('message',{source:window,origin:location.origin,data:{type:'marauder-show-rail-preview',journey:railFixture}}));}""");assert p.locator('dialog').is_visible()
  p.evaluate("""()=>window.dispatchEvent(new MessageEvent('message',{source:document.querySelector('iframe').contentWindow,origin:location.origin,data:{type:'marauder-show-rail-preview',journey:railFixture}}))""");p.wait_for_function("!document.querySelector('dialog')");p.wait_for_function('captured>0');assert p.locator('#regionRailPreview').is_visible();assert 'Partial map coverage' in p.locator('#regionRailPreviewNote').inner_text();assert 'not track geometry' in p.locator('#regionMapBadgeText').inner_text();p.locator('#regionRailClear').click();assert p.locator('#regionRailPreview').is_hidden();assert p.locator('#regionSavedRoute').input_value()=='current';assert p.evaluate('network===0');p.locator('#regionMapClose').click();assert not errors,errors
 b.close();print('PASS: station prefill, fare retention, rail show action, desktop/mobile preview drawing, partial coverage and clear, invalid frame rejection')
