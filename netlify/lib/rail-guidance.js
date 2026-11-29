'use strict';
function stationKey(stop, stops) {return stop.parent_station && stops.has(stop.parent_station) ? stop.parent_station : stop.stop_id;}

function buildRailIndex(tables) {
 const stops=new Map(tables.stops.filter(s=>s.stop_id).map(s=>[s.stop_id,s]));
 const routes=new Map(tables.routes.map(r=>[r.route_id,r]));
 const trips=new Map(tables.trips.map(t=>[t.trip_id,t]));
 const times=new Map();
 for(const t of tables.stop_times){if(!trips.has(t.trip_id)||!stops.has(t.stop_id)||!String(t.stop_sequence??'').trim()||!Number.isFinite(Number(t.stop_sequence)))continue;if(!times.has(t.trip_id))times.set(t.trip_id,[]);times.get(t.trip_id).push(t);}
 const byStation=new Map();
 for(const [tripId,sequence] of times){sequence.sort((a,b)=>Number(a.stop_sequence)-Number(b.stop_sequence));for(let i=0;i<sequence.length-1;i++){const t=sequence[i],s=stops.get(t.stop_id);if(!['','0'].includes(t.pickup_type||''))continue;const key=stationKey(s,stops);if(!byStation.has(key))byStation.set(key,[]);byStation.get(key).push({tripId,sequence,i});}}
 return {stops,routes,trips,byStation};
}

function railGuidance(index,stationId,destinationId){
 const {stops,routes,trips,byStation}=index;const start=stops.get(stationId),end=destinationId?stops.get(destinationId):null;
 if(!start||(destinationId&&!end))return null;
 const startKey=stationKey(start,stops),endKey=end?stationKey(end,stops):null;
 const name=id=>stops.get(id)?.stop_name||id;
 const grouped=new Map();
 if(startKey!==endKey)for(const {tripId,sequence,i} of byStation.get(startKey)||[]){
 const t=sequence[i],trip=trips.get(tripId),route=routes.get(trip.route_id)||{};
 const next=sequence[i+1],terminal=sequence[sequence.length-1];
 const direction=t.stop_headsign?.trim()||trip.trip_headsign?.trim()||name(stationKey(stops.get(terminal.stop_id),stops));
 let j=-1;if(endKey){j=sequence.findIndex((row,k)=>k>i&&stationKey(stops.get(row.stop_id),stops)===endKey&&['','0'].includes(row.drop_off_type||''));if(j<0)continue;}
 const platform=stops.get(t.stop_id)?.platform_code?.trim()||null;
 const arrivalPlatform=j>=0?stops.get(sequence[j].stop_id)?.platform_code?.trim()||null:null;
 const line=route.route_long_name?.trim()||route.route_short_name?.trim()||'Rail service';
 const item={line,direction,platform,arrivalPlatform,nextStation:name(stationKey(stops.get(next.stop_id),stops)),stops:j>=0?j-i:null};
 const key=JSON.stringify([trip.route_id,line,direction,platform,arrivalPlatform,item.nextStation,item.stops]);grouped.set(key,item);
 }
 const all=[...grouped.values()].sort((a,b)=>(a.stops??0)-(b.stops??0)||a.line.localeCompare(b.line)||a.direction.localeCompare(b.direction));
 return {station:name(startKey),destination:endKey?name(endKey):null,directions:all.slice(0,30),total:all.length,source:'official GTFS static',scheduleOnly:true};
}
module.exports={stationKey,buildRailIndex,railGuidance};
