'use strict';
const {test}=require('node:test'),assert=require('node:assert/strict');
const {createTransitCache}=require('../netlify/lib/transit-cache');
const {createFeedLoader}=require('../netlify/lib/gtfs-fetch');
const tick=()=>new Promise(r=>setImmediate(r));
test('partial data refreshes sooner than complete feeds',async()=>{
 let now=1000,calls=0;
 const load=createTransitCache({clock:()=>now,refresh:async()=>({fail:++calls===1?['missing bus']:[],graph:calls})});
 const a=await load('kl');assert.equal(a.graph,1);now+=299999;assert.equal((await load('kl')).graph,1);
 now++;assert.equal((await load('kl')).graph,2);now+=300000;assert.equal((await load('kl')).graph,2);assert.equal(calls,2);
});
test('failed refresh coalesces and backs off without resetting age; expired fallback rejected',async()=>{
 let now=1000,calls=0,fail=false;
 const load=createTransitCache({clock:()=>now,refresh:async()=>{calls++;if(fail)throw Error('offline');return {graph:1,fail:[]};}});
 const a=await load('kl');now+=3600000;fail=true;
 const p=load('kl'),q=load('kl');assert.equal(p,q);const b=await p;assert.equal(b.stale,true);assert.equal(b.at,a.at);assert.equal(b.fail.length,1);
 now+=59999;assert.equal((await load('kl')).stale,true);assert.equal(calls,2);
 now++;await load('kl');assert.equal(calls,3);now=a.at+86400001;await assert.rejects(load('kl'),/offline/);
 now+=60000;fail=false;const c=await load('kl');assert.equal(c.stale,false);assert.equal(c.at,now);
});
test('cold failures back off independently by region',async()=>{
 let now=0,calls=0;const load=createTransitCache({clock:()=>now,refresh:async k=>{calls++;if(k==='kl')throw Error('unavailable');return {fail:[]};}});
 await assert.rejects(load('kl'),/unavailable/);await assert.rejects(load('kl'),/unavailable/);assert.equal(calls,1);assert.equal((await load('penang')).stale,false);assert.equal(calls,2);
 now=60000;await assert.rejects(load('kl'));assert.equal(calls,3);
});
test('queue rejects overflow but existing duplicate can join; slots recover',async()=>{
 assert.throws(()=>createFeedLoader({concurrency:0}),/limits/);
 const release=[];const load=createFeedLoader({concurrency:1,maxPending:2,fetcher:async u=>u,decode:u=>new Promise(r=>release.push(()=>r(u)))});
 const a=load('a'),b=load('b');assert.equal(load('a'),a);await assert.rejects(load('c'),/busy/);await tick();release.shift()();await a;await tick();const c=load('c');release.shift()();await b;await tick();release.shift()();assert.equal(await c,'c');
});
test('partial rail overlay is not publicly cached and retries after five minutes',async()=>{
 const feeds=require('../netlify/lib/gtfs-fetch'),original=feeds.loadFeed;let calls=0,partial=true,now=Date.now();const clock=Date.now;
 const sample={'routes.txt':'route_id,route_type,route_long_name\nr,2,Test\n','stops.txt':'stop_id,stop_name,stop_lon,stop_lat\na,A,101.7,3.1\nb,B,101.8,3.2\n','trips.txt':'route_id,trip_id\nr,t\n','stop_times.txt':'trip_id,stop_id,stop_sequence\nt,a,1\nt,b,2\n'};
 Date.now=()=>now;feeds.loadFeed=async u=>{calls++;if(partial&&u.includes('ktmb'))throw Error('fixture outage');return sample;};
 const path=require.resolve('../netlify/functions/rail-network');delete require.cache[path];
 try{const {handler}=require(path),req={httpMethod:'GET'};const first=await handler(req);assert.equal(first.statusCode,200);assert.equal(first.headers['Cache-Control'],'no-store');assert.equal(JSON.parse(first.body).fail.length,1);now+=299999;await handler(req);assert.equal(calls,2);now++;partial=false;const result=await handler(req);assert.equal(calls,4);assert.equal(JSON.parse(result.body).fail.length,0);assert.equal(result.headers['Cache-Control'],'public,max-age=1800');}
 finally{feeds.loadFeed=original;Date.now=clock;delete require.cache[path];}
});
