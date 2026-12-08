"""Local content simulation of the rail planner, station detail prefill and drawer URL."""
from pathlib import Path
import re
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844});p.set_default_timeout(5000)
 def load(name,js):
  html=(root/name).read_text();p.set_content(re.sub(r'<script\b[^>]*>.*?</script>','',html,flags=re.S));
  for f in js:p.add_script_tag(path=str(root/'assets'/f))
 load('offline-rail.html',['rail-backup.js','ktm-offline.js','transit-guide.js','rapid-fares.js','fare-data.js','workbook-fares.js','journey-fares.js','offline-rail-details.js','offline-rail-ui.js'])
 p.evaluate('''()=>{for(const [id,name] of [['railFrom','TUN RAZAK EXCHANGE'],['railTo','BUKIT BINTANG']]){const el=document.getElementById(id);el.value=[...el.options].find(o=>o.value.startsWith('KGL:')&&o.textContent===name).value;}}''')
 p.locator('#railPlan').click();assert p.locator('.rail-fare-summary').count()==1;assert 'Usual platform 2' in p.locator('.rail-platform-reference').first.inner_text();assert 'BUKIT BINTANG' in p.locator('.rail-platform-reference').first.inner_text();assert 'Fare' in p.locator('.rail-fare-summary').inner_text();p.get_by_label('Fare payment type').select_option('concession');p.get_by_text('Ticket breakdown').click();assert p.locator('.rail-fare-summary details').evaluate('(el)=>el.open')
 # Simulate query string without relying on prohibited localhost navigation.
 p.set_content(re.sub(r'<script\b[^>]*>.*?</script>','',(root/'stations.html').read_text(),flags=re.S));p.evaluate("""()=>{const Original=URLSearchParams;window.URLSearchParams=class extends Original{constructor(s){super(s===''?'station=TRX':s)}};}""")
 for f in ['transit-guide.js','passenger-upgrades.js','station-directory-ui.js']:p.add_script_tag(path=str(root/'assets'/f))
 assert p.locator('#search').input_value()=='TRX';assert p.locator('#results details[open]').count()==2;assert 'TUN RAZAK EXCHANGE' in p.locator('#results').inner_text();p.locator('#search').fill('Bukit Bintang');assert 'BUKIT BINTANG' in p.locator('#results').inner_text()
 p.set_content('<base href="https://fixture.invalid/app/"><main><button id="open">Station</button></main>');p.add_script_tag(path=str(root/'assets/map-route-drawer.js'));assert p.evaluate("MapRouteDrawer.openStation('Tun Razak Exchange & test',document.getElementById('open'))");url=p.locator('dialog iframe').get_attribute('src');assert 'station=Tun+Razak+Exchange+%26+test' in url;assert not p.evaluate("MapRouteDrawer.openStation('')");p.get_by_role('button',name='Close stations').click();p.wait_for_function("!document.querySelector('dialog')");b.close()
 print('PASS: offline route, fare selector and breakdown, platform reference, station prefill and drawer URL (simulated pages)')
