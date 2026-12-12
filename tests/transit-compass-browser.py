"""Actual walking controls and synthetic asynchronous permission outcomes."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
from browser_config import browser_options

root=Path(__file__).resolve().parents[1]
if '--android-staged' in sys.argv:
    root=root/'android/app/build/generated/offlineAssets/workspace/home'

with sync_playwright() as pw:
    browser=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844})
    page.set_default_timeout(5000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.route('**/*',lambda route:route.abort())
    panel=page.evaluate("html=>new DOMParser().parseFromString(html,'text/html').getElementById('transitGuide').outerHTML",(root/'index.html').read_text())
    page.set_content('<meta name="viewport" content="width=device-width, initial-scale=1">'+panel+'<div id="results"></div>')
    page.evaluate("""()=>{
      window.askOrientation=[];
      Object.defineProperty(navigator,'geolocation',{value:{watchPosition(){return 5;},clearWatch(){}}});
      Object.defineProperty(window,'speechSynthesis',{value:{getVoices:()=>[],cancel(){}}});
      Object.defineProperty(window,'DeviceOrientationEvent',{value:class {
        static requestPermission(){return new Promise((resolve,reject)=>askOrientation.push({resolve,reject}));}
      }});
    }""")
    for name in ('lanes','transit-guide','passenger-upgrades','transit-guide-ui'):
        page.add_script_tag(path=str(root/'assets'/f'{name}.js'))
    page.evaluate("""()=>{
      window.replaceJourney=(rail=false)=>{
        const out=document.getElementById('results');out.replaceChildren();
        const leg={kind:'walk',from:'Fixture Start',to:'Fixture Station',coords:[[101.7,3.1],[101.702,3.1]],minutes:10};
        const ride={kind:'rail',from:'Fixture Station',to:'Fixture End',route:'Fixture rail',stops:['Fixture Station','Fixture End'],stopCoords:[[101.702,3.1],[101.71,3.1]]};
        TransitGuide.attach({legs:rail?[leg,ride]:[leg],walkingOnly:!rail},out,()=>{});
      };
      replaceJourney();
    }""")
    start=page.get_by_role('button',name='Start journey & GPS reminders')
    compass=page.locator('#tgCompass')
    status=page.locator('#tgCompassStatus')
    start.click()
    compass.click()
    page.locator('#tgStop').click()
    page.evaluate('replaceJourney(true)')
    start.click()
    page.evaluate("askOrientation[0].resolve('granted')")
    assert compass.inner_text()=='Enable phone compass', 'old permission enabled compass in a replacement journey'
    compass.click()
    compass.click()
    assert page.evaluate('askOrientation.length')==2, 'permission started more than once'
    assert compass.get_attribute('aria-busy')=='true'
    page.evaluate("askOrientation[1].resolve('denied')")
    page.wait_for_function("document.getElementById('tgCompassStatus').textContent.includes('denied')")
    page.wait_for_timeout(1150)
    assert 'denied' in status.text_content()
    assert compass.get_attribute('aria-busy')=='false'
    compass.click()
    page.locator('#tgNext').click()
    page.evaluate("askOrientation[2].resolve('granted')")
    page.locator('#tgPrev').click()
    assert compass.inner_text()=='Enable phone compass'
    compass.click()
    page.evaluate("askOrientation[3].resolve('granted')")
    assert compass.inner_text()=='Disable phone compass'
    page.locator('#tgNext').click()
    page.locator('#tgPrev').click()
    assert compass.inner_text()=='Enable phone compass'
    assert not errors,errors
    browser.close()
print('PASS: walking compass permissions are scoped to the requesting step and journey, with denial feedback and safe retry.')
