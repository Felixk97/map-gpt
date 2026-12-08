'use strict';
const {loadFeed}=require('../lib/gtfs-fetch');
const {createTransitCache}=require('../lib/transit-cache');
const {FEEDS,railOverlay}=require('./rail')._test;
const headers={'Content-Type':'application/json','Cache-Control':'public,max-age=1800'};
const noStore={...headers,'Cache-Control':'no-store'};
const serialized=new WeakMap();
const load=createTransitCache({clock:()=>Date.now(),refresh:async()=>{
  const good={},fail=[],meta={};
  await Promise.all(['rapid','ktmb'].map(async id=>{
    try{good[id]=await loadFeed(FEEDS[id]);meta[id]={source:'official API',updated:new Date().toISOString()};}
    catch(e){fail.push(id+': '+e.message);}
  }));
  const x=railOverlay(good);
  if(!x.lines.length)throw Error('No official rail shapes or stop sequences. '+fail.join('; '));
  return {body:JSON.stringify({...x,meta}),fail};
}});
exports.handler=async e=>{
  if(e.httpMethod!=='GET')return {statusCode:405,headers:{...noStore,Allow:'GET'},body:JSON.stringify({error:'GET required'})};
  try{
    const result=await load('rail');
    let body=serialized.get(result);
    if(!body){body=JSON.stringify({...JSON.parse(result.body),fail:result.fail,stale:result.stale,updated:new Date(result.at).toISOString()});serialized.set(result,body);}
    return {statusCode:200,headers:result.stale||result.fail.length?noStore:headers,body};
  }catch(e){return {statusCode:503,headers:noStore,body:JSON.stringify({error:e.message})};}
};
