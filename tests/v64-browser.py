from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
p=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':390,'height':844});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content('<div class="brand">Map</div><section id="transitGuide"><header>Walk</header></section><section id="lanePanel"><div class="nav-top"><div class="nav-banner">Drive</div></div></section>')
 page.add_script_tag(path=str(p/'assets/emergency-ui.js'));page.add_style_tag(path=str(p/'assets/emergency.css'))
 links=page.get_by_role('link',name='Call 999 — Malaysia emergency services');assert links.count()==3
 for link in links.all():assert link.is_visible() and link.get_attribute('href')=='tel:999'
 assert page.locator('#emergencyDialog').count()==0;assert not errors,errors
 page.set_content((p/'emergency.html').read_text());assert page.locator('a[href="tel:999"]').count()==1
 assert page.get_by_text('Call 999',exact=True).is_visible();b.close()
print('V64 999-only links verified; no calls placed')
