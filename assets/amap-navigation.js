/* Optional AMap navigation display. The existing GPS engine remains authoritative. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.AMapDrivingView=api;})(typeof window==='undefined'?globalThis:window,function(){
'use strict';
const validPoint=p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite)&&Math.abs(p[0])<=180&&Math.abs(p[1])<=90;
const validRoute=r=>r?.provider==='AMap'&&!r.offlinePreview&&Array.isArray(r.geometry?.coordinates)&&r.geometry.coordinates.length>=2&&r.geometry.coordinates.every(validPoint);
const validFrame=f=>validRoute(f?.route)&&validPoint(f.point)&&Number.isFinite(f.bearing)&&Number.isFinite(f.zoom)&&Number.isFinite(f.time);
const colors={'clear':'#24955c','smooth':'#24955c','slow':'#d89216','congested':'#d54143','severely congested':'#942632'};
function create({load,makeMap,show,report,online=()=>true,now=Date.now,timers={set:setTimeout,clear:clearTimeout}}){
 let checkedRoute=null,routeValid=false;let enabled=false,instance=null,loading=false,epoch=0,frame=null,route=null,marker=null,lines=[],timer=null,ready=false,lastUpdate=-Infinity,sdk=null;
 function clearTimer(){if(timer!==null)timers.clear(timer);timer=null;}
 function reset(message,disable=false){++epoch;clearTimer();loading=false;ready=false;show(false);try{instance?.destroy()}catch{}instance=null;route=null;marker=null;lines=[];frame=null;lastUpdate=-Infinity;if(disable)enabled=false;if(message)report(message);}
 function fail(){reset('AMap display unavailable · standard navigation retained. Re-enable only when safely stopped.',true);}
 function update(){if(!ready||!instance||!frame)return;const f=frame;if(!online()||now()-f.time>15000||f.time>now()+2000){reset('AMap view paused · standard navigation retained.');return;}
  try{if(route!==f.route){if(lines.length)instance.remove(lines);lines=[];const path=f.route.geometry.coordinates;lines.push(new sdk.Polyline({path,strokeColor:'#2368ec',strokeWeight:8,strokeOpacity:1,showDir:true,zIndex:20}));
    // Only provider-reported traffic segments. Keep unknown road sections blue.
    for(const seg of (Array.isArray(f.route.amapTraffic)?f.route.amapTraffic:[]).slice(0,500)){if(!Object.hasOwn(colors,seg?.status)||!Array.isArray(seg.coordinates)||seg.coordinates.length<2||!seg.coordinates.every(validPoint))continue;lines.push(new sdk.Polyline({path:seg.coordinates,strokeColor:colors[seg.status],strokeWeight:5,strokeOpacity:1,zIndex:21}));}instance.add(lines);route=f.route;}
   if(!marker){marker=new sdk.Marker({position:f.point,content:'<div class="amap-driving-car" aria-label="Matched GPS position">▲</div>',anchor:'center',zIndex:100});instance.add(marker);}else marker.setPosition(f.point);
   const immediate=!!f.reduceMotion;instance.setZoomAndCenter(Math.max(15,Math.min(18,f.zoom)),f.point,immediate);instance.setRotation((360-((f.bearing%360+360)%360))%360,immediate);lastUpdate=now();show(true);report('AMap 3D · traffic snapshot, where reported');
  }catch{fail();}}
 function start(){const token=++epoch;loading=true;show(false);report('Loading AMap 3D · standard guidance continues');timer=timers.set(()=>{if(token===epoch)fail();},20000);
  Promise.resolve().then(()=>token===epoch&&enabled?load():null).then(api=>{if(token!==epoch||!enabled)return;sdk=api;if(!online()||!frame||now()-frame.time>15000){reset('AMap view paused · awaiting fresh GPS.');return;}instance=makeMap(sdk,frame);instance.on('error',()=>{if(token===epoch)fail();});instance.on('complete',()=>{if(token!==epoch||ready)return;clearTimer();loading=false;ready=true;update();});}).catch(()=>{if(token===epoch)fail();});}
 return {enable(){enabled=true;report('AMap 3D ready for a supported driving route and fresh GPS.');},disable(){reset('Standard navigation display selected.',true);},pause(message='AMap view paused · standard navigation retained.'){if(instance||loading||frame)reset(message);},sync(f){if(!enabled)return;if(f?.route!==checkedRoute){checkedRoute=f?.route;routeValid=validRoute(checkedRoute);}if(!online()||!routeValid||!validPoint(f?.point)||!Number.isFinite(f.bearing)||!Number.isFinite(f.zoom)||!Number.isFinite(f.time)||now()-f.time>15000||f.time>now()+2000){this.pause('AMap view unavailable · standard navigation retained.');return;}frame=f;if(!instance&&!loading)start();else if(ready&&(route!==f.route||now()-lastUpdate>=(f.reduceMotion?2500:700)))update();},get enabled(){return enabled;},get visible(){return ready;}};
}
return {create,validRoute,validFrame};});
