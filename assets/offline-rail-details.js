/* Conservative offline journey references. No invented total or platform. */
(function(root){'use strict';
const F=typeof module==='object'&&module.exports?require('./journey-fares'):root.JourneyFares;
const C=typeof module==='object'&&module.exports?require('./transit-guide'):root.TransitGuideCore;
const G=typeof module==='object'&&module.exports?require('./transit-geometry'):root.TransitGeometry;
function fare(j,mode='cashless'){const f=F.calculate(j,mode,false);const amount=n=>'RM '+n.toFixed(2);return {...f,label:f.complete?amount(f.total)+(f.estimate||f.reverse?' · estimate':' · reference fare'):f.tickets.some(t=>t.price!==null)?amount(f.known)+' known · total unavailable':'Fare unavailable'};}
function boarding(l){if(l?.kind!=='rail'&&l?.kind!=='bus')return null;const p=C.platformAdvice(l);return {direction:l.direction||null,next:l.stops?.[1]||null,platform:p&&!p.conflict?p.platform||null:null,level:p&&!p.conflict?p.level||null:null,conflict:!!p?.conflict};}
// A visual station sequence only. Never convert it into a road route or GPS target.
const coordOK=p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite)&&p[0]>=99&&p[0]<=120&&p[1]>=0&&p[1]<=8;
const textOK=s=>typeof s==='string'&&s.trim().length>0&&s.length<=160;
function validatePreview(value){if(!value||!Array.isArray(value.legs)||!value.legs.length||value.legs.length>32)return null;let count=0;const legs=[];for(const l of value.legs){if(!l||!textOK(l.route)||!/^#[0-9a-f]{6}$/i.test(l.color)||!Array.isArray(l.stops)||l.stops.length<2||l.stops.length>160)return null;count+=l.stops.length;if(count>512)return null;const stops=[];for(const st of l.stops){if(!st||!textOK(st.name)||!coordOK(st.coord))return null;stops.push({name:st.name,coord:st.coord.slice()});}legs.push({route:l.route,color:l.color,stops});}return {legs};}
function preview(j){return validatePreview({legs:(j?.legs||[]).filter(l=>l.kind==='rail'||l.kind==='bus'&&l.route&&l.stopCoords).map(l=>({route:l.route,color:l.color,stops:(l.stops||[]).map((name,i)=>({name,coord:l.stopCoords?.[i]}))}))});}
function coverage(value,boxes){const j=validatePreview(value);if(!j||!Array.isArray(boxes))return null;const stations=j.legs.flatMap(l=>l.stops),inside=stations.filter(s=>boxes.some(b=>s.coord[0]>=b[0]&&s.coord[0]<=b[2]&&s.coord[1]>=b[1]&&s.coord[1]<=b[3]));return inside.length?{journey:j,inside,partial:inside.length<stations.length}:null;}
// Only match named rail geometry from the downloaded map, not unnamed parallel tracks.
function alignPreview(value,features=[]){
 const j=validatePreview(value);if(!j)return null;const geo=G||root.TransitGeometry;let matched=0,total=0,budget=0;const segments=[],groups=new Map();
 // A named line is the minimum evidence; join only exact shared endpoints with no branch.
 if(geo)for(const f of features.filter(f=>f.kind==='rail'&&typeof f.label==='string'&&/\b(line|lrt|mrt|monorail|komuter|transit|ekspres|express)\b/i.test(f.label)&&geo.key(f.label)&&Array.isArray(f.points)&&f.points.length>=2&&f.points.length<=12000&&f.points.every(coordOK)).slice(0,500)){
  if(budget+f.points.length>30000)continue;budget+=f.points.length;const k=geo.key(f.label);if(!groups.has(k))groups.set(k,[]);groups.get(k).push(f.points);
 }
 const byLine=new Map();for(const [key,ways] of groups){const ends=new Map(),used=new Set(),chains=[];for(const [i,w] of ways.entries())for(const p of [w[0],w.at(-1)]){const k=p.join(',');if(!ends.has(k))ends.set(k,[]);ends.get(k).push(i);}
  for(let i=0;i<ways.length;i++){if(used.has(i))continue;used.add(i);let c=ways[i].slice();for(let side=0;side<2;side++){if(side)c.reverse();while(c.length<30000){const tail=c.at(-1).join(','),ids=ends.get(tail);if(ids?.length!==2)break;const next=ids.find(n=>!used.has(n));if(next===undefined)break;const w=ways[next],v=w[0].join(',')===tail?w:w.slice().reverse();if(v[0].join(',')!==tail||c.length+v.length>30000)break;used.add(next);c.push(...v.slice(1));}if(side)c.reverse();}chains.push(c);}
  // Keep original fragments as candidates, but never add a connector between disconnected ways.
  byLine.set(key,[...chains,...ways]);
 }
 for(const l of j.legs)for(let i=1;i<l.stops.length;i++){const stops=[l.stops[i-1].coord,l.stops[i].coord];let shape=null;for(const path of byLine.get(geo?.key(l.route))||[]){const candidate=geo.slice(path,stops,.06);if(candidate&&candidate.distance<=geo.length(stops)*3+.15&&(!shape||candidate.score<shape.score))shape=candidate;}
  total++;if(shape){matched++;segments.push({color:l.color,points:shape.coordinates,mapped:true});}else segments.push({color:l.color,points:stops,mapped:false});}
 return {segments,matched,total};
}
function drawPreview(ctx,project,j,boxes,w,h,alignment=null){ctx.save();ctx.beginPath();for(const [a,b,c,d] of boxes){[[a,b],[c,b],[c,d],[a,d]].map(project).forEach((p,i)=>i?ctx.lineTo(...p):ctx.moveTo(...p));ctx.closePath();}ctx.clip();ctx.lineJoin='round';ctx.lineCap='round';for(const l of alignment?.segments||j.legs.map(l=>({color:l.color,points:l.stops.map(s=>s.coord)}))){ctx.beginPath();l.points.forEach((s,i)=>{const p=project(s);i?ctx.lineTo(...p):ctx.moveTo(...p);});ctx.strokeStyle='#fff';ctx.lineWidth=9;ctx.stroke();ctx.strokeStyle=l.color;ctx.lineWidth=5;ctx.stroke();}const used=[];for(const l of j.legs){for(const [i,s] of l.stops.entries()){const [x,y]=project(s.coord);if(x<0||x>w||y<0||y>h)continue;const end=i===0||i===l.stops.length-1;ctx.beginPath();ctx.arc(x,y,end?6:3,0,Math.PI*2);ctx.fillStyle='#fff';ctx.fill();ctx.strokeStyle=l.color;ctx.lineWidth=2;ctx.stroke();if(!end||used.some(p=>Math.abs(p[0]-x)<110&&Math.abs(p[1]-y)<24))continue;used.push([x,y]);ctx.font='600 11px system-ui,sans-serif';ctx.textAlign='center';ctx.lineWidth=3;ctx.strokeStyle='#fff';ctx.strokeText(s.name,x,y-11);ctx.fillStyle='#152d45';ctx.fillText(s.name,x,y-11);}}ctx.restore();}
function transferReference(j,l){if(l?.kind!=='transfer')return null;const g=C?.stationGuide(j,{phase:'transfer',leg:l});return g?.sourceKeys?.length&&g.steps?.length?{title:g.title,steps:g.steps.slice(),note:'Station reference · confirm current signs.'}:null;}
function endpointReference(j,l,arrival=false){const rides=(j?.legs||[]).filter(x=>x.kind==='rail'||x.kind==='bus');if(l?.kind!=='rail'||l!==rides[arrival?rides.length-1:0])return null;const record=C.networkStation(l,arrival);if(!record)return null;const detail=C.stationDetails(record);const exits=(detail?.exits||[]).filter(e=>textOK(e.label)&&textOK(e.detail));if(!exits.length)return null;return {title:arrival?'Station exits':'Station entrances / exits',exits,note:'Station reference · confirm signs; no indoor path verified.'};}
// Foreground-only GPS evidence. No clock-based progression or automatic boarding.
function guideSample(leg,fix,state={},now=Date.now()){
 const unchanged=(extra={})=>({state:{...state,...extra},alert:null});
 if(!C.goodFix(fix,now,35))return unchanged({pending:null});
 if(Number.isFinite(state.lastTimestamp)&&fix.timestamp<=state.lastTimestamp)return unchanged();
 const points=(leg?.stops||[]).map((name,i)=>({name,coord:leg.stopCoords?.[i],index:i}));
 if(points.length<2||points.some(p=>!coordOK(p.coord)))return unchanged({pending:null});
 const end=points.length-1,others=[...(leg.priorStops||[]).map((p,i)=>({...p,index:-i-1})),...(leg.beyondStops||[]).map((p,i)=>({...p,index:end+i+1}))].filter(p=>coordOK(p.coord));
 const ranked=[...points,...others].map(p=>({...p,d:C.metres(p.coord,fix.coord)})).sort((a,b)=>a.d-b.d),p=ranked[0];
 const nextState={...state,lastTimestamp:fix.timestamp};
 // Require unique nearby station, two independent fixes, and a short evidence window.
 if(p.d+fix.accuracy>120||ranked.slice(1).some(q=>q.d-p.d<=Math.max(50,2*fix.accuracy)))return {state:{...nextState,pending:null},alert:null};
 const pending=state.pending,dt=pending?fix.timestamp-pending.timestamp:Infinity;
 if(!pending||pending.index!==p.index||dt>15000)return {state:{...nextState,pending:{index:p.index,timestamp:fix.timestamp}},alert:null};
 if(dt<2000)return {state:nextState,alert:null};
 const previous=state.observed,observed={index:p.index,name:p.name,timestamp:fix.timestamp},maxPlanned=Math.max(state.maxPlanned||0,p.index>=0&&p.index<=end?p.index:0);
 const result={...nextState,pending:null,observed,maxPlanned};let alert=null;
 const freshPrevious=previous&&fix.timestamp-previous.timestamp<=600000;
 if(p.index<0&&freshPrevious&&previous.index<0&&p.index<previous.index)alert='wrong';
 else if(p.index>=0&&p.index<end&&freshPrevious&&previous.index>p.index&&previous.index<=end&&previous.index>0)alert='wrong';
 else if(p.index>end&&maxPlanned>0&&freshPrevious&&previous.index>0)alert='missed';
 else if(p.index===end)alert='arrival';
 else if(end>1&&p.index===end-1)alert='approach';
 // Suppress duplicates for each leg, but preserve observed station evidence.
 const emitted=state.emitted||[];if(alert&&emitted.includes(alert))alert=null;
 if(alert)result.emitted=[...emitted,alert];return {state:result,alert};
}
// Only describe a recently observed station, never extrapolate a train's position from time.
function rideProgress(leg,state={},now=Date.now()){const o=state.observed,n=leg?.stops?.length||0;if(n<2||!o||!Number.isInteger(o.index)||o.index<0||o.index>=n||!Number.isFinite(o.timestamp)||now-o.timestamp>90000||o.timestamp>now+2000||o.name!==leg.stops[o.index])return null;return {station:o.name,next:leg.stops[o.index+1]||null,remaining:n-1-o.index};}
const api={rideProgress,guideSample,endpointReference,fare,boarding,preview,validatePreview,coverage,alignPreview,drawPreview,transferReference};if(typeof module==='object'&&module.exports)module.exports=api;else root.OfflineRailDetails=api;
})(globalThis);
