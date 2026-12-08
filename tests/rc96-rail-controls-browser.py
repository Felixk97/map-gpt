"""Rail control state and wake lock lifecycle using local browser fixtures (no GPS or remote service)."""
from pathlib import Path
import re
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
html=re.sub(r'<script\b[^>]*>.*?</script>','',(root/'offline-rail.html').read_text(),flags=re.S)
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844});p.set_default_timeout(5000)
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content('<iframe title="Rail fixture"></iframe>')
 p.evaluate('''html=>{window.messages=[];window.postMessage=(message,origin)=>messages.push(message);document.querySelector('iframe').srcdoc=html}''',html)
 f=p.frame_locator('iframe');f.locator('#railFrom').wait_for();frame=p.frames[1]
 frame.evaluate('''()=>{const Native=URLSearchParams;window.URLSearchParams=class extends Native{constructor(s){super(s===location.search?'embedded=1&map=1':s)}};window.releases=0;window.requests=0;window.delayed=false;window.makeLock=()=>{const lock=new EventTarget();lock.released=false;lock.release=async()=>{if(!lock.released){lock.released=true;releases++;lock.dispatchEvent(new Event('release'));}};window.lastLock=lock;return lock};Object.defineProperty(navigator,'wakeLock',{configurable:true,value:{request:()=>{requests++;return delayed?new Promise(r=>window.resolveLock=()=>r(makeLock())):Promise.resolve(makeLock());}}});window.sendAction=(id,origin=location.origin,source=parent)=>window.dispatchEvent(new MessageEvent('message',{source,origin,data:{type:'marauder-rail-guide-action',id}}));}''')
 for name in ['rail-backup.js','ktm-offline.js','transit-guide.js','offline-rail-details.js','offline-rail-ui.js']:frame.add_script_tag(path=str(root/'assets'/name))
 frame.evaluate('''()=>{const line=RailBackup.lines.find(l=>l.id==='KGL');document.getElementById('railFrom').value=line.stops[5].id;document.getElementById('railTo').value=line.stops[7].id;}''')
 f.locator('#railPlan').click();f.get_by_role('button',name='Start guidance').click();id1=p.evaluate('messages.at(-1).action.id');assert p.evaluate('messages.at(-1).action.label')=='I have boarded'
 frame.evaluate('id=>sendAction(id,"https://invalid.example")',id1);assert f.get_by_role('button',name='I have boarded').is_visible()
 frame.evaluate('id=>sendAction(id,location.origin,window)',id1);assert f.get_by_role('button',name='I have boarded').is_visible()
 frame.evaluate('id=>{sendAction(id);sendAction(id)}',id1);assert f.get_by_role('button',name='I have arrived').is_visible();id2=p.evaluate('messages.at(-1).action.id');assert id2!=id1
 f.get_by_role('button',name='Keep screen awake').click();f.get_by_role('button',name='Allow screen sleep').wait_for();assert frame.evaluate('requests')==1
 frame.evaluate('id=>{sendAction(id);sendAction(id)}',id2);assert f.get_by_role('button',name='Finish').is_visible();assert frame.evaluate('releases')==1
 id3=p.evaluate('messages.at(-1).action.id');frame.evaluate('id=>sendAction(id)',id3);assert f.get_by_role('button',name='Start guidance').is_visible()
 f.get_by_role('button',name='Start guidance').click();frame.evaluate('delayed=true');f.get_by_role('button',name='Keep screen awake').click();f.get_by_role('button',name='End guidance').click();frame.evaluate('resolveLock()');p.wait_for_function('document.querySelector("iframe").contentWindow.releases===2');assert f.get_by_role('button',name='Start guidance').is_visible()
 f.get_by_role('button',name='Start guidance').click();frame.evaluate('delayed=false');f.get_by_role('button',name='Keep screen awake').click();f.get_by_role('button',name='Allow screen sleep').wait_for();frame.evaluate('lastLock.release()');f.get_by_role('button',name='Keep screen awake').wait_for();assert frame.evaluate('releases')==3
 assert not errors,errors
 b.close();print('PASS: authenticated dock actions, replay rejection, wake lock release on arrival, late request cleanup, OS release recovery')
