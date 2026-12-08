"""Map dock confirmation button: same-frame message contract, one action per state."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844});p.set_default_timeout(5000)
 p.set_content('<base href="https://fixture.invalid/app/"><section id="regionMapView"><button id="open">Rail</button></section>');p.add_style_tag(path=str(root/'assets/regional-shell.css'));p.add_script_tag(path=str(root/'assets/map-route-drawer.js'))
 assert p.evaluate("MapRouteDrawer.open('#rail',document.querySelector('#open'))")
 p.evaluate('''()=>{const f=document.querySelector('iframe');f.removeAttribute('src');f.srcdoc='<p>Rail guide fixture</p>';window.sent=[];window.send=(id,label,summary='Guidance',active=true)=>window.dispatchEvent(new MessageEvent('message',{source:f.contentWindow,origin:location.origin,data:{type:'marauder-rail-guide-status',active,summary,action:{id,label}}}));}''');p.frame_locator('iframe').get_by_text('Rail guide fixture').wait_for();p.evaluate('document.querySelector("iframe").contentWindow.postMessage=(m,o)=>{if(m?.type==="marauder-rail-guide-action")sent.push({m,o})}')
 p.evaluate("send('guide:1','I have boarded')");p.get_by_role('button',name='Minimize').click();button=p.get_by_role('button',name='I have boarded');assert button.is_visible();button.click();assert button.is_disabled();assert p.evaluate('sent.length')==1;assert p.evaluate('sent[0].m.id')=='guide:1'
 p.evaluate("send('guide:1','I have boarded','GPS available')");assert button.is_disabled();p.evaluate("send('guide:2','I have arrived')");button=p.get_by_role('button',name='I have arrived');assert button.is_enabled();button.click();assert p.evaluate('sent.length')==2
 p.evaluate("send('guide:3','Not a valid action')");assert not p.locator('.rail-dock-action').is_visible();p.evaluate("send('guide:4','Finish')");assert p.get_by_role('button',name='Finish').is_enabled();p.evaluate("send('guide:4','Finish','Done',false)");assert not p.locator('.rail-dock-action').is_visible();assert p.evaluate('MapRouteDrawer.close()')
 b.close();print('PASS: compact action, duplicate click guard, status refresh, validated label and cleanup')
