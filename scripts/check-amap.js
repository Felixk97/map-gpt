'use strict';
// Developer-only, one request per explicit invocation. Never log key, URL or raw payload.
const A=require('../netlify/lib/amap');
const query=avoid=>({mode:'drive',from:[101.713,3.1579],to:[101.6869,3.134],avoid});
async function check(key,avoid=false,fetcher=fetch){
 if(typeof key!=='string'||!/^[a-f0-9]{32}$/i.test(key.trim()))return {ok:false,status:'Enter a valid 32-character Web Service key.'};
 try{
  const {routes}=await A.directions(query(avoid),key.trim(),fetcher);
  return {ok:true,provider:'AMap',test:'Kuala Lumpur public sample',avoidTolls:avoid,routeCount:routes.length,routes:routes.map(r=>({distanceKm:Math.round(r.distance/10)/100,durationMinutes:Math.round(r.duration/6)/10,tollStatus:r.tollStatus,directionalInstructions:r.providerGuidance.instructions.length,laneDirectionHints:r.providerGuidance.instructions.filter(i=>i.laneDirection).length,trafficSegments:r.amapTraffic.length,signalCount:r.amapSignalCount})),note:'Coverage test for this sample only; not a field test, quota check, junction imagery or individual lane geometry.'};
 }catch(e){return {ok:false,status:'No valid AMap route. Check overseas permissions, key restrictions, quota, network and sample coverage.',...(typeof e?.providerCode==='string'&&/^\d{1,8}$/.test(e.providerCode)?{providerCode:e.providerCode}:{})};}
}
if(require.main===module){const args=process.argv.slice(2);if(args.some(a=>a!=='--avoid-tolls')||args.length>1){console.error('Usage: python3 scripts/check-amap.py [--avoid-tolls]');process.exitCode=2;}else check(process.env.AMAP_API_KEY,args.includes('--avoid-tolls')).then(result=>{console.log(JSON.stringify(result,null,2));process.exitCode=result.ok?0:1;});}
module.exports={check,query};
