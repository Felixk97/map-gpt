'use strict';
const {test}=require('node:test'),assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const source=fs.readFileSync(path.join(__dirname,'../assets/transit-worker.js'),'utf8');
function fixture({badSnapshot=false,badOfficial=false}={}){
 const downloads={},decodes={},seen={};let officialFails=badOfficial;
 const fixtureUrls={'rapid-api':1,'ktmb-api':2,'../data/rapid.zip':3,'../data/ktmb.zip':4};
 const ctx={
  importScripts(){},AbortSignal,
  self:{postMessage(x){if(x.result||x.error)seen[x.id]=x;}},
  FEEDS:{rapid:'rapid-api',ktmb:'ktmb-api'},
  fetch:async url=>{
   if(url.endsWith('manifest.json'))return {ok:true,json:async()=>({feeds:{rapid:{updated:new Date().toISOString()},ktmb:{updated:new Date().toISOString()}}})};
   downloads[url]=(downloads[url]||0)+1;
   assert.ok(fixtureUrls[url],url);
   return {ok:true,arrayBuffer:async()=>Uint8Array.from([80,75,fixtureUrls[url]]).buffer};
  },
  unzipBrowser:async buffer=>{
   const variant=new Uint8Array(buffer)[2];
   decodes[variant]=(decodes[variant]||0)+1;
   await new Promise(resolve=>setImmediate(resolve));
   if((variant===4&&badSnapshot)||(variant===2&&officialFails))throw Error('Cannot decode synthetic archive');
   return {'stops.txt':'fake'};
  },
  railOverlay:data=>({lines:Object.keys(data)})
 };
 vm.createContext(ctx);vm.runInContext(source,ctx);
 return {downloads,decodes,seen,request:id=>ctx.self.onmessage({data:{id,kind:'network'}}),restoreOfficial(){officialFails=false;}};
}
test('overlapping browser worker requests share download and decode but both receive overlays',async()=>{
 const f=fixture();await Promise.all([f.request('a'),f.request('b')]);
 assert.deepEqual(f.downloads,{'../data/rapid.zip':1,'../data/ktmb.zip':1});
 assert.deepEqual(f.decodes,{3:1,4:1});
 for(const id of ['a','b'])assert.equal(f.seen[id].result.lines.length,2);
});
test('bad preferred snapshot falls back once to official and caches only successful sources',async()=>{
 const f=fixture({badSnapshot:true});await Promise.all([f.request('a'),f.request('b')]);
 assert.deepEqual(f.downloads,{'../data/rapid.zip':1,'../data/ktmb.zip':1,'ktmb-api':1});
 assert.deepEqual(f.decodes,{2:1,3:1,4:1});
 assert.equal(f.seen.a.result.meta.ktmb.source,'official API');
 assert.equal(f.seen.b.result.lines.length,2);
 await f.request('c');
 assert.equal(f.seen.c.result.lines.length,2);
 assert.equal(f.downloads['../data/ktmb.zip'],1);
 assert.equal(f.downloads['ktmb-api'],1);
});
test('unusable sources do not poison the cache; working feeds remain available',async()=>{
 const f=fixture({badSnapshot:true,badOfficial:true});
 await f.request('a');assert.equal(f.seen.a.result.lines.length,1);assert.match(f.seen.a.result.fail[0],/ktmb.*snapshot.*official API/);
 f.restoreOfficial();await f.request('b');
 assert.equal(f.seen.b.result.lines.length,2);
 assert.deepEqual(f.downloads,{'../data/rapid.zip':1,'../data/ktmb.zip':2,'ktmb-api':2});
});
