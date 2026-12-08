from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1];source=(root/'index.html').read_text()
start=source.index("out.innerHTML='<div class=\"hint\">'+result.options.length")
end=source.index('if(result.meta)',start)
block=source[start:end]
html='''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><div id="results"></div><script>
const journeyName={rail:'Train + walk',bus:'Bus + walk',mixed:'Train + bus + walk'};let avoidedServices=[],refCalls=0;
const RailBackup={alternatives(){refCalls++;return []}};const TransitGuideCore={journeyRisk(){return {state:'planned'}}};const escapeHtml=x=>x;const durationLabel=x=>x+' min';const fmtTime=x=>'08:00';
const mk=(a,b,c,mins)=>({option:'rail',minutes:mins,walkingDistance:.3,boardings:2,depart:0,arrive:3600,legs:[{kind:'rail',route:a,from:'Origin',to:b,color:'#f59e0b'},{kind:'rail',route:c,from:b,to:'Destination',color:'#d71920'}]});
const result={options:[mk('Ampang Test','Interchange A','Kelana Test',32),mk('Kajang Test','Interchange B','Kelana Test',36)],alternativeSearch:{limited:true}};const o={coord:[101,3]},d={coord:[101.12,3]},out=document.getElementById('results');
</script>'''
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844});errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html)
 p.add_script_tag(content='function renderTransit(result,o,d,out,selected=0){'+block+'};renderTransit(result,o,d,out);')
 assert p.locator('.transit-choice').count()==2
 assert 'Change at Interchange A' in p.locator('.transit-choice').nth(0).inner_text()
 assert 'Change at Interchange B' in p.locator('.transit-choice').nth(1).inner_text()
 assert p.locator('.transit-choice').nth(0).get_attribute('aria-pressed')=='true'
 p.locator('.transit-choice').nth(1).click();assert p.locator('.transit-choice').nth(1).get_attribute('aria-pressed')=='true'
 assert 'Additional route search reached its limit' in p.locator('#results').inner_text()
 p.evaluate("avoidedServices=['Excluded line'];refCalls=0;renderTransit(result,o,d,out)");assert p.evaluate('refCalls')==0
 p.get_by_role('button',name='Fastest',exact=True).click();assert p.locator('.transit-choice').nth(0).get_attribute('aria-pressed')=='true'
 assert not errors,errors;b.close()
print('RC100 browser simulation: numbered choices, transfer labels, selection, ranking and exclusion guard passed')
