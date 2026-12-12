"""Actual transit controls with synthetic notification permission and worker delays."""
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
      window.permissions=[];window.notifications=[];window.lookups=[];window.registered=0;window.holdWorker=false;
      const worker={active:true,showNotification(title,opts){notifications.push([title,opts.body]);return Promise.resolve();}};
      Object.defineProperty(navigator,'geolocation',{value:{watchPosition(){return 1;},clearWatch(){}}});
      Object.defineProperty(window,'speechSynthesis',{value:{getVoices:()=>[],cancel(){}}});
      Object.defineProperty(window,'Notification',{value:class {
        static permission='granted';
        static requestPermission(){return new Promise(resolve=>permissions.push(resolve));}
      }});
      Object.defineProperty(navigator,'serviceWorker',{value:{
        register(){registered++;return Promise.resolve(worker);},
        getRegistration(){return holdWorker?new Promise((resolve,reject)=>lookups.push({ok:()=>resolve(worker),reject})):Promise.resolve(worker);}
      }});
    }""")
    for name in ('lanes','transit-guide','transit-guide-ui'):
        page.add_script_tag(path=str(root/'assets'/f'{name}.js'))
    page.evaluate("""()=>{
      window.journey=(suffix)=>{
        const out=document.getElementById('results');out.replaceChildren();
        const now=TransitGuideCore.nowMYT(Date.now());
        TransitGuide.attach({legs:[{kind:'rail',route:'Fixture',from:'Start '+suffix,to:'Stop '+suffix,
        departure:now,arrival:now+60,stops:['Start '+suffix,'Stop '+suffix],stopCoords:[[101.7,3.1],[101.71,3.1]]}]},out,()=>{});
        out.querySelector('button').click();
      }; journey('Old');
    }""")
    button=page.locator('#tgNotifications')
    status=page.locator('#tgAlertStatus')
    end=page.locator('#tgStop')
    button.click()
    button.click()
    assert page.evaluate('permissions.length')==1, 'repeated clicks opened duplicate permission requests'
    end.click()
    page.evaluate("""async()=>{journey('Replacement');permissions[0]('granted');await Promise.resolve();}""")
    assert button.get_attribute('aria-pressed')=='false' and page.evaluate('registered')==0, 'old permission registered alerts for a different journey'
    button.click()
    page.evaluate("permissions[1]('denied')")
    page.wait_for_function("document.querySelector('#tgAlertStatus').textContent.includes('not granted')")
    button.click()
    page.evaluate("permissions[2]('granted')")
    page.wait_for_function("document.querySelector('#tgNotifications').getAttribute('aria-pressed')==='true'")
    page.evaluate('holdWorker=true')
    page.locator('#tgNext').click()
    page.wait_for_function('lookups.length===1')
    assert page.locator('#tgArrival').is_visible()
    page.locator('#tgPrev').click()
    page.locator('#tgNext').click()
    page.wait_for_function('lookups.length===2')
    page.evaluate("async()=>{lookups[0].ok();await Promise.resolve();}")
    assert page.evaluate('notifications.length')==0, 'old ride reminder survived advancing away and back'
    page.evaluate('lookups[1].ok()')
    page.wait_for_function("notifications.length===1 && notifications[0][1].includes('Stop Replacement')")
    page.locator('#tgPrev').click()
    page.locator('#tgNext').click()
    page.wait_for_function('lookups.length===3')
    button.click()
    page.evaluate("async()=>{lookups[2].ok();await Promise.resolve();}")
    assert page.evaluate('notifications.length')==1, 'delayed reminder survived disabling device alerts'
    assert button.get_attribute('aria-pressed')=='false'
    assert not errors,errors
    browser.close()
print('PASS: device alerts require current journey opt-in and stale reminders are dropped on step change or disable.')
