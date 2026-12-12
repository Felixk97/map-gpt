"""Exercise actual boarding/arrival labels with fictional services and stops."""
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
    page.evaluate("""()=>{Object.defineProperty(navigator,'geolocation',{value:{watchPosition(){return 1;},clearWatch(){}}});
    Object.defineProperty(window,'speechSynthesis',{value:{getVoices:()=>[],cancel(){}}});}""")
    for name in ('lanes','transit-guide','transit-guide-ui'):
        page.add_script_tag(path=str(root/'assets'/f'{name}.js'))
    for kind,board,arrival,value,next_value in [
        ('rail','Platform #2','Platform:3','2','3'),
        ('bus','Bay-2A','Bay:4B','2A','4B'),
        ('rail','Platform kereta api 2B','Landasan：4','2B','4'),
        ('rail','Not published','—','',''),
    ]:
        page.evaluate("""([kind,board,arrival])=>{
          const out=document.getElementById('results');out.replaceChildren();
          const leg={kind,route:'Fixture service',direction:'Fixture Direction',from:'Fixture Origin',to:'Fixture Destination',stops:['Fixture Origin','Fixture Destination'],stopCoords:[[101.7,3.1],[101.71,3.1]],boardingPlatform:board,alightingPlatform:arrival};
          TransitGuide.attach({legs:[leg]},out,()=>{});
        }""",[kind,board,arrival])
        page.get_by_role('button',name='Start journey & GPS reminders').click()
        assert page.locator('#tgPlatformValue').text_content()==value,(kind,board,value,page.locator('#tgPlatformValue').text_content())
        if value:
            assert page.locator('#tgPlatformLabel').text_content()==('Published boarding bay: ' if kind=='bus' else 'Published boarding platform: ')
        else:
            assert page.locator('#tgPlatformLabel').text_content()=='Platform not published'
        page.locator('#tgNext').click()
        assert page.locator('#tgPlatformValue').text_content()==next_value,(kind,arrival)
        page.locator('#tgStop').click()
    assert not errors,errors
    browser.close()
print('PASS: boarding and arrival cards show single, accurate platform/bay labels and distinguish unpublished data.')
