from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
soup=BeautifulSoup((root/'stations.html').read_text(),'html.parser')
for script in soup.find_all('script'):script.decompose()
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844});p.set_default_timeout(5000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(str(soup))
 for f in ['transit-guide.js','passenger-upgrades.js','station-directory-ui.js']:p.add_script_tag(path=str(root/'assets'/f))
 p.locator('#search').fill('Pavilion');assert p.locator('#results details').count()==1;assert 'Exit D' in p.locator('#results details').inner_text();assert p.locator('#results details').get_attribute('open') is not None
 p.locator('#line').select_option('KJ');assert p.locator('#results details').count()==0
 p.locator('#line').select_option('');p.locator('#search').fill('TRX');assert p.locator('#results details').count()==2
 p.locator('#search').fill('Bukit Bintang');assert p.locator('#results details').count()==2; p.locator('#referenceFilter').select_option('both');assert p.locator('#results details').count()==1; p.locator('#results summary').click();assert p.get_by_text('Platform reference',exact=True).count()==2; p.locator('#referenceFilter').select_option('');
 p.set_viewport_size({'width':1280,'height':820});p.locator('#search').fill('Jalan Alor');assert 'Exit A' in p.locator('#results').inner_text();assert not errors,errors
 b.close();print('Station directory: landmark search, line filter, TRX and desktop/mobile layout passed')
