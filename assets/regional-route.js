(function(root,factory){const node=typeof module==='object'&&module.exports;const api=factory(node?require('./offline-area'):root.OfflineArea,node?require('./smart-tools'):root.SmartTools);if(typeof module==='object'&&module.exports)module.exports=api;else root.RegionalRoute=api})(globalThis,(A,S)=>{'use strict';
const MAX_SECTIONS=64,MAX_ROAD_POINTS=1200000,MAX_RULES=30000;
const compacted=new WeakMap();
function compact(area){if(!A.valid(area)||area.profileVersion!==2)throw Error('Map section lacks compatible routing data. Upgrade this map.');return {...area,features:area.features.filter(f=>f.kind==='road'),turnRules:area.turnRules||[]};}
// The viewer owns immutable verified reads; reuse the compact result only for the same read object.
function compactRead(area){if(compacted.has(area))return compacted.get(area);const result=compact(area);compacted.set(area,result);return result;}
function budget(areas){if(!Array.isArray(areas)||!areas.length||areas.length>MAX_SECTIONS)throw Error('Route preview supports up to 64 saved sections. Choose a smaller downloaded area.');let points=0,rules=0;for(const a of areas){if(!A.valid(a)||a.profileVersion!==2||!Array.isArray(a.turnRules))throw Error('Invalid or outdated map section.');points+=a.features.reduce((n,f)=>n+f.points.length,0);rules+=a.turnRules.length;if(points>MAX_ROAD_POINTS||rules>MAX_RULES)throw Error('Road graph exceeds this device-safe preview limit. Choose a smaller downloaded area.');}return points;}
function policy(value={}){if(!value||typeof value!=='object'||Array.isArray(value)||Object.keys(value).some(k=>!['motorway','allowToll'].includes(k))||Object.values(value).some(v=>typeof v!=='boolean')||value.allowToll===true&&value.motorway!==true)throw Error('Invalid highway/toll preference.');return {motorway:value.motorway===true,allowToll:value.allowToll===true};}
// Segment versus axis-aligned rectangle (slab clipping). The expanded rectangle
// includes every section intersecting the padded straight-line corridor.
function segmentHits(a,b,box){let lo=0,hi=1;for(let k=0;k<2;k++){const d=b[k]-a[k];if(d===0){if(a[k]<box[k]||a[k]>box[k+2])return false;continue;}let x=(box[k]-a[k])/d,y=(box[k+2]-a[k])/d;if(x>y)[x,y]=[y,x];lo=Math.max(lo,x);hi=Math.min(hi,y);if(lo>hi)return false;}return true;}
// Prefer a complete rectangular local corridor, then try a padded diagonal corridor.
// This is a memory-bounded reference preview, not a claim of globally optimal routing.
function selectSections(chunks,from,to,V){
 const point=p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite)&&Math.abs(p[0])<=180&&Math.abs(p[1])<=75;
 if(!point(from)||!point(to)||!Array.isArray(chunks)||!chunks.length)throw Error('Choose valid endpoints in a downloaded map.');
 const entries=chunks.map(c=>({c,b:V.bounds(c)}));
 const inside=p=>entries.some(({b})=>V.intersects(b,[...p,...p]));
 if(!inside(from)||!inside(to))throw Error('Both endpoints must be inside downloaded sections.');
 if(chunks.length<=MAX_SECTIONS)return {chunks:chunks.slice(),scoped:false,paddingKm:null};
 const scale=111.195*Math.cos(Math.max(Math.abs(from[1]),Math.abs(to[1]))*Math.PI/180);
 for(const paddingKm of [5,3,2,1,.5]){
  const dx=paddingKm/scale,dy=paddingKm/111.195;
  const box=[Math.min(from[0],to[0])-dx,Math.min(from[1],to[1])-dy,Math.max(from[0],to[0])+dx,Math.max(from[1],to[1])+dy];
  const hits=entries.filter(({b})=>V.intersects(b,box)).map(x=>x.c);
  if(hits.length&&hits.length<=MAX_SECTIONS)return {chunks:hits,scoped:true,paddingKm,corridor:"rectangle"};
 }
 for(const paddingKm of [5,3,2,1,.5]){
  const dx=paddingKm/scale,dy=paddingKm/111.195;
  const hits=entries.filter(({b})=>segmentHits(from,to,[b[0]-dx,b[1]-dy,b[2]+dx,b[3]+dy])).map(x=>x.c);
  if(hits.length&&hits.length<=MAX_SECTIONS)return {chunks:hits,scoped:true,paddingKm,corridor:'diagonal'};
 }
 throw Error('Journey exceeds the 64-section preview limit. Choose closer endpoints or split the journey.');
}
// Retry at most two distinct, complete bent corridors after an actual no-path result.
// Offset the midpoint on either side of the direct line; no sections are truncated.
function alternativeSections(chunks,from,to,V,first){
 if(!first.scoped)return [];
 const entries=chunks.map(c=>({c,b:V.bounds(c)})),scale=111.195*Math.cos(Math.max(Math.abs(from[1]),Math.abs(to[1]))*Math.PI/180);
 const vx=(to[0]-from[0])*scale,vy=(to[1]-from[1])*111.195,length=Math.hypot(vx,vy);
 if(length<.1)return [];
 const offset=Math.min(10,Math.max(2,length*.25)),mid=[(from[0]+to[0])/2,(from[1]+to[1])/2];
 const seen=new Set([first.chunks.map(c=>chunks.indexOf(c)).join(',')]),out=[];
 for(const sign of [1,-1]){
  for(const factor of [1,.5]){
   const via=[mid[0]-sign*vy/length*offset*factor/scale,mid[1]+sign*vx/length*offset*factor/111.195];
   for(const paddingKm of [5,3,2,1,.5]){
    const dx=paddingKm/scale,dy=paddingKm/111.195;
    const hits=entries.filter(({b})=>{const box=[b[0]-dx,b[1]-dy,b[2]+dx,b[3]+dy];return segmentHits(from,via,box)||segmentHits(via,to,box);}).map(x=>x.c);
    const key=hits.map(c=>chunks.indexOf(c)).join(',');
    if(!hits.length||hits.length>MAX_SECTIONS||seen.has(key)||!hits.some(c=>!first.chunks.includes(c)))continue;
    seen.add(key);out.push({chunks:hits,scoped:true,paddingKm,corridor:'detour',side:sign});break;
   }
   if(out.length&&out.at(-1).side===sign)break;
  }
  if(out.length>=2)break;
 }
 return out;
}
function retryable(error){return error==='No connected mapped path found for this profile within this area.'||error==='No connected mapped node close enough to both endpoints for this profile. Try other endpoints or refresh the map.';}
function plan(areas,from,to,options){budget(areas);if(options?.mode==='walk'){if(Object.keys(options).some(k=>k!=='mode'))throw Error('Invalid walking preference.');if(!S.point(from)||!S.point(to)||S.dist(from,to)>1200||S.dist(from,to)<1)throw Error('Choose distinct walking endpoints within 1.2 km.');const detailed=areas.filter(a=>a.detail!=='regional');if(!detailed.length)throw Error('Detailed pedestrian map required.');const r=A.routeProfile(detailed,from,to,'walk',{regionalPreview:true,preference:'direct'});if(!Number.isFinite(r.startGap)||!Number.isFinite(r.endGap)||r.startGap>15||r.endGap>15)throw Error('No connected pedestrian path within 15 m of both endpoints.');return {...r,mode:'walk',referenceOnly:true,sectionCount:detailed.length};}const preferences=policy(options);const r=A.routeProfile(areas,from,to,'drive',{regionalPreview:true,...preferences});return {...r,referenceOnly:true,sectionCount:areas.length,preferences};}
return {MAX_SECTIONS,MAX_ROAD_POINTS,MAX_RULES,compact,compactRead,budget,policy,selectSections,alternativeSections,retryable,plan};});
