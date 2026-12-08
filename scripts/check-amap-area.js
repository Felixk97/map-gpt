'use strict';
const A=require('../netlify/lib/amap-search');
async function check(key,fetcher=fetch){try{const r=await A.search({kind:'reverse',center:[101.713,3.1579]},key,null,fetcher);return {ok:!!r.adcode,...r,note:'Public Kuala Lumpur sample; verify scope with AMap before using this code for nationwide search.'};}catch{return {ok:false,status:'No verified Malaysian address. Check key, overseas reverse-geocoding permission and quota.'};}}
if(require.main===module)check(process.env.AMAP_API_KEY).then(r=>{console.log(JSON.stringify(r,null,2));process.exitCode=r.ok?0:1;});module.exports={check};
