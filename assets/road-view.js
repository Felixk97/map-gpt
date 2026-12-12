/* Optional MapLibre perspective road layer. No surveyed lane locations or live traffic claims. */
(()=>{
 const $=id=>document.getElementById(id),G=window.RoadGeometry,empty=()=>G.fc([]);let enabled=false,idx=null,controller=null,serial=0,last=null,lastRibbonPosition=null,savedPitch=0,cache=new Map(),timer=null,desiredPoint=null,detailReady=false,retryDetail=false,routeHistory=null,historyOn=false,signs=[],position=0,providerTraffic=null,providerOn=false;
 const DETAIL_TTL=15*60*1000, RETRY_MS=60*1000;
 let detailAt=null,lastAttempt=null;
 const fresh=(at,now=Date.now())=>Number.isFinite(at)&&now>=at&&now-at<DETAIL_TTL;
 const retryDue=(now=Date.now())=>lastAttempt===null||now<lastAttempt||now-lastAttempt>=RETRY_MS;
 const histId='v23-historical-route';
 const ids=['v22-road-fallback','v22-road-surface','v22-road-markings','v22-road-bridges','v22-road-bridge-marks'];
 const data=(id,v)=>map.getSource(id)?.setData(v);
 function note(t){$('roadViewStatus').textContent=t;}
 function setup(){if(map.getSource(ids[0]))return;let before=map.getLayer('drive-selected-shadow')?'drive-selected-shadow':undefined;for(let id of ids)map.addSource(id,{type:'geojson',data:empty()});const add=(id,type,paint)=>map.addLayer({id,source:id,type,minzoom:15.5,layout:{visibility:'none'},paint},before);add(ids[0],'fill',{'fill-color':'#40566a','fill-opacity':.92,'fill-outline-color':'#e9f1f2'});add(ids[1],'fill',{'fill-color':'#435a70','fill-opacity':.94,'fill-outline-color':'#e4edf1'});add(ids[2],'line',{'line-color':'#dbe4e9','line-width':['interpolate',['linear'],['zoom'],15.5,.5,19,1.5],'line-opacity':.78,'line-dasharray':[2,2]});add(ids[3],'fill-extrusion',{'fill-extrusion-color':'#4b6173','fill-extrusion-height':['get','height'],'fill-extrusion-base':['get','base'],'fill-extrusion-opacity':.96});add(ids[4],'fill-extrusion',{'fill-extrusion-color':'#e2ebef','fill-extrusion-height':['get','height'],'fill-extrusion-base':['get','base'],'fill-extrusion-opacity':.96});}
 function ui(on){$('navRoadView').setAttribute('aria-pressed',String(on));$('navRoadView').textContent=on?'3D roads on':'3D roads';$('roadViewStatus').hidden=!on;}
 function routeStyle(on){let navigating=document.querySelector('.app')?.classList?.contains('nav-active');for(let id of ['drive-alt-line','drive-alt-outline'])if(map.getLayer(id))map.setLayoutProperty(id,'visibility',on||navigating?'none':'visible');if(map.getLayer('drive-selected-line'))map.setPaintProperty('drive-selected-line','line-color',on||navigating?'#3886ff':['get','color']);if(map.getLayer('drive-selected-outline'))map.setPaintProperty('drive-selected-outline','line-color',on?'#154b9c':'#fff');}
 function signPanel(){let el=$('mappedSign');if(!el)return;let item=enabled&&fresh(detailAt)&&signs.find(x=>x.offset>=position-20&&x.offset<=position+800);el.hidden=!item;if(item){$('mappedSignText').textContent=item.text||item.ref;$('mappedSignRef').textContent=item.text?item.ref:'';}}
 function historical(){let button=$('navHistory'),legend=$('historyLegend');if(!button||!legend)return;button.disabled=!enabled;button.setAttribute('aria-pressed',String(historyOn&&enabled));let live=$('navLiveTraffic');if(live){live.disabled=!enabled||!providerTraffic;live.setAttribute('aria-pressed',String(enabled&&providerOn&&!!providerTraffic));}let useProvider=providerOn&&!!providerTraffic;let show=enabled&&(historyOn||useProvider);legend.hidden=!show;let fs=useProvider?providerTraffic:G.trafficFeatures(routeHistory);if(!show){if(map.getLayer(histId)){map.setLayoutProperty(histId,'visibility','none');data(histId,empty())}routeStyle(enabled);return;}if(!map.getSource(histId)){map.addSource(histId,{type:'geojson',data:empty()});map.addLayer({id:histId,source:histId,type:'line',minzoom:15.5,layout:{'line-cap':'butt','line-join':'round'},paint:{'line-color':['get','color'],'line-width':['interpolate',['linear'],['zoom'],15.5,11,18,17,20,21]}},map.getLayer('drive-selected-arrows')?'drive-selected-arrows':undefined);}data(histId,fs);map.setLayoutProperty(histId,'visibility','visible');if(map.getLayer('drive-selected-line'))map.setPaintProperty('drive-selected-line','line-color','#8494a4');legend.textContent=useProvider?'Mapbox traffic at route calculation · green low, amber moderate, red heavy, dark red severe, grey unknown · not continuously refreshed':fs.features.length?`Historical · ${String(routeHistory.when).replace('T',' ')} MYT · ${Math.round(routeHistory.coverage*100)}% matched · green <1.25×, amber <1.75×, red ≥1.75× quiet-road time · grey unknown · not live`:'Historical data unavailable for this route · grey = unknown · not live';}
 /* This is only the grey schematic ribbon; route matching and guidance still run every GPS fix. */
 function local(along){
   if(!Number.isFinite(along)||!Number.isFinite(idx?.total))return;
   const at=Math.max(0,Math.min(idx.total,along));
   if(at===lastRibbonPosition||(lastRibbonPosition!==null&&at!==0&&at!==idx.total&&Math.abs(at-lastRibbonPosition)<15))return;
   const c=G.localRoute(idx,at),g=G.ribbon(c,7.5);
   data(ids[0],G.fc(g?[{type:'Feature',geometry:g,properties:{approximate:true}}]:[]));
   lastRibbonPosition=at;
 }
 function clearContext(){for(let id of ids.slice(1))data(id,empty());}
 const online=()=>window.navigator?.onLine!==false;
 function offlineNote(){note('Offline · route-only 3D approximation until road details are available');}
 async function context(point,force=false){
   if(!enabled||!point)return;
   if(!force&&last&&LaneGuide.meters(last,point)<330&&(fresh(detailAt)||controller||!retryDue()))return;
   last=point.slice();controller?.abort();controller=null;const token=++serial;
   const dlat=.006,dlon=.006/Math.max(.2,Math.cos(point[1]*Math.PI/180)),box=[point[1]-dlat,point[0]-dlon,point[1]+dlat,point[0]+dlon].map(x=>x.toFixed(4)).join(',');
   const key=point.map(x=>Math.round(x*200)/200).join(',');
   const current=()=>token===serial&&enabled;
   clearContext();signs=[];detailAt=null;signPanel();detailReady=false;
   try{
     let entry=cache.get(key);
     if(entry&&!fresh(entry.at)){cache.delete(key);entry=null;}
     let v=entry?.value;
     if(!v){
       if(!online()){retryDetail=true;offlineNote();return;}
       retryDetail=false;lastAttempt=Date.now();
       note('Approximate road view · loading mapped local roads…');
       const q=`[out:json][timeout:12];way[highway~"^(motorway|trunk|primary|secondary|tertiary|unclassified|residential|living_street|service|motorway_link|trunk_link|primary_link|secondary_link|tertiary_link)$"](${box});out geom;`;
       const request=new AbortController();controller=request;const timeout=setTimeout(()=>request.abort(),14000);
       try{
         const response=await fetch('https://overpass-api.de/api/interpreter',{method:'POST',cache:'no-store',body:new URLSearchParams({data:q}),signal:request.signal});
         if(!current())return;
         if(request.signal.aborted)throw Error('Road details request ended');
         if(!response.ok)throw Error('Road data unavailable');
         const j=await response.json();
         if(!current())return;
         if(request.signal.aborted)throw Error('Road details request ended');
         if(j.remark||!Array.isArray(j.elements))throw Error('Incomplete road data');
         v=G.build(j.elements);v.signs=G.signCandidates(j.elements);
         entry={at:Date.now(),value:v};if(cache.size>=12)cache.delete(cache.keys().next().value);cache.set(key,entry);
       }finally{clearTimeout(timeout);if(controller===request)controller=null;}
     }
     if(!current())return;
     detailReady=true;detailAt=entry.at;retryDetail=false;
     signs=G.matchSignCandidates(v.signs,idx,LaneGuide,position);signPanel();
     data(ids[1],v.surfaces);data(ids[2],v.markings);data(ids[3],v.bridges);data(ids[4],v.bridgeMarks);
     const n=v.surfaces.features.length+v.bridges.features.length;
     note(n?`Approximate OSM roads · ${v.lanes} ways with mapped lane count · schematic widths / heights`:'Route-only approximation · no local road details');
   }catch{
     if(!current())return;
     if(!online()){retryDetail=true;offlineNote();}
     else note('Route-only approximation · no detailed road data');
   }
 }
 // Leave the schematic and any already-drawn nearby details alone. Only the missing detail is retried.
 window.addEventListener?.('offline',()=>{
   if(!enabled||online())return;
   clearTimeout(timer);timer=null;
   if(controller){serial++;controller.abort();controller=null;}
   retryDetail=!detailReady||!!(desiredPoint&&last&&LaneGuide.meters(last,desiredPoint)>=330);
   if(!detailReady)offlineNote();
 });
 window.addEventListener?.('online',()=>{
   if(!enabled||!online()||!desiredPoint||controller||(!retryDetail&&fresh(detailAt)))return;
   retryDetail=false;context(desiredPoint,true);
 });
 function update(point,along){if(!enabled||!idx||!point)return;desiredPoint=point.slice();position=along??0;local(position);signPanel();
   if(detailReady&&!fresh(detailAt)){clearContext();signs=[];detailReady=false;detailAt=null;retryDetail=true;note(online()?'Road details expired · refreshing when available':'Offline · road details expired; route-only approximation');}
   if(!online()||controller||timer!==null)return;
   const moved=!last||LaneGuide.meters(last,point)>=330;
   if(moved||(!fresh(detailAt)&&retryDue())){timer=setTimeout(()=>{timer=null;context(desiredPoint);},250);}
 }
 function enable(route,point,along=0,bearing){if(!route?.geometry?.coordinates?.length)return false;try{clearTimeout(timer);timer=null;if(!enabled)savedPitch=map.getPitch();idx=LaneGuide.index(route.geometry.coordinates);lastRibbonPosition=null;setup();enabled=true;position=along;routeHistory=route.historyColours||route.roadHistory;providerTraffic=window.TransitGeometry?.traffic(route)||null;signs=[];ui(true);ids.forEach(id=>map.setLayoutProperty(id,'visibility','visible'));routeStyle(true);historical();local(along);map.easeTo({center:point||idx.coords[0],pitch:60,zoom:Math.max(17.8,map.getZoom()),...(Number.isFinite(bearing)?{bearing}:{}),duration:450,offset:[0,Math.min(95,document.querySelector('.map-wrap').clientHeight*.13)]});desiredPoint=(point||idx.coords[0]).slice();context(desiredPoint,true);return true;}catch(e){console.warn('Road view unavailable',e);disable(false);return false;}}
 function disable(restore=true){if(!enabled){ui(false);if($('navHistory'))$('navHistory').disabled=true;if($('navLiveTraffic'))$('navLiveTraffic').disabled=true;return;}enabled=false;serial++;clearTimeout(timer);timer=null;controller?.abort();controller=null;last=null;detailAt=null;lastAttempt=null;lastRibbonPosition=null;desiredPoint=null;detailReady=false;retryDetail=false;idx=null;signs=[];signPanel();routeHistory=null;providerTraffic=null;ui(false);historical();for(let id of ids)if(map.getLayer(id)){map.setLayoutProperty(id,'visibility','none');data(id,empty())}routeStyle(false);if(restore)map.easeTo({pitch:savedPitch,duration:300});}
 if($('navHistory'))$('navHistory').onclick=()=>{historyOn=!historyOn;providerOn=false;historical();};
 if($('navLiveTraffic'))$('navLiveTraffic').onclick=()=>{providerOn=!providerOn;historyOn=false;historical();};
 document.addEventListener?.('visibilitychange',()=>{if(!document.hidden&&enabled&&desiredPoint)update(desiredPoint,position);});
 window.RoadView={enable,disable,update,hideSign(){if($('mappedSign'))$('mappedSign').hidden=true;},get enabled(){return enabled}};
})();
