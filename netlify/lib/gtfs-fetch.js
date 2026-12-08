'use strict';
const {readGTFS}=require('./gtfs-zip');
// Share only in-flight downloads within one warm function process. Do not retain raw feeds.
function createFeedLoader({fetcher=(...args)=>fetch(...args),decode=readGTFS,concurrency=2,maxPending=12}={}){
  if(!Number.isInteger(concurrency)||concurrency<1||!Number.isInteger(maxPending)||maxPending<concurrency)throw new RangeError('Invalid feed loader limits');
  const pending=new Map(),queue=[];let active=0;
  function pump(){
    while(active<concurrency&&queue.length){
      const job=queue.shift();active++;
      Promise.resolve().then(async()=>{
        const response=await fetcher(job.url,{redirect:'error',signal:AbortSignal.timeout(15000)});
        return decode(response);
      }).then(job.resolve,job.reject).finally(()=>{active--;pump();});
    }
  }
  function load(url){
    if(pending.has(url))return pending.get(url);
    if(pending.size>=maxPending)return Promise.reject(Error('Transit feed queue busy; retry later.'));
    const promise=new Promise((resolve,reject)=>{queue.push({url,resolve,reject});}).finally(()=>pending.delete(url));
    pending.set(url,promise);pump();return promise;
  }
  return load;
}
module.exports={createFeedLoader,loadFeed:createFeedLoader()};
