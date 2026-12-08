const providerJSON=data=>new Response(JSON.stringify(data),{headers:{'content-type':'application/json'}});
const {test}=require('node:test'),assert=require('node:assert/strict');
const A=require('../netlify/lib/amap-search'), E=require('../assets/explore-batch');
const center=[101.7,3.1],key='a'.repeat(32),city='123456789';
const cases={clinic:'Medical Clinic',veterinary:'Veterinary Hospital',ev:'EV Charging Station',rest:'Highway Service Area',exits:'Motorway Exit'};
for(const [category,label] of Object.entries(cases))test('Additional nearby category: '+category,async()=>{
 const q={kind:'around',category,center,radius:2000},base={name:'Fixture '+label,location:'101.701,3.1',country:'Malaysia',type:'Services;'+label};
 const result=await A.search(q,key,city,async u=>{assert.equal(u.pathname,'/v3/place/around');assert.equal(u.searchParams.get('keywords'),A.nearbyKeywords[category]);assert(!u.searchParams.has('types'));assert.equal(u.searchParams.get('radius'),'2000');return providerJSON({status:1,pois:[base,base,{...base,type:'Services;Petrol station'},{...base,type:undefined},{...base,location:'101.9,3.1'},{...base,country:'Singapore'}]});});
 assert.equal(result.features.length,1);assert.equal(result.features[0].properties.name,base.name);assert(!JSON.stringify(result).includes(key));
});
test('All ten existing nearby categories are accepted; uncertain matches fall back',async()=>{for(const category of Object.keys(E.TAGS))assert(A.valid({kind:'around',category,center,radius:2000}));assert(!A.valid({kind:'around',category:'unknown',center,radius:2000}));assert.equal(A.nearby({status:1,pois:[{name:'Not human clinic',type:'Clinic;Veterinary Hospital',location:'101.701,3.1'}]},{category:'clinic',center,radius:2000}).features.length,0);let fallback=0;const result=await E.search(['ev'],center,{nearbyProvider:async()=>[],fetcher:async(_,o)=>{fallback++;assert.match(o.body,/charging_station/);return {ok:true,json:async()=>({elements:[]})}}});assert.equal(fallback,1);assert.match(result.get('ev').source,/OpenStreetMap/);});
