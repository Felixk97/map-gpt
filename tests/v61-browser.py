from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
p=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':360,'height':640});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content('<div id="preview"></div><div id="guide"></div>');page.evaluate('''()=>{const data=new Map();Object.defineProperty(window,'localStorage',{value:{getItem:k=>data.get(k)||null,setItem:(k,v)=>data.set(k,v)}})}''')
 for f in ['nawira.js','walk-comfort.js','walk-safety.js','walk-safety-ui.js']:page.add_script_tag(path=str(p/'assets'/f))
 page.evaluate('''()=>{window.leg={routeGeometry:[[101,3],[101.003,3]]};window.fetch=async()=>({ok:true,json:async()=>({elements:[{geometry:[{lon:101,lat:3},{lon:101.003,lat:3}],tags:{lit:'yes',surface:'paved'}}]})});window.LaneGuide={index:()=>({total:330})};window.TransitGuideCore={walkProgress:()=>({remaining:165,minutes:3})};WalkSafetyUI.guide(document.querySelector('#guide'),leg,{coord:[101.0015,3],accuracy:8,timestamp:Date.now()});}''')
 assert '50% of mapped' in page.locator('#guide').inner_text();page.get_by_role('button',name='Save obstacle at my GPS location').click();assert 'Personal obstacle saved' in page.locator('#guide').inner_text()
 page.evaluate('''()=>{window.ui=WalkSafetyUI.preview(document.querySelector('#preview'),leg,{avoid:async p=>({distance:.5,minutes:8,coordinates:[[101,3],[101.001,3.001],[101.003,3]]}),use:(alt,p)=>window.chosen={alt,p}})}''')
 page.get_by_role('button',name='Check mapped lighting and footpath conditions').click();page.get_by_text('Mapped conditions checked.').wait_for();assert 'near lit paths' in page.locator('#preview').inner_text();assert 'paved' in page.locator('#preview').inner_text()
 page.get_by_role('button',name='Find route avoiding this area').click();page.get_by_role('button',name='Use alternative route').click();assert page.evaluate('chosen.alt.distance')==.5
 page.get_by_role('button',name='Clear report').click();assert 'No saved personal reports' in page.locator('#preview').inner_text();page.evaluate('ui.invalidate()');assert 'route changed' in page.locator('#preview').inner_text();assert not errors,errors;b.close()
print('V61 mocked phone: personal reports, progress, lighting preview and explicit alternative selection passed')
