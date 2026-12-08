'use strict';
// Private loopback preview bridge. No credentials in arguments, response or logs.
const A=require('../netlify/lib/amap');
const point=p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite)&&p[0]>=99&&p[0]<=120&&p[1]>=0&&p[1]<=8;
function valid(q){return q?.mode==='drive'&&point(q.from)&&point(q.to)&&typeof q.avoid==='boolean'&&(!q.excludes||Array.isArray(q.excludes)&&q.excludes.length===0)&&!q.trafficCheck;}
async function route(q,key,fetcher=fetch){if(!valid(q)||!/^[a-f0-9]{32}$/i.test(key||''))return {status:400,body:{error:'Unsupported local AMap request'}};try{return {status:200,body:await A.directions(q,key,fetcher)};}catch{return {status:502,body:{error:'Local AMap route unavailable'}};}}
if(require.main===module){let raw='';process.stdin.setEncoding('utf8');process.stdin.on('data',c=>{raw+=c;if(raw.length>4096)process.exit(2);});process.stdin.on('end',async()=>{try{console.log(JSON.stringify(await route(JSON.parse(raw),process.env.AMAP_API_KEY)));}catch{console.log(JSON.stringify({status:400,body:{error:'Invalid local request'}}));}});}
module.exports={valid,route};
