"""Browser simulation of real search functions, with injected local origin and mocked network."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1];s=(root/'index.html').read_text();block=s[s.index('const selectedPlaces='):s.index('const autocompleteStates=')]
with sync_playwright() as pw:
    b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page();p.set_content('<html></html>');p.add_script_tag(path=str(root/'assets/explore-batch.js'))
    p.add_script_tag(content='''(()=>{const location={protocol:'https:',hostname:'map.example.test'},navigator={onLine:true},map={getCenter:()=>({lng:101.7,lat:3.1})};let activeMode='explore';window.AMapHostedSearchEnabled=true;window.calls=[];window.behaviour='ok';window.Nawira={load:async n=>n==='places'?{parking:[{name:'Local KLCC',coord:[101.71,3.15]}]}:{stops:[]}};window.SmartTools={coordinates:()=>null,search:items=>items};const feature=name=>({geometry:{coordinates:[101.72,3.16]},properties:{name,country:'Malaysia',provider:'AMap'}});const fetch=async(u,o)=>{const local=u.startsWith('/');calls.push({local,kind:local?JSON.parse(o.body).kind:null});if(local){if(u!=='/.netlify/functions/amap-search'||o.headers['X-Marauder-Hosted']!=='amap')throw Error('Incorrect hosted search endpoint');if(behaviour==='slow')await new Promise(r=>setTimeout(r,200));return {ok:behaviour==='ok'||behaviour==='slow',json:async()=>({features:[feature('AMap KLCC')]})};}return {ok:true,json:async()=>({features:[feature('Photon KLCC')]})};};'''+block+'''window.runSearch=(kind='tips')=>searchPlaces('KLCC',{kind});window.runGeo=()=>amapSearch('Jalan Ampang','geocode',map.getCenter());window.setOffline=()=>{navigator.onLine=false};window.cancelSearch=async()=>{const c=new AbortController();let work=searchPlaces('KLCC',{signal:c.signal}).catch(e=>e.name);setTimeout(()=>c.abort(),20);return work;};})();''')
    assert p.evaluate("runSearch().then(r=>r.map(f=>f.properties.name))")==['AMap KLCC','Local KLCC']
    assert p.evaluate('calls')==[{'local':True,'kind':'tips'}]
    p.evaluate("calls=[];behaviour='fail'")
    assert p.evaluate("runSearch('place').then(r=>r[0].properties.name)")=='Photon KLCC'
    assert p.evaluate('calls')==[{'local':True,'kind':'place'},{'local':False,'kind':None}]
    p.evaluate("calls=[];behaviour='ok'");assert p.evaluate('runGeo().then(r=>r.length)')==1;assert p.evaluate('calls[0].kind')=='geocode'
    p.evaluate("calls=[];behaviour='slow'");assert p.evaluate('cancelSearch()')=='AbortError';p.wait_for_timeout(250);assert len(p.evaluate('calls'))==1
    p.evaluate('calls=[];AMapHostedSearchEnabled=false;behaviour="ok"');assert p.evaluate("runSearch().then(r=>r[0].properties.name)")=='Photon KLCC';assert p.evaluate('calls')==[{'local':False,'kind':None}]
    p.evaluate('calls=[];setOffline()');assert p.evaluate('runSearch().then(r=>r[0].properties.name)')=='Local KLCC';assert p.evaluate('calls')==[];b.close()
print('PASS: hosted search endpoint, opt-in gating, fallback, cancellation, offline isolation (mock origin/network)')
