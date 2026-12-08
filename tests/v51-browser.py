from pathlib import Path
import re
from playwright.sync_api import sync_playwright
from browser_config import browser_options
p=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':360,'height':640});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(re.sub(r'<script.*?</script>','',(p/'stations.html').read_text(),flags=re.S));page.add_script_tag(path=str(p/'assets/transit-guide.js'));page.add_script_tag(path=str(p/'assets/station-directory-ui.js'))
 assert '349 station entries' in page.locator('#count').inner_text();page.locator('#search').fill('Kerinchi');assert '1 station entries' in page.locator('#count').inner_text();page.locator('summary').click();assert 'platform not documented' in page.locator('#results').inner_text();assert 'GOMBAK' in page.locator('#results').inner_text();page.locator('#search').fill('Hospital Kuala Lumpur');page.locator('summary').click();assert 'Exit A' in page.locator('#results').inner_text();page.locator('#line').select_option('KJ');assert '0 station entries' in page.locator('#count').inner_text();page.locator('#line').select_option('');page.locator('#search').fill('');page.locator('#line').select_option('KTMB');assert '156 station entries' in page.locator('#count').inner_text();assert page.locator('#more').is_visible();page.locator('#more').click();assert page.locator('details').count()==80;assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors,errors;b.close()
print('V51 mobile directory: search, line filter, station details, unverified-platform labels, pagination and mobile width passed')
