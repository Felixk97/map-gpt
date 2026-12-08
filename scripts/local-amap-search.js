'use strict';
const A=require('../netlify/lib/amap-search');
async function run(q,key,city,fetcher=fetch){if(!A.valid(q))return {status:400,body:{error:'Invalid AMap search'}};try{return {status:200,body:await A.search(q,key,city,fetcher)};}catch{return {status:502,body:{error:'AMap search unavailable'}};}}
if(require.main===module){let raw='';process.stdin.setEncoding('utf8');process.stdin.on('data',c=>{raw+=c;if(raw.length>4096)process.exit(2);});process.stdin.on('end',async()=>{try{console.log(JSON.stringify(await run(JSON.parse(raw),process.env.AMAP_API_KEY,process.env.AMAP_SEARCH_CITY)));}catch{console.log(JSON.stringify({status:400,body:{error:'Invalid search request'}}));}});}
module.exports={run};
