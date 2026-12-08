(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.JourneyTools=api})(globalThis,()=>{
const allowed=['motorway','ferry','unpaved'];
function exclusions(v){return Array.isArray(v)?allowed.filter(x=>v.includes(x)):[];}
function point(v){return Array.isArray(v)&&v.length===2&&v.every(Number.isFinite)&&Math.abs(v[0])<=180&&Math.abs(v[1])<=90;}
function place(v){return v&&point(v.coord)&&typeof v.name==='string'&&v.name.trim()?{name:v.name.trim().slice(0,180),coord:v.coord.slice()}:null;}
function route(r){return r?.geometry?.coordinates?.length>=2&&r.geometry.coordinates.every(point)&&Number.isFinite(r.distance)&&r.distance>=0&&Number.isFinite(r.duration)&&r.duration>=0;}
function best(routes,avoid){return (routes||[]).filter(r=>route(r)&&(!avoid||r.tollStatus==='avoid')).sort((a,b)=>a.duration-b.duration)[0]||null;}
function totals(legs){if(!legs.length||!legs.every(route))return null;return legs.reduce((a,r)=>({distance:a.distance+r.distance,duration:a.duration+r.duration}),{distance:0,duration:0});}
function compare(base,legs){const t=totals(legs);if(!route(base)||!t||!base.provider||legs.some(r=>r.provider!==base.provider||r.tollStatus!==base.tollStatus))return null;return {distance:t.distance-base.distance,duration:t.duration-base.duration};}
return {exclusions,point,place,route,best,totals,compare};});
