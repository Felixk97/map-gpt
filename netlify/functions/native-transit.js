'use strict';
const rail=require('./rail');
const offline=require('../../assets/offline-journey');
const reply=(statusCode,data)=>({statusCode,headers:{'Content-Type':'application/json','Cache-Control':'no-store'},body:JSON.stringify(data)});
// Use the same official-feed timetable planner as the website. No live positions or street route implied.
function convert(body){
 const options=[];
 for(const item of (Array.isArray(body.options)?body.options:[]).slice(0,3)){
  try{
   if(!['rail','bus','mixed'].includes(item.option)||!Array.isArray(item.legs)||item.legs.length>80||!Number.isFinite(item.minutes)||item.minutes<0)continue;
   const journey=offline.snapshot(item);
   if(!journey.legs.some(l=>l.kind==='rail'||l.kind==='bus'))continue;
   for(const leg of journey.legs)if(leg.kind==='walk'||leg.kind==='transfer')leg.walkingSteps=['Estimated connection only; follow pedestrian paths and station signs. No mapped turn-by-turn walking route.'];
   options.push({option:item.option,minutes:item.minutes,estimated:!!item.frequencyEstimated,root:{version:1,kind:'marauder-transit-journey',journey}});
  }catch{}
 }
 return {options,stale:body.stale===true,updated:typeof body.updated==='string'?body.updated:null,partial:Array.isArray(body.fail)&&body.fail.length>0,source:'Published GTFS timetable; not real-time. Walking links are estimates.'};
}
const {coordinates,departure}=require('../lib/transit-request');
exports.handler=async event=>{
 if(event.httpMethod!=='GET')return reply(405,{error:'GET required'});
 const q=event.queryStringParameters||{};
 const a=coordinates(q.from),b=coordinates(q.to);if(!a||!b||a.every((x,i)=>x===b[i]))return reply(400,{error:'Invalid or identical coordinates'});
 if(q.depart!==undefined&&!departure(q.depart))return reply(400,{error:'Invalid departure'});
 const result=await rail.handler({httpMethod:'GET',queryStringParameters:{from:q.from,to:q.to,depart:q.depart}});
 if(result.statusCode!==200)return reply(result.statusCode,{error:'Published timetable route unavailable. Try the offline reference planner.'});
 try{const out=convert(JSON.parse(result.body));return out.options.length?reply(200,out):reply(422,{error:'No supported journey'});}catch{return reply(502,{error:'Timetable conversion unavailable'});}
};
exports._test={convert,coordinates,departure};
