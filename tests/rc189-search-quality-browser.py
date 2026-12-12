"""Real web and Android-staged search pipeline with deterministic provider responses."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox'])
 for path in [root/'index.html',root/'android/app/build/generated/offlineAssets/workspace/home/index.html']:
  html=path.read_text();block=html[html.index('const selectedPlaces='):html.index('const autocompleteStates=')]
  p=b.new_page();p.set_content('<html></html>');p.add_script_tag(path=str(root/'assets/explore-batch.js'))
  p.add_script_tag(content='''(()=>{const location={protocol:'https:',hostname:'map.example.test'},navigator={onLine:true},map={getCenter:()=>({lng:101.7,lat:3.1})};let activeMode='explore';window.AMapHostedSearchEnabled=true;window.calls=[];window.scenario='rail';window.Nawira={load:async n=>n==='places'?{}:{stops:[]}};window.SmartTools={coordinates:()=>null,search:()=>[]};window.RailBackup={stops:[],lines:[]};const f=(name,xy,props={})=>({geometry:{coordinates:xy},properties:{name,country:'Malaysia',...props}});const station=f('KLCC',[101.711,3.15],{type:'Transportation Service;Subway Station',provider:'AMap'});const mall=f('Suria KLCC',[101.712,3.15],{osm_key:'shop'});const wrong=f('Jalan Kuching Serian 2',[110.5,1.2]);const street=f('Jalan Kuching',[101.68,3.16],{countrycode:'MY',country:''});const fetch=async(u,o)=>{const primary=u.startsWith('/');calls.push(primary?'AMap':'Photon');if(scenario==='cancel'&&!primary)await new Promise((resolve,reject)=>{o.signal.addEventListener('abort',()=>reject(new DOMException('Aborted','AbortError')),{once:true})});if(!primary&&scenario==='failure')throw Error('Unavailable');let features=primary?(scenario==='street'?[wrong]:scenario==='good'?[mall]:scenario==='empty'?[]:scenario==='unclassified'?[f('KLCC',[101.711,3.15],{provider:'AMap'})]:[station]):scenario==='street'?[street]:scenario==='foreign'?[f('KLCC',[103.8,1.3],{country:'Singapore',countrycode:'SG'})]:scenario==='empty'?[]:[mall];return {ok:true,status:200,json:async()=>({features})};};'''+block+'''window.run=async(q='KLCC',mode='explore')=>{activeMode=mode;let rows=await searchPlaces(q);return {names:rows.map(f=>f.properties.name),limited:!!rows.limited,localOnly:!!rows.localOnly};};window.offline=()=>{navigator.onLine=false};window.cancel=async()=>{const ctl=new AbortController();let work=searchPlaces('KLCC',{signal:ctl.signal}).catch(e=>e.name);setTimeout(()=>ctl.abort(),40);return work;};})();''')
  assert p.evaluate('run()')=={'names':['Suria KLCC','KLCC'],'limited':False,'localOnly':False};assert p.evaluate('calls')==['AMap','Photon']
  p.evaluate("scenario='unclassified';calls=[]");assert p.evaluate('run()')['names']==['Suria KLCC','KLCC'];assert p.evaluate('calls')==['AMap','Photon']
  p.evaluate("scenario='street';calls=[]");assert p.evaluate("run('Jalan Kuching')")['names']==['Jalan Kuching','Jalan Kuching Serian 2'];assert p.evaluate('calls')==['AMap','Photon']
  p.evaluate("scenario='good';calls=[]");assert p.evaluate('run()')['names']==['Suria KLCC'];assert p.evaluate('calls')==['AMap']
  p.evaluate("scenario='rail';calls=[]");assert p.evaluate("run('KLCC','rail')")['names']==['KLCC'];assert p.evaluate('calls')==['AMap']
  p.evaluate("scenario='failure';calls=[]");assert p.evaluate('run()')=={'names':['KLCC'],'limited':True,'localOnly':False}
  p.evaluate("scenario='foreign';calls=[]");assert p.evaluate('run()')=={'names':['KLCC'],'limited':True,'localOnly':False}
  p.evaluate("scenario='empty';calls=[]");assert p.evaluate('run()')=={'names':[],'limited':False,'localOnly':False}
  p.evaluate("scenario='cancel';calls=[]");assert p.evaluate('cancel()')=='AbortError';assert p.evaluate('calls')==['AMap','Photon']
  p.evaluate('calls=[];offline()');assert p.evaluate('run()')['names']==[];assert p.evaluate('calls')==[]
  print('PASS:',path,'station-only and incorrect street fallback, strong match economy, rail intent, partial failures, foreign filtering, cancellation and offline isolation');p.close()
 b.close()
