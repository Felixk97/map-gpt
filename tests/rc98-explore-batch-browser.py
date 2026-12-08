#!/usr/bin/env python3
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).parent))
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
html=(root/'index.html').read_text()
start=html.index('const exploreSelections=new Map(),exploreCache=new Map();')
end=html.index("document.querySelectorAll('.chip[data-kind]').forEach",start)
block=html[start:end]+html[end:html.index('\n',end)]
fixture='''<!doctype html><html><head><meta charset="utf-8"></head><body>
<div id="explore"><button class="chip" data-kind="parking">Parking</button><button class="chip" data-kind="clinic">Clinics</button><button class="chip" data-kind="restaurant">Restaurants</button><button class="chip" data-kind="hospital">Hospitals</button></div><button id="clearExplore">Clear selected categories</button><div id="nearbyResults"></div><p id="status"></p>
<script>
function $(id){return document.getElementById(id)};window.mapReady=true;window.map={getCenter:()=>({lng:101.7,lat:3.1}),flyTo:()=>{}};
window.Nawira={load:async()=>({})};function status(v){document.getElementById('status').textContent=v};
function addMarker(coord,color,name,kind){return {remove(){}}};function distance(a,b){return Math.hypot((a[0]-b[0])*100,(a[1]-b[1])*100)};
function chooseNearbyDestination(){};async function amapNearby(){return []};window.requestLog=[];window.failFirst=false;window.failAll=false;
window.fetch=async(url,opts)=>{requestLog.push({url,body:opts.body});await new Promise(r=>setTimeout(r,80));if(failAll||(failFirst&&url.includes('overpass-api.de')))return {ok:false};return {ok:true,json:async()=>({elements:[{type:'node',id:1,lon:101.701,lat:3.101,tags:{amenity:'parking',name:'Central Parking'}},{type:'node',id:2,lon:101.702,lat:3.102,tags:{amenity:'clinic',name:'Clinic A'}},{type:'node',id:3,lon:101.703,lat:3.103,tags:{amenity:'restaurant',name:'Cafe B'}},{type:'node',id:4,lon:101.704,lat:3.104,tags:{amenity:'hospital',name:'Hospital D'}}]})};};
</script></body></html>'''
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox'])
 p=b.new_page(viewport={'width':900,'height':800});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content(fixture)
 p.add_script_tag(path=str(root/'assets/explore-batch.js'))
 p.add_script_tag(content=block)
 p.evaluate("document.querySelectorAll('[data-kind=parking],[data-kind=clinic],[data-kind=restaurant]').forEach(b=>b.click())")
 p.wait_for_function("document.querySelectorAll('.explore-category-panel .explore-result-card').length===3",timeout=5000)
 assert p.evaluate('requestLog.length')==1
 assert p.evaluate("document.querySelectorAll('.explore-category-panel').length")==3
 assert p.locator('#nearbyResults').inner_text().count('places · OpenStreetMap')==3
 # Cached repeat after toggling categories off and on should not issue another request.
 p.locator('[data-kind="parking"]').click();p.locator('[data-kind="parking"]').click()
 p.wait_for_function("document.querySelectorAll('.explore-category-panel .explore-result-card').length>=3",timeout=5000)
 assert p.evaluate('requestLog.length')==1
 p.locator('#clearExplore').click();p.wait_for_function("document.querySelectorAll('.explore-category-panel').length===0")
 assert p.locator('[data-kind=parking]').get_attribute('aria-pressed')=='false'
 p.evaluate('window.failAll=true');p.locator('[data-kind=hospital]').click()
 p.locator('.explore-retry').wait_for(state='visible',timeout=5000)
 assert p.evaluate('requestLog.length')==3
 p.evaluate('window.failAll=false');p.locator('.explore-retry').click()
 p.wait_for_function("document.querySelectorAll('.explore-category-panel .explore-result-card').length===1",timeout=5000)
 assert p.evaluate('requestLog.length')==4
 assert not errors,errors
 b.close()
print('RC98 combined nearby-search browser test passed')
