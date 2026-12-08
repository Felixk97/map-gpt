'use strict';
const {test}=require('node:test'),assert=require('node:assert/strict');
const M=require('../netlify/lib/mapbox'),V=require('../netlify/lib/mobility'),B=require('../netlify/lib/request-budget');
const secret='fixture-secret-not-a-real-key', from=[101.7,3.1],to=[101.71,3.11];
const json=(v,type='application/json')=>new Response(JSON.stringify(v),{headers:{'content-type':type}});
const route={geometry:{type:'LineString',coordinates:[from,to]},distance:1000,duration:90,legs:[]};
const ors={features:[{geometry:{coordinates:[from,to]},properties:{summary:{distance:1000,duration:90},segments:[]}}]};
const tom={routes:[{legs:[{points:[from,to].map(([longitude,latitude])=>({longitude,latitude}))}],summary:{lengthInMeters:1000,travelTimeInSeconds:90}}]};
test('Mapbox rejects reflection and oversized results; valid route still returned',async()=>{
 const q={mode:'drive',from,to};
 const r=await M.directions(q,secret,async(u,o)=>{assert.equal(o.redirect,'error');return json({code:'Ok',routes:[route]});});assert.equal(r.routes.length,1);
 for(const bad of [{code:'Ok',routes:[{...route,other:secret}]},{code:'Ok',routes:[route],padding:'x'.repeat(4*1024*1024)}])await assert.rejects(M.directions(q,secret,async()=>json(bad)));
});
test('Mobility responses bounded and credential checked; GeoJSON is accepted',async()=>{
 for(const [mode,env,fixture] of [['cycle',{ORS_API_KEY:secret},ors],['motorcycle',{TOMTOM_API_KEY:secret},tom]]){
 const q={mode,from,to};assert.equal((await V.route(q,env,async(u,o)=>{assert.equal(o.redirect,'error');return json(fixture,mode==='cycle'?'application/geo+json':'application/json');})).distance,1);
 for(const bad of [{...fixture,ignored:secret},{...fixture,padding:'x'.repeat(4*1024*1024)}])await assert.rejects(V.route(q,env,async()=>json(bad)));
 }
});
test('Shared quota denies error responses and token reflections even alongside result 1',async()=>{
 const env={ROUTING_SHARED_BUDGET_ENABLED:'true',ROUTING_SHARED_DAILY_LIMIT:'10',ROUTING_REDIS_REST_URL:'https://redis.example.test',ROUTING_REDIS_REST_TOKEN:secret};
 for(const bad of [{result:1,error:'ERR'}, {result:1,other:secret},null,[1],{result:'1'}])assert.equal(await B.createSharedBudget(env,async()=>json(bad)).take(),false);
 assert.equal(await B.createSharedBudget(env,async()=>json({result:1})).take(),true);
});
test('Hosted fallback routing rejects reflected provider credentials without disclosing them',async()=>{
 const handler=require('../netlify/functions/routing').handler;const old=global.fetch;const vars=['ORS_API_KEY','TOMTOM_API_KEY','AMAP_ROUTING_ENABLED','MAPBOX_ACCESS_TOKEN','CONTEXT','NETLIFY','ROUTING_SHARED_BUDGET_ENABLED'];const before=Object.fromEntries(vars.map(k=>[k,process.env[k]]));
 try{for(const k of vars)delete process.env[k];process.env.ORS_API_KEY=secret;process.env.TOMTOM_API_KEY=secret;
 for(const [mode,fixture] of [['walk',ors],['drive',tom]]){const q={mode,from,to};const event={httpMethod:'POST',body:JSON.stringify(q)};global.fetch=async(u,o)=>{assert.equal(o.redirect,'error');return json(fixture);};assert.equal((await handler(event)).statusCode,200);global.fetch=async()=>json({...fixture,ignored:secret});const r=await handler(event);assert.equal(r.statusCode,502);assert(!r.body.includes(secret));}
 }finally{global.fetch=old;for(const k of vars){if(before[k]===undefined)delete process.env[k];else process.env[k]=before[k];}}
});
