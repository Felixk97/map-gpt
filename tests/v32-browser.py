from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
p=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);page=b.new_page();page.set_content(''.join(f'<section id="{id}" hidden><p class="hours-message"></p><small class="hours-source"></small><button class="hours-refresh">Refresh</button></section>' for id in ['driveHours','transitHours','navHours']))
 page.evaluate("""()=>{Date.now=()=>Date.parse('2026-11-26T17:00:00+08:00');window.fetch=async()=>({ok:true,json:async()=>({hours:'Mo-Su 09:00-18:00'})})}""")
 page.add_script_tag(path=str(p/'assets/destination-hours.js'));page.evaluate("DestinationHours.set({name:'Test shop',osm:{type:'N',id:'42',country:'malaysia'}},'drive');DestinationHours.drive(2700)")
 page.wait_for_function("document.querySelector('#navHours .hours-message').textContent.includes('Closing soon')");assert page.locator('#driveHours').is_visible();assert page.locator('#navHours').is_visible();page.evaluate('DestinationHours.drive(4200)');assert 'Expected closed' in page.locator('#navHours').inner_text();page.evaluate('DestinationHours.drive(600)');assert not page.locator('#navHours').is_visible();page.evaluate("DestinationHours.set({name:'Unknown address'},'rail');DestinationHours.transit(null)");assert 'unavailable' in page.locator('#transitHours').inner_text();assert not page.locator('#driveHours').is_visible();page.evaluate('DestinationHours.clear()');assert not page.locator('#transitHours').is_visible();b.close();print('V32 browser: ETA warning, route selection, unknown hours and clear passed')
