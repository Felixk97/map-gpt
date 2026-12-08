/* Prefer the pinned, locally installed ESM bundle. CDN is a fallback, never a downgrade. */
(function(root){'use strict';
const version='6.4.1',base='https://unpkg.com/maplibre-gl@'+version+'/dist/',local='./assets/vendor/maplibre/';
function create(target,importer,timeout=12000,{localBase=null,online=()=>true,stylesheet=()=>Promise.resolve()}={}){
 let pending=null,activeBase=base;
 return {version,get css(){return activeBase+'maplibre-gl.css'},load(){
  if(typeof target.maplibregl?.Map==='function')return Promise.resolve(target.maplibregl);if(pending)return pending;
  async function attempt(path,isLocal){let timer,expired=false;try{
   const result=await Promise.race([Promise.resolve().then(async()=>{const engine=await importer(path+'maplibre-gl.mjs');if(expired)throw Error('Map engine loading timed out');if(typeof engine?.Map!=='function'||typeof engine.NavigationControl!=='function'||(isLocal&&typeof engine.setWorkerUrl!=='function'))throw Error('Map engine unavailable');await stylesheet(path+'maplibre-gl.css');return engine;}),new Promise((_,reject)=>{timer=setTimeout(()=>{expired=true;reject(Error('Map engine loading timed out'));},timeout)})]);
   if(expired)throw Error('Map engine loading timed out');if(isLocal)result.setWorkerUrl(path+'maplibre-gl-worker.mjs');activeBase=path;target.maplibregl=result;return result;
  }finally{clearTimeout(timer);}}
  pending=(async()=>{if(localBase){try{return await attempt(localBase,true);}catch(e){if(!online())throw e;}}return attempt(base,false);})().finally(()=>{pending=null;});return pending;
 }};
}
function cssLoader(doc){return href=>new Promise((resolve,reject)=>{const link=doc.createElement('link');link.rel='stylesheet';link.href=href;link.dataset.mapEngine='true';let timer;const done=ok=>{clearTimeout(timer);link.onload=link.onerror=null;if(!ok){link.remove();reject(Error('Map engine stylesheet unavailable'));}else resolve();};link.onload=()=>done(true);link.onerror=()=>done(false);timer=setTimeout(()=>done(false),8000);doc.head.append(link);});}
if(typeof module==='object'&&module.exports)module.exports={create,version};else root.MapEngine=create(root,url=>import(url),12000,{localBase:new URL(local,root.location.href).href,online:()=>root.navigator.onLine!==false,stylesheet:cssLoader(root.document)});
})(typeof window!=='undefined'?window:globalThis);
