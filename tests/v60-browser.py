from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
p=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':360,'height':640});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content('<div id="comfort"></div>')
 page.evaluate('''()=>{window.fetch=async(url,opts)=>({ok:true,json:async()=>String(url).includes('elevation')?{elevation:[10,20,15]}:{elements:String(opts?.body).includes('out+geom')?[{type:'way',id:3,tags:{highway:'footway',covered:'yes'},geometry:[{lon:101,lat:3},{lon:101.002,lat:3}]}]:[{type:'node',id:1,lon:101.001,lat:3,tags:{amenity:'bench',name:'Rest bench'}}]}})}''')
 for f in ['nawira.js','route-places.js','walk-comfort.js','walk-comfort-ui.js']:page.add_script_tag(path=str(p/'assets'/f))
 page.evaluate('''()=>{window.leg={routeGeometry:[[101,3],[101.002,3]],routedDistance:.22,routedMinutes:5,walkSteps:[{instruction:'Cross street'}]};window.ui=WalkComfortUI.render(document.getElementById('comfort'),leg,{plan:async p=>({distance:.24,minutes:6,legs:[{routeGeometry:[[101,3],p.coord]},{routeGeometry:[p.coord,[101.002,3]]}]}),use:a=>window.chosen=a});}''')
 page.get_by_role('button',name='Find a rest stop to include').click();page.get_by_role('button',name='Compare route via this stop').click();page.get_by_text('Via Rest bench: 0.24 km',exact=False).wait_for();page.get_by_role('button',name='Use two-leg walking plan').click();assert page.evaluate('chosen.legs.length')==2
 page.get_by_role('button',name='Compare mapped shelter coverage').click();page.get_by_text('Direct walk: ~',exact=False).wait_for();assert 'Via Rest bench' in page.locator('#comfort').inner_text();assert 'near mapped sheltered' in page.locator('#comfort').inner_text()
 page.get_by_role('button',name='Preview coarse terrain elevation').click();page.get_by_text('Approximate terrain rise 10 m',exact=False).wait_for();assert '90 m Copernicus' in page.locator('#comfort').inner_text();page.evaluate('ui.invalidate()');assert 'route changed' in page.locator('#comfort').inner_text();assert not errors,errors;b.close()
print('V60 simulated phone: rest-stop comparison, two-leg selection, shelter checks, terrain preview, invalidation passed')
