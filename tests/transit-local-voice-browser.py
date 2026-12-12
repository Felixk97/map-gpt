"""Actual transit helper controls; synthetic device speech, GPS and elapsed time."""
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
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.route('**/*',lambda route:route.abort())
    panel=page.evaluate("html=>new DOMParser().parseFromString(html,'text/html').getElementById('transitGuide').outerHTML",(root/'index.html').read_text())
    page.set_content('<meta name="viewport" content="width=device-width, initial-scale=1">'+panel+'<div id="results"></div>')
    page.evaluate("""()=>{
      window.promptCalls=[];window.voiceList=[{name:'Remote Female',lang:'en-GB',localService:false},{name:'Unspecified',lang:'en-GB'}];
      class Utterance{constructor(text){this.text=text;}}
      Object.defineProperty(window,'SpeechSynthesisUtterance',{value:Utterance});
      Object.defineProperty(window,'speechSynthesis',{value:{speaking:false,pending:false,getVoices:()=>voiceList,speak:u=>promptCalls.push({text:u.text,voice:u.voice?.name??null,lang:u.lang,volume:u.volume}),cancel(){}}});
      Object.defineProperty(navigator,'geolocation',{value:{watchPosition(){return 5},clearWatch(){}}});
      window.syntheticTime=Date.now();Date.now=()=>syntheticTime;
      window.setInterval=fn=>{window.transitTick=fn;return 1;};window.clearInterval=()=>{};
    }""")
    for name in ('lanes','transit-guide','transit-guide-ui'):
        page.add_script_tag(path=str(root/'assets'/f'{name}.js'))
    page.evaluate("""()=>{
      const leg={kind:'walk',from:'Fixture Start',to:'Fixture Station',coords:[[101.7,3.1],[101.702,3.1]],minutes:10};
      TransitGuide.attach({walkingOnly:true,legs:[leg]},document.getElementById('results'),()=>{});
    }""")
    page.get_by_role('button',name='Start journey & GPS reminders').click()
    repeat=page.locator('#tgRepeat')
    repeat.evaluate("e=>e.closest('details').open=true")
    repeat.click()
    assert page.evaluate('promptCalls.length')==0, 'transit selected a remote or unspecified voice'
    assert 'on-device voice' in page.locator('#tgAccessStatus').text_content()
    assert 'Fixture' in page.locator('#tgTitle').text_content() or page.locator('#tgTitle').is_visible()
    page.evaluate("""()=>{voiceList.push({name:'Local default',lang:'en-US',localService:true},{name:'Samantha',lang:'en-GB',localService:true},{name:'Remote Malay',lang:'ms-MY',localService:false},{name:'Local Malay',lang:'ms-MY',localService:true});transitTick();}""")
    repeat.click()
    assert page.evaluate("promptCalls.length>=2&&promptCalls.every(p=>p.voice==='Samantha'&&p.volume===.8&&p.lang==='en-GB')")
    assert 'repeated' in page.locator('#tgAccessStatus').text_content()
    page.locator('#tgAssistLanguage').select_option('ms')
    page.locator('#tgRestInterval').select_option('5')
    page.evaluate("()=>{for(let i=0;i<151;i++){syntheticTime+=2000;transitTick();}}")
    rest=page.evaluate('promptCalls.at(-1)')
    assert rest['voice']=='Local Malay' and rest['volume']==.8 and rest['lang']=='ms-MY'
    assert 'berehat' in rest['text']
    page.evaluate("()=>{voiceList.push({name:'Remote Chinese',lang:'zh-CN',localService:false},{name:'Local Traditional Chinese',lang:'zh-TW',localService:true});}")
    page.locator('#tgAssistLanguage').select_option('zh')
    page.locator('#tgRestReset').click()
    page.evaluate("()=>{for(let i=0;i<151;i++){syntheticTime+=2000;transitTick();}}")
    rest=page.evaluate('promptCalls.at(-1)')
    assert rest['voice']=='Local Traditional Chinese' and rest['lang']=='zh-TW' and rest['volume']==.8 and '休息' in rest['text']
    assert not errors,errors
    browser.close()
print('PASS: transit prompts, repeats and translated rest reminders use matching installed voices only.')
