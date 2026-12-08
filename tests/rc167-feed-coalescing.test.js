'use strict';
const {test}=require('node:test'),assert=require('node:assert/strict');
const {createFeedLoader}=require('../netlify/lib/gtfs-fetch');
const tick=()=>new Promise(resolve=>setImmediate(resolve));
test('simultaneous feed callers share one download and decode; later calls refresh',async()=>{
 let fetched=0,decoded=0;
 const load=createFeedLoader({fetcher:async(url,opts)=>{fetched++;assert.equal(opts.redirect,'error');assert.ok(opts.signal);return url;},decode:async r=>{decoded++;return {r};}});
 const a=load('rapid'),b=load('rapid');assert.equal(a,b);assert.deepEqual(await a,{r:'rapid'});assert.equal(fetched,1);assert.equal(decoded,1);
 await load('rapid');assert.equal(fetched,2);assert.equal(decoded,2);
});
test('at most two feed downloads and decodes are in flight',async()=>{
 let active=0,peak=0;const release=[];
 const load=createFeedLoader({fetcher:async u=>{active++;peak=Math.max(peak,active);return u;},decode:u=>new Promise(resolve=>release.push(()=>{active--;resolve(u);}))});
 const results=['a','b','c','d'].map(load);await tick();assert.equal(release.length,2);assert.equal(peak,2);
 release.shift()();await tick();assert.equal(release.length,2);release.shift()();await tick();assert.equal(release.length,2);
 release.splice(0).forEach(f=>f());assert.deepEqual(await Promise.all(results),['a','b','c','d']);assert.equal(peak,2);
});
test('a failed feed releases the shared promise for a retry',async()=>{
 let n=0;const load=createFeedLoader({fetcher:async()=>{if(++n===1)throw Error('fixture error');return 42;},decode:r=>r});
 const a=load('x'),b=load('x');assert.equal(a,b);await assert.rejects(a,/fixture error/);assert.equal(await load('x'),42);assert.equal(n,2);
});
test('rail overlay coalesces refresh and labels stale fallback',async()=>{
 const feeds=require('../netlify/lib/gtfs-fetch'),original=feeds.loadFeed;let calls=0,fail=false;
 const sample={'routes.txt':'route_id,route_type,route_long_name\nr,2,Test\n','stops.txt':'stop_id,stop_name,stop_lon,stop_lat\na,A,101.7,3.1\nb,B,101.8,3.2\n','trips.txt':'route_id,trip_id\nr,t\n','stop_times.txt':'trip_id,stop_id,stop_sequence\nt,a,1\nt,b,2\n'};
 const clock=Date.now;let now=clock();Date.now=()=>now;
 feeds.loadFeed=async()=>{calls++;await tick();if(fail)throw Error('test');return sample;};
 const path=require.resolve('../netlify/functions/rail-network');delete require.cache[path];
 try{const {handler}=require(path);const req={httpMethod:'GET'};const results=await Promise.all([handler(req),handler(req),handler(req)]);assert.equal(calls,2);assert.ok(results.every(r=>r.statusCode===200));assert.equal((await handler(req)).statusCode,200);assert.equal(calls,2);
 now+=3600001;fail=true;const result=await handler(req);assert.equal(result.statusCode,200);assert.equal(JSON.parse(result.body).stale,true);assert.equal(result.headers['Cache-Control'],'no-store');assert.equal(calls,4);
 }finally{feeds.loadFeed=original;Date.now=clock;delete require.cache[path];}
});
