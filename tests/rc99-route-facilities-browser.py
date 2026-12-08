from pathlib import Path
import re
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
panel=re.search(r'<section id="routePlaces".*?</section>',(root/'index.html').read_text(),re.S).group()
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page();p.set_default_timeout(6000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content('<div class="app">'+panel+'</div>')
 for f in ['nawira','route-places','explore-batch','route-places-ui']:p.add_script_tag(path=str(root/'assets'/f'{f}.js'))
 p.evaluate('''()=>{window.calls=[];window.fail=false;Nawira.load=async()=>({parking:[{name:'Far car park',coord:[102,3]}]});window.fetch=async(url,opts)=>{calls.push(url);if(fail||url.includes('overpass-api.de'))return {ok:false};let q=opts.body.get('data');let amenity=q.includes('charging_station')?'charging_station':q.includes('parking')?'parking':'fuel';return {ok:true,json:async()=>({elements:[{type:'node',id:2,lon:101.009,lat:3,tags:{amenity,name:'Online '+amenity}}]})}};RoutePlacesUI.set({coord:[101.01,3],name:'Mall'},{geometry:{coordinates:[[101,3],[101.01,3]]}},{show:()=>({remove(){}}),choose(){},walk:async()=>null});}''')
 p.evaluate("RoutePlacesUI.search('parking')");p.get_by_text('Online parking',exact=True).wait_for();assert p.evaluate('calls.length')==2
 p.evaluate("RoutePlacesUI.search('parking')");p.get_by_text('Online parking',exact=True).wait_for();assert p.evaluate('calls.length')==2
 p.evaluate("RoutePlacesUI.search('parking',true)");p.get_by_text('Online parking',exact=True).wait_for();assert p.evaluate('calls.length')==4
 p.evaluate("fail=true;RoutePlacesUI.search('ev')");p.get_by_text('Retry online search',exact=True).wait_for();assert 'Search incomplete' in p.locator('#rpStatus').inner_text();assert p.evaluate('calls.length')==6
 p.evaluate('fail=false');p.get_by_text('Retry online search',exact=True).click();p.get_by_text('Online charging_station',exact=True).wait_for();assert p.evaluate('calls.length')==8
 p.evaluate("Object.defineProperty(navigator,'onLine',{value:false,configurable:true});RoutePlacesUI.search('fuel')");p.get_by_text('Retry online search',exact=True).wait_for();assert 'Offline:' in p.locator('#rpStatus').inner_text();assert p.evaluate('calls.length')==8
 assert not errors,errors;b.close();print('PASS: local miss, fallback endpoint, cached response, explicit refresh, failure/retry, offline guard')
