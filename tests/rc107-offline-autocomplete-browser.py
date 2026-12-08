from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1];s=(root/'index.html').read_text();block=s[s.index('const selectedPlaces='):s.index('const autocompleteStates=')]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page();p.set_content('''<script>let activeMode='explore';const map={getCenter:()=>({lng:101.7,lat:3.1})};Object.defineProperty(navigator,'onLine',{value:false});window.Nawira={load:async k=>k==='transit-stops'?{stops:[]}:{}};window.RegionPack={};window.SharedMapStore={};window.fetch=()=>{throw Error('Unexpected network request')};window.OfflineMainMap={library:()=>({list:async()=>[{pack:{name:'Seputeh'},chunks:[{id:'1',center:[101.7,3.1]}],read:async()=>({features:[{kind:'road',label:'Jalan Test',points:[[101.7,3.1]]}]})}]})};</script>''')
 for f in ['smart-tools.js','explore-batch.js','downloaded-search.js']:p.add_script_tag(path=str(root/'assets'/f))
 p.add_script_tag(content=block);r=p.evaluate("searchPlaces('Jalan Test')");assert len(r)==1 and r[0]['properties']['name']=='Jalan Test';assert 'Seputeh' in r[0]['properties']['street'];b.close()
print('RC107 offline autocomplete integration: downloaded street found with network disabled (controlled saved-section reader)')
