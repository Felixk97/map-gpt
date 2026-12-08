/* Native AMap Explore and route-preview surface. MapLibre remains authoritative. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.AMapExplore=api;})(typeof window==='undefined'?globalThis:window,function(){
'use strict';
const point=p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite)&&Math.abs(p[0])<=180&&Math.abs(p[1])<=90;
const coords=p=>[Number(p?.getLng?.()??p?.lng),Number(p?.getLat?.()??p?.lat)];
const zoom=z=>Math.max(3,Math.min(18,z));
const same=(a,b)=>point(a)&&point(b)&&Math.abs(a[0]-b[0])<0.00001&&Math.abs(a[1]-b[1])<0.00001;
// Copy only the line types actually drawn by the standard renderer; never join gaps.
function previewLines(collection,mode){
 if(!['drive','rail'].includes(mode)||collection?.type!=='FeatureCollection'||!Array.isArray(collection.features)||collection.features.length>300)return null;
 let count=0;const lines=[];
 for(const f of collection.features){const p=f?.properties||{},kind=p.kind;
  if(mode==='rail'&&!['rail','bus','schematic','walk-routed'].includes(kind))continue;
  const path=f?.geometry?.coordinates;
  if(f?.geometry?.type!=='LineString'||!Array.isArray(path)||path.length<2||(count+=path.length)>100000||!path.every(point))return null;
  if(mode==='drive'&&(!Number.isInteger(p.idx)||p.idx<0||p.idx>20||typeof p.selected!=='boolean'))return null;
  const selected=mode==='drive'&&p.selected, dashed=kind==='schematic'||kind==='walk-routed';
  lines.push({path:path.map(p=>p.slice()),color:kind==='walk-routed'?'#64748b':/^#[0-9a-f]{6}$/i.test(p.color||'')?p.color:'#64748b',width:mode==='drive'?(selected?8:5):kind==='walk-routed'?3:kind==='bus'?5:7,selected:!!selected,dashed,idx:mode==='drive'?p.idx:null});
 }
 if(mode==='drive'&&lines.filter(l=>l.selected).length!==1)return null;
 return lines.length?lines.sort((a,b)=>Number(a.selected)-Number(b.selected)):null;
}
// Published passenger shapes only. Never manufacture tracks from station sequences.
function passengerNetwork(features,focus=false){
 if(!Array.isArray(features)||features.length>1800)return null;
 const lines=[],stations=[],seen=new Set();let points=0;
 for(const f of features){const p=f?.properties||{},g=f?.geometry,color=/^#[0-9a-f]{6}$/i.test(p.color||'')?p.color:'#64748b';
  if(p.geometry==='schematic')continue;
  if(p.geometry==='shape'){
   if(g?.type!=='LineString'||!Array.isArray(g.coordinates)||g.coordinates.length<2||(points+=g.coordinates.length)>180000||!g.coordinates.every(point))return null;
   lines.push({path:g.coordinates.map(c=>c.slice()),color,width:3,opacity:focus?.24:.88,network:true,selected:false,dashed:false,idx:null});
  }else if(p.geometry==='station'){
   if(g?.type!=='Point'||!point(g.coordinates)||typeof p.name!=='string'||!p.name.trim())return null;
   const name=p.name.slice(0,180),key=name+'|'+g.coordinates.join(',');if(seen.has(key))continue;seen.add(key);
   stations.push({coord:g.coordinates.slice(),color,popupText:name,station:true,networkStation:true});
  }
 }
 return lines.length&&stations.length?{lines,stations}:null;
}
function create({load,makeMap,readCamera,writeCamera,show,report,eligible,makeMarker,makeLine,selectRoute,timers={set:setTimeout,clear:clearTimeout}}){
 let approved=false,preferred=true,failed=false,graphicsFailed=false,epoch=0,instance=null,sdk=null,ready=false,loading=false,timer=null,syncing=false,disposed=false,buildings=false;
 const records=new Map(),native=new Map();let routeLines=[],preview=[],network=null,networkItems=[];
 function close(){++epoch;if(timer!==null)timers.clear(timer);timer=null;ready=false;loading=false;show(false);native.clear();routeLines=[];networkItems=[];try{instance?.destroy()}catch{}instance=null;sdk=null;}
 function fail(){failed=true;close();report('AMap unavailable · standard map retained');}
 function allowed(){return approved&&preferred&&!failed&&!disposed&&eligible();}
 function camera(){const c=readCamera();return point(c?.center)&&Number.isFinite(c.zoom)?{center:c.center,zoom:zoom(c.zoom)}:null;}
 function fromStandard(){if(!ready||syncing)return;if(!allowed()){refresh();return;}const c=camera();if(!c)return;try{syncing=true;if(!same(coords(instance.getCenter()),c.center)||Math.abs(instance.getZoom()-c.zoom)>.02)instance.setZoomAndCenter(c.zoom,c.center,true);}catch{fail();}finally{syncing=false;}}
 function fromNative(){if(!ready||syncing||!allowed())return;try{const center=coords(instance.getCenter()),z=instance.getZoom(),c=camera();if(!point(center)||!Number.isFinite(z)||!c)return;if(!same(center,c.center)||Math.abs(z-c.zoom)>.02){syncing=true;writeCamera({center,zoom:zoom(z)});}}catch{fail();}finally{syncing=false;}}
 function redraw(){if(!ready)return;try{if(routeLines.length)instance.remove(routeLines);routeLines=[];for(const l of preview){if(!makeLine)throw Error('Route overlay unavailable');const line=makeLine(sdk,l);if(l.idx!==null&&selectRoute)line.on('click',()=>{if(ready&&allowed()&&routeLines.includes(line))selectRoute(l.idx);});routeLines.push(line);}if(routeLines.length)instance.add(routeLines);}catch{fail();}}
 function redrawNetwork(){if(!ready)return;try{if(networkItems.length)instance.remove(networkItems);networkItems=[];if(network){for(const l of network.lines)networkItems.push(makeLine(sdk,l));for(const r of network.stations)networkItems.push(makeMarker(sdk,r));if(networkItems.length)instance.add(networkItems);}}catch{fail();}}
 function setNetwork(value){if(network===value)return;network=value;if(!allowed()){refresh();return;}redrawNetwork();refresh();}
 function setPreview(lines){preview=Array.isArray(lines)?lines:[];if(!allowed()){refresh();return;}redraw();refresh();}
 function setBuildings(on,focus=true){buildings=!!on;if(!ready)return;try{instance.setFeatures(['bg','road','point',...(buildings?['building']:[])]);instance.setPitch(buildings?50:0,true);if(buildings&&focus){const c=camera();if(c&&c.zoom<17){writeCamera({center:c.center,zoom:17});fromStandard();}}report(buildings?'AMap 3D perspective · building coverage varies':'AMap online map');}catch{fail();}}
 function insert(id,record){if(!ready)return;try{const m=makeMarker(sdk,record);instance.add(m);native.set(id,m);}catch{fail();}}
 function add(id,record){if(!point(record?.coord))return;remove(id);records.set(id,{...record,coord:record.coord.slice()});insert(id,records.get(id));}
 function remove(id){records.delete(id);const m=native.get(id);native.delete(id);if(m&&instance)try{instance.remove(m);}catch{fail();}}
 function refresh(){if(!allowed()){if(instance||loading)close();return;}if(instance||loading)return;const c=camera();if(!c)return;const token=++epoch;loading=true;report('Loading AMap · standard map remains available');timer=timers.set(()=>{if(token===epoch)fail();},20000);
  Promise.resolve().then(()=>token===epoch&&allowed()?load():null).then(api=>{if(token!==epoch)return;if(!allowed()){close();return;}sdk=api;instance=makeMap(api,c,buildings);instance.on('error',()=>{if(token===epoch)fail();});instance.on('complete',()=>{if(token!==epoch||ready)return;if(!allowed()){close();return;}timers.clear(timer);timer=null;loading=false;ready=true;for(const [id,r] of records){insert(id,r);if(!ready)return;}const nativeCamera=()=>{if(token===epoch)fromNative();};instance.on('moveend',nativeCamera);instance.on('zoomend',nativeCamera);redrawNetwork();if(!ready)return;redraw();if(!ready)return;fromStandard();if(!ready)return;setBuildings(buildings,false);if(!ready)return;show(true);});}).catch(()=>{if(token===epoch)fail();});}
 return {approve(){approved=true;refresh();},disable(){approved=false;close();report('Standard online map');},choose(on){preferred=!!on;if(on){failed=false;graphicsFailed=false;}refresh();if(!on)report('Standard online map');},reconnect(){if(!graphicsFailed&&failed&&approved&&preferred&&!disposed){failed=false;}refresh();},refresh,add,remove,setPreview,setNetwork,fromStandard,fromNative,setBuildings,resize(){if(ready)try{instance.resize?.();}catch{fail();}},interrupt(){if(instance||loading){graphicsFailed=true;fail();}},dispose(){disposed=true;close();records.clear();},get visible(){return ready;},get loading(){return loading;},get preferred(){return preferred;}};
}
return {create,point,coords,previewLines,passengerNetwork};});
