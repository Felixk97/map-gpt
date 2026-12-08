from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
soup=BeautifulSoup((root/'index.html').read_text(),'html.parser')
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox'])
 for width in [1100,390]:
  p=b.new_page(viewport={'width':width,'height':800}); p.set_content('<style>.chips{display:flex;flex-wrap:wrap;gap:7px}.chip{padding:8px;border:1px solid #ddd;background:#fff;border-radius:10px}</style>'+str(soup.find(id='poi-icon-style'))+str(soup.select_one('.explore-poi-chips'))+'<canvas id="iconCanvas" width="100" height="80"></canvas>')
  p.add_script_tag(path=str(root/'assets/regional-view.js'));p.add_script_tag(path=str(root/'assets/button-help.js'))
  assert p.locator('.explore-poi-chips button').count()==10
  for kind,phrase in [('parking','parking areas'),('hospital','hospitals'),('pharmacy','pharmacies'),('ev','EV charging'),('rest','rest and service')]:
   button=p.locator('button[data-kind='+kind+']');button.hover();tip=p.get_by_role('tooltip');tip.wait_for();assert phrase in tip.inner_text();p.mouse.move(0,790);tip.wait_for(state='detached')
  assert p.evaluate("""()=>{let c=document.querySelector('#iconCanvas').getContext('2d');return RegionalView.drawPoi(c,'parking',20,20)&&RegionalView.drawPoi(c,'pharmacy',50,20)&&c.getImageData(14,14,1,1).data[2]>100&&!RegionalView.drawPoi(c,'unknown',60,20)}""")
  assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
  p.close()
 b.close()
print('PASS: ten category buttons, desktop/mobile layout, hover descriptions, offline canvas icons')
