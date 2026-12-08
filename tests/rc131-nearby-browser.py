from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1];s=(root/'index.html').read_text();block=s[s.index('function featureLabel('):s.index('async function searchPlaces(')];address=s[s.index("if($('amapAddress'))"):s.index("if($('refreshExplore'))")]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page();p.set_content('<button id="amapAddress">Address</button><p id="amapAddressResult" hidden></p>');p.add_script_tag(path=str(root/'assets/explore-batch.js'))
 p.add_script_tag(content="""(()=>{const location={protocol:'http:',hostname:'127.0.0.1'},navigator={onLine:true};let center={lng:101.7,lat:3.1};const mapReady=true,map={getCenter:()=>center};const $=id=>document.getElementById(id);window.calls=[];window.delay=0;const fetch=async(u,o)=>{const q=JSON.parse(o.body);calls.push(q);if(delay)await new Promise(r=>setTimeout(r,delay));return {ok:true,json:async()=>q.kind==='reverse'?{address:'Jalan Ampang',adcode:'123456789'}:{features:[{geometry:{coordinates:[101.701,3.1]},properties:{name:'Cafe',street:'Road'}},{geometry:{coordinates:[101.9,3.1]},properties:{name:'Far'}}]}};};"""+block+address+"""window.testNearby=()=>amapNearby('restaurant',[101.7,3.1],2000);window.offline=()=>navigator.onLine=false;window.move=()=>center={lng:101.8,lat:3.1};})();""")
 assert p.evaluate('testNearby().then(r=>r.map(x=>x.name))')==['Cafe'];assert p.evaluate('calls[0].category')=='restaurant'
 p.locator('#amapAddress').click();p.wait_for_function("document.getElementById('amapAddressResult').textContent.includes('123456789')")
 p.evaluate('delay=150');p.locator('#amapAddress').click();p.evaluate('move()');p.wait_for_function("document.getElementById('amapAddressResult').textContent.includes('Map moved')")
 p.evaluate('offline();calls=[]');p.locator('#amapAddress').click();assert p.evaluate('testNearby()')==[];assert p.evaluate('calls')==[];assert 'Offline' in p.locator('#amapAddressResult').inner_text();b.close()
print('PASS: nearby radius filter, reverse address display, moved-map rejection and offline isolation (mocked)')
