from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
import re
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844});p.set_default_timeout(6000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content(re.sub(r'<script\b[^>]*>.*?</script>','',(root/'offline-nav.html').read_text(),flags=re.S));p.add_style_tag(path=str(root/'assets/offline-nav.css'))
 p.evaluate('''()=>{const data={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>data[k]||null,setItem:(k,v)=>data[k]=v,removeItem:k=>delete data[k]}});}''')
 for f in ['lanes','smart-tools','offline-nav','gps-recovery','offline-area','offline-cues','offline-replan','region-pack','shared-map-store','offline-main-map','destination-access','parked-vehicle','parking-journey']:p.add_script_tag(path=str(root/'assets'/f'{f}.js'))
 p.evaluate('''()=>{for(const [to,d] of [['Office',.003],['Home',.001],['Shop',.002]]) OfflineNav.save(localStorage,{mode:'drive',from:'Origin',to,points:[[101.698,3.1],[101.698+d,3.1]],steps:[]});}''')
 p.add_script_tag(path=str(root/'assets/offline-nav-ui.js'))
 cards=p.locator('.saved-route-card');assert cards.count()==3
 p.locator('#routeSort').select_option('shortest');assert 'Home' in cards.first.inner_text()
 office=cards.filter(has_text='Office');office.get_by_role('button',name='Add favourite').click();assert 'Office' in cards.first.inner_text()
 cards.first.get_by_role('button',name='Rename').click();cards.first.get_by_role('textbox',name='Custom route name').fill('Daily commute');cards.first.get_by_role('button',name='Save',exact=True).click();assert 'Daily commute' in cards.first.inner_text()
 p.locator('#routeFilter').fill('commute');assert cards.count()==1;p.locator('#routeFilter').fill('');p.locator('#routeFavourites').click();assert cards.count()==1
 assert p.evaluate('OfflineNav.read(localStorage).find(r=>r.label==="Daily commute").pinned===true');p.locator('#routeFavourites').click();assert cards.count()==3
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors,errors
 p.screenshot(path='/mnt/data/RC99-saved-routes-preview.png',full_page=True);b.close()
 print('PASS: saved route name, pin, favourite filter, sort, search, persistence, mobile layout')
