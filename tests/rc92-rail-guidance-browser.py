"""Offline planner guide UI with simulated geolocation, no live service requests."""
from pathlib import Path
import re
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844});p.set_default_timeout(5000)
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content(re.sub(r'<script\b[^>]*>.*?</script>','',(root/'offline-rail.html').read_text(),flags=re.S))
 p.add_style_tag(path=str(root/'assets/offline-nav.css'))
 p.evaluate('''()=>{let time=Date.now();Date.now=()=>time;window.cleared=0;Object.defineProperty(navigator,'geolocation',{configurable:true,value:{watchPosition(cb){window.fix=cb;return 7},clearWatch(){window.cleared++}}});window.send=(coord,accuracy=10)=>{time+=3000;window.fix({coords:{longitude:coord[0],latitude:coord[1],accuracy},timestamp:time})};}''')
 for f in ['rail-backup.js','ktm-offline.js','transit-guide.js','rapid-fares.js','fare-data.js','workbook-fares.js','journey-fares.js','offline-rail-details.js','offline-rail-ui.js']:p.add_script_tag(path=str(root/'assets'/f))
 p.evaluate('''()=>{const line=RailBackup.lines.find(l=>l.id==='KGL');document.getElementById('railFrom').value=line.stops[5].id;document.getElementById('railTo').value=line.stops[7].id;window.line=line;}''')
 p.locator('#railPlan').click();p.get_by_role('button',name='Start guidance').click();p.get_by_role('button',name='Enable GPS').click();p.evaluate('()=>{send(line.stops[7].coord);send(line.stops[7].coord)}');assert 'Confirm' in p.locator('.rail-guide-alert').inner_text()
 p.get_by_role('button',name='I have boarded').click();p.evaluate('()=>{send(line.stops[6].coord);send(line.stops[6].coord)}');assert 'Approaching' in p.locator('.rail-guide-alert').inner_text();p.evaluate('()=>{send(line.stops[7].coord);send(line.stops[7].coord)}');assert 'Near' in p.locator('.rail-guide-alert').inner_text();p.evaluate('()=>{send(line.stops[8].coord);send(line.stops[8].coord)}');assert 'Possible missed station' in p.locator('.rail-guide-alert').inner_text();p.get_by_role('button',name='I have arrived').click();assert 'Journey completed' in p.locator('.rail-live-guide').inner_text();assert p.evaluate('cleared')==1;p.get_by_role('button',name='Finish').click();assert p.get_by_role('button',name='Start guidance').is_visible()
 # Re-plan and confirm transfer manually without GPS.
 p.evaluate('''()=>{const a=RailBackup.lines.find(l=>l.name.toLowerCase().includes('kelana jaya')),b=RailBackup.lines.find(l=>l.id==='KGL');document.getElementById('railFrom').value=a.stops.find(s=>s.name.toLowerCase().includes('kl sentral')).id;document.getElementById('railTo').value=b.stops.find(s=>s.name==='BUKIT BINTANG').id;}''');p.locator('#railPlan').click();p.get_by_role('button',name='Start guidance').click();p.get_by_role('button',name='I have boarded').click();p.get_by_role('button',name='I have got off').click();assert 'Transfer' in p.locator('.rail-live-guide').inner_text();assert p.get_by_role('button',name='I have boarded').is_visible();p.get_by_role('button',name='End guidance').click();assert p.get_by_role('button',name='Start guidance').is_visible();assert not errors,errors
 b.close();print('PASS: offline guide, boarding gate, approach/arrival/missed alerts, GPS cleanup, manual transfer')
