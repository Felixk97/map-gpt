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
    p.evaluate("""encoded=>{const raw=Uint8Array.from(atob(encoded),c=>c.charCodeAt(0));const stores=new Map();window.stores=stores;window.requests=0;window.online=true;window.fakeStorage={keys:async()=>Array.from(stores.keys()),open:async n=>{if(!stores.has(n))stores.set(n,new Map());const s=stores.get(n);return {match:async k=>s.get(k)?.clone(),put:async(k,v)=>s.set(k,v.clone())}},delete:async n=>stores.delete(n)};window.fetch=async()=>{if(!online)throw Error('Network disabled');requests++;return new Response(raw,{headers:{'Content-Type':'image/png'}})}}""",base64.b64encode(png).decode())
    p.evaluate('''()=>{window.sources={};window.terrain=null;window.handlers={};window.center={lng:101.7,lat:3.11};window.zoom=14;window.pitch=0;window.buildingPitch=60;window.protocol=null;window.fakeMap={addSource:(id,s)=>sources[id]=s,getSource:id=>sources[id],removeSource:id=>delete sources[id],getTerrain:()=>terrain,setTerrain:t=>terrain=t,getCenter:()=>center,getZoom:()=>zoom,easeTo:o=>{if(o.zoom)zoom=o.zoom;if(o.pitch!==undefined)pitch=o.pitch},isSourceLoaded:()=>true,queryTerrainElevation:()=>123,on:(n,f)=>handlers[n]=f,off:(n,f)=>delete handlers[n]};window.engine={addProtocol:(n,f)=>window.protocol=f};window.area=[101.69,3.1,101.71,3.12];window.ctrl=OfflineVector.DEM.attach({map:fakeMap,engine,host:document.querySelector('#controls'),storage:fakeStorage,online:()=>online,basePitch:()=>buildingPitch,confirmDelete:()=>true});ctrl.select(area);}''')
    show=p.get_by_role('button',name='3D terrain',exact=True);download=p.get_by_role('button',name='Download elevation',exact=True);note=p.locator('.rc115-dem-note')
    expect(download).to_be_enabled();expect(show).to_be_disabled();download.click();expect(note).to_contain_text('ready for offline 3D',timeout=30000);expect(show).to_be_enabled();n=p.evaluate('requests');assert n==p.evaluate('OfflineVector.DEM.plan(area).tiles.length')
    # Corrupt a cached tile after a successful download, then verify repair of just that tile.
    p.evaluate('''async()=>{const D=OfflineVector.DEM,plan=D.plan(area),t=plan.tiles[0],cache=stores.get(D.PREFIX+plan.key),u=D.url(t),data=new Uint8Array(await cache.get(u).arrayBuffer());data[50]^=1;cache.set(u,new Response(data));}''')
    p.evaluate("window.online=false;window.dispatchEvent(new Event('offline'))");show.click()
    assert p.evaluate('''async()=>{const D=OfflineVector.DEM,plan=D.plan(area),t=plan.tiles[0];try{await protocol({url:`marauderdem://${plan.key}/${t.z}/${t.x}/${t.y}`},new AbortController());return false}catch(e){return /damaged/.test(e.message)}}''');p.evaluate("handlers.error({sourceId:'rc115-saved-dem'})")
    expect(note).to_contain_text('download while online');expect(show).to_be_disabled();assert p.evaluate('requests')==n;assert p.evaluate('pitch')==60
    resume=p.get_by_role('button',name='Resume elevation');expect(resume).to_be_disabled();p.evaluate("window.online=true;window.dispatchEvent(new Event('online'))");expect(resume).to_be_enabled();resume.click();expect(note).to_contain_text('ready for offline 3D',timeout=30000);assert p.evaluate('requests')==n+1
    p.evaluate("window.online=false;window.dispatchEvent(new Event('offline'))");show.click();p.evaluate('handlers.idle()');expect(note).to_contain_text('Offline 3D elevation loaded');assert p.evaluate('requests')==n+1
    p.evaluate('center={lng:102,lat:3.11};handlers.moveend()');expect(note).to_contain_text('Outside saved terrain');assert p.evaluate('pitch')==60
    assert not errors,errors
    p.evaluate('ctrl.close()');assert p.locator('.rc115-dem-controls').count()==0;b.close()
print('RC117 browser: corrupted elevation detected offline, one-tile repair online, no unexpected network requests and building pitch preserved (mock storage, renderer and provider).')
