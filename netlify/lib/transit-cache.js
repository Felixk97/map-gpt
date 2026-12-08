'use strict';
// Warm-process cache only. Partial feeds retry sooner; failed refreshes never reset data age.
function createTransitCache({refresh,clock=()=>Date.now(),fullMs=3600000,partialMs=300000,retryMs=60000,maxStaleMs=86400000}={}){
  const entries=new Map();
  return function load(key){
    let entry=entries.get(key);
    if(!entry){entry={value:null,pending:null,retryAt:0,error:null};entries.set(key,entry);}
    const now=clock(),usable=()=>entry.value&&clock()-entry.value.at<=maxStaleMs;
    const fallback=()=>({...entry.value,stale:true,fail:[...new Set([...(entry.value.fail||[]),'Refresh failed; using older timetable data.'])]});
    if(entry.pending)return entry.pending;
    if(entry.value&&now-entry.value.at<(entry.value.fail?.length?partialMs:fullMs))return Promise.resolve(entry.value);
    if(now<entry.retryAt)return usable()?Promise.resolve(fallback()):Promise.reject(entry.error);
    entry.pending=Promise.resolve().then(()=>refresh(key)).then(value=>{
      entry.value={...value,at:clock(),stale:false};entry.retryAt=0;entry.error=null;return entry.value;
    }).catch(error=>{
      entry.error=error;entry.retryAt=clock()+retryMs;
      if(usable())return fallback();
      entry.value=null;throw error;
    }).finally(()=>{entry.pending=null;});
    return entry.pending;
  };
}
module.exports={createTransitCache};
