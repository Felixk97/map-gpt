"""RC97 observed progress and stale GPS display using simulated fixes."""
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
 p.evaluate('''()=>{let time=Date.now();Date.now=()=>time;window.cleared=0;Object.defineProperty(navigator,'geolocation',{configurable:true,value:{watchPosition(cb,err){window.fix=cb;window.gpsError=err;return 7},clearWatch(){window.cleared++}}});window.advance=(ms)=>{time+=ms};window.send=(coord,accuracy=10)=>{time+=3000;window.fix({coords:{longitude:coord[0],latitude:coord[1],accuracy},timestamp:time})};}''')
 for f in ['rail-backup.js','ktm-offline.js','transit-guide.js','rapid-fares.js','fare-data.js','workbook-fares.js','journey-fares.js','offline-rail-details.js','offline-rail-ui.js']:p.add_script_tag(path=str(root/'assets'/f))
 p.evaluate('''()=>{const line=RailBackup.lines.find(l=>l.id==='KGL');document.getElementById('railFrom').value=line.stops[5].id;document.getElementById('railTo').value=line.stops[7].id;window.line=line;}''')
 p.locator('#railPlan').click();p.get_by_role('button',name='Start guidance').click()
 # Android adapters can deny during registration and return a retired watch ID.
 p.evaluate('''()=>{window.savedGeo=navigator.geolocation;window.retired=[];Object.defineProperty(navigator,'geolocation',{configurable:true,value:{watchPosition(cb,err){window.retiredFix=cb;err({code:1});return 17},clearWatch(id){retired.push(id)}}});}''')
 p.get_by_role('button',name='Enable GPS').click()
 assert p.get_by_role('button',name='Enable GPS').is_visible(),'denial left an active watch'
 assert p.evaluate('retired.join(",")')=='17','retired handle was not cleared'
 assert p.get_by_text('GPS unavailable · follow station signs',exact=True).is_visible()
 p.evaluate('''()=>Object.defineProperty(navigator,'geolocation',{configurable:true,value:savedGeo})''')
 p.get_by_role('button',name='Enable GPS').click()
 p.evaluate('''()=>{retiredFix(null);fix(null);}''')
 assert p.get_by_text('GPS uncertain · follow signs',exact=True).is_visible()
 p.evaluate('()=>{send(line.stops[7].coord);send(line.stops[7].coord)}')
 assert 'Confirm' in p.locator('.rail-guide-alert').inner_text()
 p.get_by_role('button',name='I have boarded').click();p.evaluate('()=>{send(line.stops[6].coord);send(line.stops[6].coord)}');assert 'Approaching' in p.locator('.rail-guide-alert').inner_text();assert '1 stop remaining' in p.locator('.rail-live-guide').inner_text();assert 'Last observed:' in p.locator('.rail-live-guide').inner_text()
 # An underground timeout is not permission denial: keep the existing watch.
 p.evaluate('gpsError({code:3})')
 assert p.get_by_role('button',name='Disable GPS').is_visible(),'timeout stopped reminders'
 assert p.evaluate('cleared')==0
 assert 'Last observed:' not in p.locator('.rail-live-guide').inner_text()
 assert p.get_by_text('GPS temporarily unavailable · waiting for a fresh fix',exact=True).is_visible()
 p.evaluate('()=>{send(line.stops[6].coord);send(line.stops[6].coord)}')
 assert '1 stop remaining' in p.locator('.rail-live-guide').inner_text()
 p.evaluate('advance(16000)');p.get_by_text('GPS signal delayed · follow station announcements',exact=True).wait_for(timeout=5000);assert 'Last observed:' not in p.locator('.rail-live-guide').inner_text();p.evaluate('()=>{send(line.stops[7].coord);send(line.stops[7].coord)}');assert 'Near' in p.locator('.rail-guide-alert').inner_text();p.evaluate('()=>{send(line.stops[8].coord);send(line.stops[8].coord)}');assert 'Possible missed station' in p.locator('.rail-guide-alert').inner_text();p.get_by_role('button',name='I have arrived').click();assert 'Journey completed' in p.locator('.rail-live-guide').inner_text();assert p.evaluate('cleared')==1;p.get_by_role('button',name='Finish').click();assert p.get_by_role('button',name='Start guidance').is_visible()
 # Re-plan and confirm transfer manually without GPS.
 p.evaluate('''()=>{const a=RailBackup.lines.find(l=>l.name.toLowerCase().includes('kelana jaya')),b=RailBackup.lines.find(l=>l.id==='KGL');document.getElementById('railFrom').value=a.stops.find(s=>s.name.toLowerCase().includes('kl sentral')).id;document.getElementById('railTo').value=b.stops.find(s=>s.name==='BUKIT BINTANG').id;}''');p.locator('#railPlan').click();p.get_by_role('button',name='Start guidance').click();p.get_by_role('button',name='I have boarded').click();p.get_by_role('button',name='I have got off').click();assert 'Transfer' in p.locator('.rail-live-guide').inner_text();assert p.get_by_role('button',name='I have boarded').is_visible();p.get_by_role('button',name='End guidance').click();assert p.get_by_role('button',name='Start guidance').is_visible();assert not errors,errors
 b.close();print('PASS: observed stop progress, delayed GPS fallback, arrival/missed alerts and cleanup')
