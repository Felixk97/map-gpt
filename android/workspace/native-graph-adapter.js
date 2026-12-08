/* Experimental offline graph adapter. No SDK data, network or production route switching. */
(function(root,factory){const node=typeof module==='object'&&module.exports;const api=factory(node?require('../../assets/offline-area'):root.OfflineArea,node?require('../../assets/regional-route'):root.RegionalRoute,node?require('../../assets/smart-tools'):root.SmartTools);if(node)module.exports=api;else root.NativeGraphAdapter=api})(globalThis,(A,R,S)=>{'use strict';
function prepare(areas,from,to,prefs={},limits={}) {
  R.budget(areas); const policy=R.policy(prefs);
  if(!S.point(from)||!S.point(to)||!areas.some(a=>A.inside(from,a.box))||!areas.some(a=>A.inside(to,a.box)))throw Error('Endpoints outside saved coverage');
  const {nodes,edges}=areas.length===1?A.pedestrianGraph(areas[0],'drive',policy):A.regionGraph(areas,'drive',policy);
  if(nodes.size>(limits.nodes??200000))throw Error('Native graph node limit');
  const ids=[...nodes.keys()], index=new Map(ids.map((id,i)=>[id,i]));
  const local=policy.motorway?new Set(areas.flatMap(a=>a.features.filter(f=>f.kind==='road'&&!/^motorway/.test(f.subtype)&&f.profiles?.drive&&!f.restriction).flatMap(f=>f.nodes||[]))):null;
  function nearest(p){let id=null,gap=Infinity;for(const [key,coord] of nodes){if(local&&!local.has(key))continue;const d=S.dist(p,coord);if(d<gap){gap=d;id=key;}}if(id===null||gap>35)throw Error('No mapped node within 35 m');return {id:index.get(id),gap};}
  const start=nearest(from),end=nearest(to);if(start.id===end.id)throw Error('Same mapped node');
  const rules=new Map(),seen=new Set();
  for(const a of areas)for(const r of a.turnRules){if(!r||!['from','to','via'].every(k=>typeof r[k]==='string'&&/^\d+$/.test(r[k]))||!['no_left_turn','no_right_turn','no_straight_on','no_u_turn','only_left_turn','only_right_turn','only_straight_on'].includes(r.type))throw Error('Invalid turn data');const sig=[r.via,r.from,r.to,r.type].join('|');if(seen.has(sig))continue;seen.add(sig);if(!rules.has(r.via))rules.set(r.via,[]);rules.get(r.via).push(r);}
  const out=[],incoming=new Map(),outgoing=new Map();
  for(const [u,es] of edges)for(const e of es){if(out.length>=(limits.edges??500000))throw Error('Native edge limit');const edge={id:out.length,from:index.get(u),to:index.get(e.v),metres:e.m,way:e.way};if(!Number.isInteger(edge.from)||!Number.isInteger(edge.to)||!Number.isFinite(edge.metres)||edge.metres<=0||edge.metres>1000000)throw Error('Invalid edge');out.push(edge);if(!incoming.has(edge.to))incoming.set(edge.to,[]);incoming.get(edge.to).push(edge);if(!outgoing.has(edge.from))outgoing.set(edge.from,[]);outgoing.get(edge.from).push(edge);}
  const forbidden=[];let examined=0;
  for(const [v,ins] of incoming){const rr=rules.get(ids[v])||[];for(const a of ins)for(const b of outgoing.get(v)||[]){if(++examined>2000000)throw Error('Native turn expansion limit');if(a.from===b.to||rr.length&&(!a.way||!b.way)||rr.some(r=>r.from===a.way&&(r.type.startsWith('only_')?b.way!==r.to:r.type==='no_u_turn'&&r.from===r.to?b.to===a.from:b.way===r.to))){if(forbidden.length>=(limits.turns??500000))throw Error('Native restriction limit');forbidden.push([a.id,b.id]);}}}
  // The shared graph is already filtered for this exact policy. Never reuse it for another policy.
  return {policy,start,end,coords:ids.map(id=>nodes.get(id)),edges:out,forbidden};
}
function encode(g){return [ [g.coords.length,g.edges.length,g.forbidden.length,g.start.id,g.end.id].join(' '),...g.edges.map(e=>[e.id,e.from,e.to,e.metres].join(' ')),...g.forbidden.map(t=>t.join(' '))].join('\n')+'\n';}
function comparison(areas,from,to,prefs,route){
  // Keep this additional diagnostic small; never delay the primary result for a large graph.
  if(areas.reduce((n,a)=>n+a.features.reduce((m,f)=>m+f.points.length,0),0)>20000)return null;
  const g=prepare(areas,from,to,prefs,{nodes:20000,edges:40000,turns:40000});if(g.coords.length>20000||g.edges.length>40000||g.forbidden.length>40000)return null;
  const payload=encode(g);if(payload.length>1000000)return null;
  const lookup=new Map();for(let i=0;i<g.coords.length;i++){const key=g.coords[i].join(',');lookup.set(key,lookup.has(key)?-1:i);}
  const expected=route.points.map(p=>lookup.get(p.join(','))??-1);
  const counts=new Map();for(const e of g.edges){const k=e.from+':'+e.to;counts.set(k,(counts.get(k)||0)+1);}
  const unique=expected.every(i=>i>=0)&&expected.slice(1).every((v,i)=>counts.get(expected[i]+':'+v)===1);
  return {payload,distance:route.distance,expected:unique?expected:null};
}
return {prepare,encode,comparison};});
