'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const E=require('../assets/explore-batch');
const centre=[101.7000,3.1000];
const fixture=[
 {type:'node',id:1,lon:101.701,lat:3.101,tags:{amenity:'parking',name:'Central Parking'}},
 {type:'way',id:2,center:{lon:101.702,lat:3.102},tags:{amenity:'clinic',name:'Clinic A'}},
 {type:'node',id:3,lon:101.703,lat:3.103,tags:{amenity:'restaurant',name:'Cafe B'}},
 {type:'node',id:4,lon:101.704,lat:3.104,tags:{highway:'services',name:'Highway Rest'}},
 {type:'node',id:5,lon:101.705,lat:3.105,tags:{highway:'motorway_junction',name:'Exit 123'}},
 {type:'node',id:6,lon:101.706,lat:3.106,tags:{amenity:'charging_station',name:'EV Point'}},
 {type:'node',id:7,lon:999,lat:3.1,tags:{amenity:'parking',name:'Bad Coord'}},
 {type:'node',id:8,lon:101.701,lat:3.101,tags:{amenity:'parking',name:'Private Parking',access:'private'}}
];
test('one Overpass query combines all selected categories and deduplicates shared tag selectors',()=>{
 const q=E.buildQuery(['parking','clinic','rest','exits','ev'],centre);
 assert.match(q,/\[out:json\]\[timeout:10\]/);
 assert.match(q,/amenity"="parking/);assert.match(q,/amenity"="clinic/);
 assert.match(q,/highway"="services/);assert.match(q,/amenity"="rest_area/);
 assert.match(q,/highway"="motorway_junction/);assert.match(q,/amenity"="charging_station/);
 assert.equal((q.match(/around:2000/g)||[]).length,6);
 assert.throws(()=>E.buildQuery(['unknown'],centre),/Unsupported/);
 assert.throws(()=>E.buildQuery(['parking'],[999,0]),/Invalid/);
});
test('response is separated into category-specific results, including way centres',()=>{
 const grouped=E.classify(fixture,['parking','clinic','restaurant','rest','exits','ev'],centre);
 assert.equal(grouped.get('parking').length,1);
 assert.equal(grouped.get('parking')[0].name,'Central Parking');
 assert.equal(grouped.get('clinic')[0].coord[0],101.702);
 assert.equal(grouped.get('restaurant')[0].name,'Cafe B');
 assert.equal(grouped.get('rest')[0].name,'Highway Rest');
 assert.equal(grouped.get('exits')[0].name,'Exit 123');
 assert.equal(grouped.get('ev')[0].name,'EV Point');
});
test('selected categories are fetched together in one request and cached separately',async()=>{
 let calls=0,body='';const cache=new Map();
 const fetcher=async(url,opts)=>{calls++;body=opts.body;return {ok:true,json:async()=>({elements:fixture})};};
 const first=await E.search(['parking','clinic','restaurant','rest','exits','ev'],centre,{fetcher,cache,endpoints:['primary','backup']});
 assert.equal(calls,1);assert.equal(first.size,6);assert.equal(first.get('parking').rows.length,1);assert.equal(first.get('clinic').rows.length,1);assert.match(body,/amenity"="restaurant/);
 const second=await E.search(['parking','clinic'],centre,{fetcher,cache,endpoints:['primary','backup'],now:Date.now()+1000});
 assert.equal(calls,1);assert.match(second.get('parking').source,/cached/);
});
test('bundled local results are used before remote lookup and offline categories stay usable',async()=>{
 let calls=0;const localData={parking:[{name:'Local Car Park',coord:[101.701,3.101],detail:'parking'}]};
 const result=await E.search(['parking','restaurant'],centre,{localData,online:false,fetcher:async()=>{calls++;throw Error('should not run');},cache:new Map()});
 assert.equal(calls,0);assert.equal(result.get('parking').rows[0].name,'Local Car Park');assert.match(result.get('restaurant').error,/Offline/);
});
test('one failed Overpass endpoint falls back to the second endpoint',async()=>{
 const urls=[];const result=await E.search(['parking','clinic'],centre,{cache:new Map(),endpoints:['primary','backup'],fetcher:async(url)=>{urls.push(url);if(url==='primary')throw Error('busy');return {ok:true,json:async()=>({elements:fixture})};}});
 assert.deepEqual(urls,['primary','backup']);assert.equal(result.get('parking').rows.length,1);assert.equal(result.get('clinic').rows.length,1);
});
test('aborted combined search does not silently become a successful empty result',async()=>{
 const controller=new AbortController();controller.abort();await assert.rejects(E.search(['parking'],centre,{signal:controller.signal,fetcher:async()=>({ok:true,json:async()=>({elements:[]})})}),/cancelled|aborted/i);
});
test('main application wires the batched search and no longer serializes one request per category',()=>{
 const fs=require('node:fs'),path=require('node:path'),index=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
 assert.match(index,/<script src="\.\/assets\/explore-batch\.js"><\/script>/);
 assert.match(index,/ExploreBatch\.search\(states\.map\(s=>s\.kind\)/);
 assert.match(index,/clearExplore/);
 assert.doesNotMatch(index,/exploreQueue/);
});
