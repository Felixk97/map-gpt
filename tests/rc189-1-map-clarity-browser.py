"""Map-scaled GPS uncertainty and screen-space route labels, web and APK staging."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox'])
    for path in [root/'index.html',root/'android/app/build/generated/offlineAssets/workspace/home/index.html']:
        html=path.read_text()
        location=html[html.index('window.MapLocationUI='):html.index('function addMarker(')]
        labels=html[html.index('let routeLabelFrame=null'):html.index('function clearRouteLabels()')]
        assert 'attributionControl:{compact:true}' in html
        p=b.new_page(viewport={'width':390,'height':810});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
        p.set_content('''<div id="map" style="position:absolute;left:0;top:0;width:390px;height:500px"><div id="marker"></div><div id="marker2"></div><button id="a" style="position:absolute;left:100px;top:100px;width:85px;height:35px" aria-pressed="false">Route A</button><button id="b" style="position:absolute;left:140px;top:110px;width:85px;height:35px" aria-pressed="true">Route B</button><button id="c" style="position:absolute;left:300px;top:200px;width:85px;height:35px">Route C</button></div>''')
        p.add_script_tag(content=location+labels+'''
        let currentData=null, sources={},layers={},events={};
        const map={getContainer:()=>document.getElementById('map'),getSource:id=>sources[id],addSource(id,v){currentData=v.data;sources[id]={setData(d){currentData=d}}},getLayer:id=>layers[id],addLayer(l){layers[l.id]=l},getStyle:()=>({layers:[]}),on(type,fn){(events[type]??=new Set()).add(fn)},off(type,fn){events[type]?.delete(fn)}};
        const routeLabels=['a','b','c'].map(id=>({getElement:()=>document.getElementById(id)}));
        const marker=id=>({getElement:()=>document.getElementById(id),remove(){document.getElementById(id)?.remove()}});
        const first=marker('marker'),second=marker('marker2'),fix={coord:[101.6869,3.139],accuracy:25,time:Date.now()};
        MapLocationUI.decorate(first,fix,map);
        ''')
        result=p.evaluate('''()=>{const g=currentData.geometry.coordinates[0],r=Math.PI/180;const distance=p=>{const a=(p[1]-fix.coord[1])*r,b=(p[0]-fix.coord[0])*r;return 2*6371008.8*Math.asin(Math.sqrt(Math.sin(a/2)**2+Math.cos(p[1]*r)*Math.cos(fix.coord[1]*r)*Math.sin(b/2)**2))};return [g.length,Math.max(...g.map(p=>Math.abs(distance(p)-25))),JSON.stringify(g[0])===JSON.stringify(g.at(-1)),Object.keys(layers).length]}''')
        assert result[0]==49 and result[1]<.01 and result[2] and result[3]==2,result
        p.evaluate('MapLocationUI.decorate(second,{...fix,accuracy:10},map);first.remove()')
        assert p.evaluate('currentData.properties.accuracy===10')
        p.evaluate("sources={};layers={};for(const f of events['style.load'])f()")
        assert p.evaluate('currentData.properties.accuracy===10&&Object.keys(layers).length===2')
        p.evaluate('MapLocationUI.clear(second)')
        assert p.evaluate('currentData.features.length===0&&events[\'style.load\'].size===0')
        p.evaluate('MapLocationUI.decorate(second,{...fix,time:Date.now()-16000},map)')
        assert p.evaluate('currentData.features.length===0')
        p.evaluate('layoutRouteLabels()')
        assert p.locator('#a').is_hidden() and p.locator('#b').is_visible() and p.locator('#c').is_visible()
        assert p.locator('#a').get_attribute('tabindex')=='-1'
        p.evaluate("document.getElementById('a').style.left='10px';layoutRouteLabels()")
        assert p.locator('#a').is_visible() and p.locator('#a').get_attribute('aria-hidden') is None
        p.evaluate("document.getElementById('c').style.left='365px';layoutRouteLabels()")
        assert p.locator('#c').is_hidden()
        assert not errors,errors
        print('PASS',path,'25 m radius, stale fix and marker cleanup, style recovery, selected route priority and collision recovery')
        p.close()
    b.close()
