importScripts('transit-core.js');
const blobs=new Map(),decoding=new Map(),graphs=new Map();
let manifestPromise;
async function manifest(){if(!manifestPromise)manifestPromise=fetch('../data/manifest.json',{cache:'no-cache',signal:AbortSignal.timeout(5000)}).then(r=>r.ok?r.json():{}).catch(()=>({}));return manifestPromise}
// Share the active decode without keeping decoded timetable tables in a second cache.
function readFeed(id){
 if(decoding.has(id))return decoding.get(id);
 const task=decodeFeed(id).finally(()=>decoding.delete(id));
 decoding.set(id,task);return task;
}
async function decodeFeed(id){
 const cached=blobs.get(id);
 if(cached){
  try{return {files:await unzipBrowser(cached.buffer),source:cached.source,updated:cached.updated};}
  catch{blobs.delete(id);}
 }
 const m=await manifest(),entry=m.feeds?.[id],errors=[],urls=[];
 if(entry)urls.push({url:'../data/'+id+'.zip',source:'snapshot',updated:entry.updated});
 urls.push({url:FEEDS[id],source:'official API',updated:null});
 if(entry&&Date.now()-Date.parse(entry.updated)>86400000)urls.reverse();
 for(const x of urls){
  try{
   const r=await fetch(x.url,{signal:AbortSignal.timeout(22000)});
   if(!r.ok)throw Error('HTTP '+r.status);
   const buffer=await r.arrayBuffer(),bytes=new Uint8Array(buffer);
   if(bytes[0]!==80||bytes[1]!==75)throw Error('Not a GTFS ZIP');
   // Only cache downloads that actually decompress. A damaged preferred
   // snapshot should fall through to the other already configured source.
   const files=await unzipBrowser(buffer),updated=x.updated||new Date().toISOString();
   blobs.set(id,{buffer,source:x.source,updated});return {files,source:x.source,updated};
  }catch(e){errors.push(x.source+': '+e.message);}
 }
 throw Error(id+' — '+errors.join('; '));
}
async function loadFeeds(ids,progress){let good={},fail=[],meta={};await Promise.all(ids.map(async id=>{try{progress('Loading '+id+' timetable…');let x=await readFeed(id);good[id]=x.files;meta[id]={source:x.source,updated:x.updated};progress(id+' ready')}catch(e){fail.push(id+': '+e.message)}}));if(!Object.keys(good).length)throw Error('No GTFS datasets loaded. '+fail.join(' / '));return {good,fail,meta}}
async function graphFor(region,progress){if(graphs.has(region))return graphs.get(region);let job=(async()=>{let ids=region==='penang'?['penang','ktmb']:['rapid','ktmb','bus','feeder'];let c=await loadFeeds(ids,progress);progress('Preparing stops, transfers and timetables…');let graph=network(c.good);buildSchedule(graph,c.good);if(!graph.board.size)throw Error('No usable timetable rows found');return {graph,feeds:Object.keys(c.good),fail:c.fail,meta:c.meta}})();graphs.set(region,job);try{return await job}catch(e){graphs.delete(region);throw e}}
self.onmessage=async ({data:q})=>{let send=x=>self.postMessage({id:q.id,...x}),progress=message=>send({progress:message});try{if(q.kind==='network'){let c=await loadFeeds(['rapid','ktmb'],progress),o=railOverlay(c.good);if(!o.lines.length)throw Error('Rail feed has no usable shapes or stop sequences');send({result:{...o,fail:c.fail,meta:c.meta}});return}if(q.kind==='plan'){let region=q.from[1]>5&&q.from[1]<6&&q.from[0]<101&&q.to[1]>5&&q.to[1]<6&&q.to[0]<101?'penang':'kl';let c=await graphFor(region,progress);const result=await planOptions(c.graph,q.from,q.to,q.depart,q.avoid||[],progress);send({result:{...result,feeds:c.feeds,fail:c.fail,meta:c.meta}});return}throw Error('Unknown request')}catch(e){send({error:e.message})}};
