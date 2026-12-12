const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const html=fs.readFileSync(require.resolve('../index.html'),'utf8');
const code=html.slice(html.indexOf('function routingFetch('),html.indexOf('async function calculateDrivingRoute('));
test('fresh driving route requests bypass HTTP cache, including OSRM fallback; source revision is not fabricated',async()=>{
 let calls=[],mode='hosted',now=123456789;
 const route={geometry:{coordinates:[[101.7,3.1],[101.8,3.2]]},duration:60,distance:1000};
 const fetch=async(u,o)=>{calls.push({u,o});assert.equal(o.cache,'no-store');if(u.startsWith('/.netlify'))return {ok:mode==='hosted',status:mode==='hosted'?200:502,json:async()=>({routes:[{...route,provider:'TomTom'}]})};return {ok:true,json:async()=>({code:'Ok',routes:[route]})};};
 const ctx={window:{JourneyRuntime:{blocked:()=>false,exclusions:()=>[],request:fetch}},fetch,Date:{now:()=>now},tollClass:()=>false};vm.createContext(ctx);vm.runInContext(code,ctx);
 let s=new AbortController().signal,opts=[[101.7,3.1],[101.8,3.2],false,s];
 let a=await ctx.driveRequest(...opts);assert.equal(a[0].provider,'TomTom');assert.equal(a[0].routeRequestedAt,now);assert.equal(calls.length,1);
 mode='fallback';now++;let b=await ctx.driveRequest(...opts);assert.equal(b[0].provider,'OSRM');assert.equal(b[0].routeRequestedAt,now);assert.equal(calls.length,3);assert.equal(b[0].mapUpdatedAt,undefined);
 delete ctx.window.JourneyRuntime;mode='hosted';await ctx.driveRequest(...opts);assert.equal(calls.length,4);
});
