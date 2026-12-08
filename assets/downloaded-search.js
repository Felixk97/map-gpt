(function(root,factory){const api=factory(typeof module==='object'&&module.exports?require('./smart-tools'):root.SmartTools);if(typeof module==='object'&&module.exports)module.exports=api;else root.DownloadedSearch=api})(globalThis,S=>{'use strict';
// A hung storage read must not consume the entire search. Late settlements are ignored.
function readBounded(read,signal,ms){return new Promise((resolve,reject)=>{if(signal?.aborted)return reject(Error('Cancelled'));let done=false;const finish=(fn,v)=>{if(done)return;done=true;clearTimeout(timer);signal?.removeEventListener('abort',abort);fn(v);};const abort=()=>finish(reject,Error('Cancelled'));const timer=setTimeout(()=>finish(reject,Error('Section read timed out')),ms);signal?.addEventListener('abort',abort,{once:true});Promise.resolve().then(read).then(v=>finish(resolve,v),e=>finish(reject,e));});}
// Bounded, read-only lookup of the closest downloaded sections, never a network request.
async function search(items,q,origin,{signal,maxSections=16,maxMs=1200,sectionMs=300,onResults=()=>{},now=Date.now}={}){
 const key=S.normalize(q);if(key.length<2||!S.point(origin)||signal?.aborted)return [];
 const start=now(),seen=new Set(),sections=[];for(const item of items||[])for(const c of item.chunks||[]){if(!S.point(c.center))continue;const id=c.sha256||JSON.stringify([item.pack?.id,c.id]);if(seen.has(id))continue;seen.add(id);sections.push({item,c,d:S.dist(origin,c.center)});}
 sections.sort((a,b)=>a.d-b.d);const matches=new Map();
 const rows=()=>[...matches.values()].sort((a,b)=>Number(b.exact)-Number(a.exact)||a.d-b.d||a.name.localeCompare(b.name)).slice(0,8).map(x=>({geometry:{coordinates:x.coord},properties:{name:x.name,street:x.detail,country:'Malaysia'}}));
 for(const {item,c} of sections.slice(0,maxSections)){
  if(signal?.aborted||now()-start>=maxMs)break;
  let data;try{data=await readBounded(()=>item.read(c),signal,Math.max(1,Math.min(sectionMs,maxMs-(now()-start))))}catch{continue}if(signal?.aborted||now()-start>=maxMs)break;
  for(const f of data?.features||[]){if(!f.label||!['road','poi','building','point','rail','station'].includes(f.kind)||!S.normalize(f.label).includes(key))continue;const pts=(f.points||[]).filter(S.point);if(!pts.length)continue;const coord=pts[Math.floor(pts.length/2)],d=S.dist(origin,coord),id=S.normalize(f.label)+'|'+(f.kind==='road'?'road':coord.map(v=>v.toFixed(4)).join(','));const old=matches.get(id);if(!old||d<old.d)matches.set(id,{name:f.label,coord,d,exact:S.normalize(f.label)===key,detail:(f.kind==='road'?'Street · ':'Place · ')+'Downloaded map: '+(item.pack?.name||'Saved area')});}
  if(matches.size&&!signal?.aborted)onResults(rows());await new Promise(r=>setTimeout(r,0));
 }
 return signal?.aborted?[]:rows();
}
return {search};});
