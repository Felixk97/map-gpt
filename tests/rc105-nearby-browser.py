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
<div id="explore"><button class="chip" data-kind="parking">Parking</button><button class="chip" data-kind="clinic">Clinics</button><button class="chip" data-kind="restaurant">Restaurants</button><button class="chip" data-kind="hospital">Hospitals</button></div><button id="refreshExplore">Search this map area</button><button id="clearExplore">Clear selected categories</button><div id="nearbyResults"></div><p id="status"></p>
<script>
function $(id){return document.getElementById(id)};window.mapReady=true;window.centre={lng:101.7,lat:3.1};window.map={getCenter:()=>window.centre,flyTo:()=>{}};
window.Nawira={load:async()=>({parking:[{name:"Bundled parking",coord:[101.701,3.101]}]})};function status(v){document.getElementById('status').textContent=v};
function addMarker(coord,color,name,kind){return {remove(){}}};function distance(a,b){return Math.hypot((a[0]-b[0])*100,(a[1]-b[1])*100)};
function chooseNearbyDestination(){};window.requestLog=[];window.failFirst=false;window.failAll=false;
window.fetch=async(url,opts)=>{requestLog.push({url,body:opts.body});await new Promise(r=>setTimeout(r,900));if(failAll||(failFirst&&url.includes('overpass-api.de')))return {ok:false};return {ok:true,json:async()=>({elements:[{type:'node',id:1,lon:101.701,lat:3.101,tags:{amenity:'parking',name:'Central Parking'}},{type:'node',id:2,lon:101.702,lat:3.102,tags:{amenity:'clinic',name:'Clinic A'}},{type:'node',id:3,lon:101.703,lat:3.103,tags:{amenity:'restaurant',name:'Cafe B'}},{type:'node',id:4,lon:101.704,lat:3.104,tags:{amenity:'hospital',name:'Hospital D'}}]})};};
</script></body></html>'''
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox'])
 p=b.new_page(viewport={'width':900,'height':800});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content(fixture)
 p.add_script_tag(path=str(root/'assets/explore-batch.js'))
 p.add_script_tag(content=block)
 p.evaluate("document.querySelectorAll('[data-kind=parking],[data-kind=restaurant]').forEach(b=>b.click())")
 p.wait_for_function("document.querySelectorAll('.explore-result-card').length===1",timeout=5000)
 assert 'Bundled parking' in p.locator('#nearbyResults').inner_text()
 assert 'Searching' in p.locator('#nearbyResults').inner_text()
 p.wait_for_function("document.querySelectorAll('.explore-result-card').length===2",timeout=5000)
 assert p.evaluate('requestLog.length')==1
 p.evaluate('window.centre={lng:101.75,lat:3.15}')
 p.locator('#refreshExplore').click()
 p.wait_for_function("requestLog.length===2",timeout=5000)
 assert p.evaluate("requestLog[1].body.includes('3.150000,101.750000')")
 assert p.locator('[data-kind=parking]').get_attribute('aria-pressed')=='true'
 assert p.locator('[data-kind=restaurant]').get_attribute('aria-pressed')=='true'
 p.locator('#clearExplore').click()
 p.wait_for_timeout(1100)
 assert p.locator('.explore-category-panel').count()==0
 assert p.locator('.explore-result-card').count()==0
 assert not errors,errors
 b.close()
print('RC105 progressive nearby search, map area refresh and cancellation passed')
