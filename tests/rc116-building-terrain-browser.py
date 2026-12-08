from pathlib import Path
from io import BytesIO
import base64
from PIL import Image
from playwright.sync_api import sync_playwright, expect
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
# A synthetic 256x256 Terrarium PNG with a real elevation gradient; no live provider is contacted.
im=Image.new('RGB',(256,256));im.putdata([(128+(x+y)//256,(x+y)%256,0) for y in range(256) for x in range(256)])
buf=BytesIO();im.save(buf,format='PNG');png=buf.getvalue()
with sync_playwright() as pw:
    b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);ctx=b.new_context();p=ctx.new_page();errors=[];calls=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.set_content('<div id="controls"></div>');p.add_script_tag(path=str(root/'assets/offline-vector.js'))
    p.evaluate("""encoded=>{const raw=Uint8Array.from(atob(encoded),c=>c.charCodeAt(0));const stores=new Map();window.requests=0;window.online=true;window.fakeStorage={keys:async()=>Array.from(stores.keys()),open:async n=>{if(!stores.has(n))stores.set(n,new Map());const s=stores.get(n);return {match:async k=>s.get(k)?.clone(),put:async(k,v)=>s.set(k,v.clone())}},delete:async n=>stores.delete(n)};window.fetch=async()=>{if(!online)throw Error('Network disabled');requests++;return new Response(raw,{headers:{'Content-Type':'image/png'}})}}""",base64.b64encode(png).decode())
    p.evaluate('''()=>{window.sources={};window.terrain=null;window.handlers={};window.center={lng:101.7,lat:3.11};window.zoom=14;window.pitch=0;window.buildingPitch=60;window.protocol=null;window.fakeMap={addSource:(id,s)=>sources[id]=s,getSource:id=>sources[id],removeSource:id=>delete sources[id],getTerrain:()=>terrain,setTerrain:t=>terrain=t,getCenter:()=>center,getZoom:()=>zoom,easeTo:o=>{if(o.zoom)zoom=o.zoom;if(o.pitch!==undefined)pitch=o.pitch},isSourceLoaded:()=>true,queryTerrainElevation:()=>123,on:(n,f)=>handlers[n]=f,off:(n,f)=>delete handlers[n]};window.engine={addProtocol:(n,f)=>window.protocol=f};window.area=[101.69,3.1,101.71,3.12];window.ctrl=OfflineVector.DEM.attach({map:fakeMap,engine,host:document.querySelector('#controls'),storage:fakeStorage,online:()=>online,basePitch:()=>buildingPitch,confirmDelete:()=>true});ctrl.select(area);}''')
    show=p.get_by_role('button',name='3D terrain',exact=True);download=p.get_by_role('button',name='Download elevation',exact=True);note=p.locator('.rc115-dem-note')
    expect(download).to_be_enabled();expect(show).to_be_disabled();download.click();expect(note).to_contain_text('ready for offline 3D',timeout=30000);expect(show).to_be_enabled();n=p.evaluate('requests');assert n==p.evaluate('OfflineVector.DEM.plan(area).tiles.length')
    p.evaluate("window.online=false;window.dispatchEvent(new Event('offline'))");show.click();expect(note).to_contain_text('Loading saved elevation');assert p.evaluate('terrain.source')=='rc115-saved-dem';assert p.evaluate('pitch')==60
    assert p.evaluate('''async()=>{const plan=OfflineVector.DEM.plan(area),t=plan.tiles[0],data=await protocol({url:`marauderdem://${plan.key}/${t.z}/${t.x}/${t.y}`},new AbortController());return data.data.byteLength>0}''');p.evaluate('handlers.idle()');expect(note).to_contain_text('Offline 3D elevation loaded');assert p.evaluate('requests')==n
    p.evaluate('center={lng:102,lat:3.11};handlers.moveend()');expect(note).to_contain_text('Outside saved terrain');assert p.evaluate('terrain') is None;assert p.evaluate('pitch')==60
    p.evaluate('center={lng:101.7,lat:3.11}');show.click();p.evaluate("handlers.error({sourceId:'rc115-saved-dem'})");expect(note).to_contain_text('Saved elevation unavailable');assert p.evaluate('terrain') is None
    expect(p.get_by_role('button',name='Delete elevation')).to_be_enabled();p.get_by_role('button',name='Delete elevation').click();expect(note).to_contain_text('0/');expect(show).to_be_disabled();assert p.evaluate('requests')==n;assert not errors,errors
    p.evaluate('ctrl.close()');assert p.locator('.rc115-dem-controls').count()==0;b.close()
print('RC116 combined building pitch and terrain browser: simulated CacheStorage, browser PNG decode, explicit download, offline-only tile read, 3D source lifecycle, coverage fallback and deletion passed (mock MapLibre and provider).')
