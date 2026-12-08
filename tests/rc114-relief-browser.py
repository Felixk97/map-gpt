from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
soup=BeautifulSoup((root/'index.html').read_text(),'html.parser')
code=next(x.string for x in soup.find_all('script') if x.string and 'window.OnlineRelief=' in x.string)
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content(str(soup.find(id='onlineTerrain'))+str(soup.find(id='onlineReliefStatus')))
 p.add_script_tag(content=code)
 p.evaluate('''()=>{window.events={};window.source={};window.terrain=null;window.busy=false;window.fakeMap={getSource:id=>source[id],addSource:(id,s)=>source[id]=s,removeSource:id=>delete source[id],getTerrain:()=>terrain,setTerrain:t=>terrain=t,getCenter:()=>({lng:101.7,lat:3.1}),getPitch:()=>0,easeTo:()=>{},queryTerrainElevation:()=>window.height??null,isSourceLoaded:()=>window.height!=null,on:(n,f)=>events[n]=f};window.relief=OnlineRelief.attach(fakeMap,document.querySelector('#onlineTerrain'),document.querySelector('#onlineReliefStatus'),{busy:()=>busy,online:()=>true});}''')
 p.locator('#onlineTerrain').click();assert p.locator('#onlineTerrain').get_attribute('aria-pressed')=='true',p.locator('#onlineReliefStatus').inner_text();assert p.evaluate('terrain.source')=='rc114-online-dem'
 p.evaluate('window.height=45;events.idle()');assert 'DEM elevation available' in p.locator('#onlineReliefStatus').inner_text()
 p.evaluate('busy=true');p.locator('#onlineTerrain').click();assert p.evaluate('relief.enabled');p.evaluate('busy=false');p.locator('#onlineTerrain').click();assert p.evaluate('terrain') is None
 p.locator('#onlineTerrain').click();p.evaluate("events.error({sourceId:'rc114-online-dem'})");assert p.locator('#onlineTerrain').get_attribute('aria-pressed')=='false';assert 'failed' in p.locator('#onlineReliefStatus').inner_text();assert not errors,errors
 # Independent AMap preview, simulate network failure without submitting real credentials or contacting AMap.
 a=BeautifulSoup((root/'amap-preview.html').read_text(),'html.parser');p.set_content(str(a.find('form'))+str(a.find(id='status'))+str(a.find(id='retry'))+str(a.find(id='controls'))+str(a.find(id='map')))
 p.evaluate('''()=>{const original=document.head.append.bind(document.head);document.head.append=(node)=>{if(node.tagName==='SCRIPT'&&node.src.includes('sg-webapi')){queueMicrotask(()=>node.onerror());return;}return original(node)}}''')
 p.add_script_tag(path=str(root/'assets/amap-preview.js'));p.fill('#key','a'*32);p.fill('#code','fictional');p.check('#approved');p.locator('button[type=submit]').click();assert p.locator('#retry').is_visible();assert 'could not initialize' in p.locator('#status').inner_text();assert p.input_value('#key')=='';assert not errors,errors;b.close()
print('RC114 browser: online terrain controls, active guidance guard, fallback and AMap preview failure/retry UI passed (mock renderer and network).')
