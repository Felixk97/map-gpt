'use strict';
const {readJSON}=require('./provider-json');
// Optional per-warm-instance ceiling on external routing attempts (not billing quota).
function createBudget(env,now=Date.now){let day='',used=0;return {take(){const raw=String(env.ROUTING_INSTANCE_DAILY_LIMIT??'').trim();if(raw===''||raw==='0')return true;let limit=Number(raw);if(!/^\d+$/.test(raw)||!Number.isSafeInteger(limit)||limit<=0)return false;let next=new Date(now()).toISOString().slice(0,10);if(next!==day){day=next;used=0;}if(used>=limit)return false;used++;return true;}};}
module.exports={createBudget};
// Opt-in shared ceiling across warm instances via a Redis-compatible REST endpoint.
// Counts attempts, not charges. Fail closed when enabled but unavailable.
function createSharedBudget(env,fetcher=globalThis.fetch,now=Date.now){return {async take(){const flag=String(env.ROUTING_SHARED_BUDGET_ENABLED??'').trim().toLowerCase();if(flag===''||flag==='false')return true;if(flag!=='true')return false;const raw=String(env.ROUTING_SHARED_DAILY_LIMIT??'').trim();const limit=Number(raw);if(!/^\d+$/.test(raw)||!Number.isSafeInteger(limit)||limit<=0||!env.ROUTING_REDIS_REST_URL||!String(env.ROUTING_REDIS_REST_TOKEN??'').trim())return false;try{const url=new URL(env.ROUTING_REDIS_REST_URL);if(url.protocol!=='https:'||url.username||url.password||url.hash||url.search)return false;const key='marauder:routing:'+String(env.ROUTING_BUDGET_NAMESPACE||'default').slice(0,80)+':'+new Date(now()).toISOString().slice(0,10);const script="local n=tonumber(redis.call('GET',KEYS[1]) or '0'); if n>=tonumber(ARGV[1]) then return 0 end; redis.call('INCR',KEYS[1]); redis.call('EXPIRE',KEYS[1],172800); return 1";const r=await fetcher(url.href,{method:'POST',headers:{Authorization:'Bearer '+env.ROUTING_REDIS_REST_TOKEN,'Content-Type':'application/json'},redirect:'error',body:JSON.stringify(['EVAL',script,'1',key,String(limit)]),signal:AbortSignal.timeout(3000)});if(!r.ok)return false;const data=await readJSON(r,16*1024,[env.ROUTING_REDIS_REST_TOKEN]);return !!data&&typeof data==='object'&&!Array.isArray(data)&&!Object.hasOwn(data,'error')&&data.result===1;}catch{return false}}};}
module.exports.createSharedBudget=createSharedBudget;

// Hosted routing is disabled unless an operator explicitly configures protection.
// A confirmed hard provider quota is an operator assertion, not a measured billing cap.
function deploymentProtection(env){
 const hosted=env.NETLIFY==='true'||['production','deploy-preview','branch-deploy'].includes(env.CONTEXT);
 const flag=String(env.ROUTING_SHARED_BUDGET_ENABLED??'').trim().toLowerCase();
 const raw=String(env.ROUTING_SHARED_DAILY_LIMIT??'').trim();
 let endpoint=false;try{const u=new URL(env.ROUTING_REDIS_REST_URL);endpoint=u.protocol==='https:'&&!u.username&&!u.password&&!u.hash&&!u.search;}catch{}
 const shared=flag==='true'&&/^\d+$/.test(raw)&&Number.isSafeInteger(Number(raw))&&Number(raw)>0&&endpoint&&!!String(env.ROUTING_REDIS_REST_TOKEN??'').trim();
 const providerQuota=env.ROUTING_PROVIDER_HARD_QUOTA_CONFIRMED==='true';
 const allowed=(!hosted||shared||providerQuota)&&(flag===''||flag==='false'||shared);
 return {hosted,shared,providerQuota,allowed};
}
module.exports.deploymentProtection=deploymentProtection;
