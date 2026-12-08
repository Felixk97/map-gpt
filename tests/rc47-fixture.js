function detourFixture(R,V,A){
 const grid=Array.from({length:108},(_,i)=>({id:String(i),center:[101.5+(i%12)*.027,3+Math.floor(i/12)*.027],size:3100}));
 const from=grid[0].center,to=grid.at(-1).center,first=R.selectSections(grid,from,to,V),alternatives=R.alternativeSections(grid,from,to,V,first),allowed=new Set(alternatives[0].chunks.map(c=>+c.id));
 const via=alternatives[0].chunks.find(c=>!first.chunks.includes(c));
 function path(a,b){const queue=[[a]],seen=new Set([a]);while(queue.length){const p=queue.shift(),i=p.at(-1);if(i===b)return p;for(const n of [i-12,i+12,...(i%12?[i-1]:[]),...(i%12!==11?[i+1]:[])])if(allowed.has(n)&&!seen.has(n)){seen.add(n);queue.push([...p,n]);}}throw Error('No fixture path');}
 const chain=[...path(0,+via.id),...path(+via.id,107).slice(1)],elements=grid.map((c,i)=>[{type:'node',id:10000+i,lon:c.center[0],lat:c.center[1],tags:{amenity:'clinic',name:i===0?'Start clinic':i===107?'End clinic':'Place '+i}}]);
 for(let j=0;j<chain.length-1;j++){const u=chain[j],v=chain[j+1],a=grid[u].center,b=grid[v].center,m=a.map((x,k)=>(x+b[k])/2),shared=1000+Math.min(u,v)*108+Math.max(u,v);for(const [i,ids,pts] of [[u,[u+1,shared],[a,m]],[v,[shared,v+1],[m,b]]])elements[i].push({type:'way',id:20000+j*2+(i===v?1:0),nodes:ids,tags:{highway:'residential'},geometry:pts.map(([lon,lat])=>({lon,lat}))});}
 const areas=grid.map((c,i)=>A.normalize({mapDetailVersion:2,elements:elements[i]},c.center,c.size,c.id));return {grid,areas,from,to,first,alternatives,via};
}
if(typeof module==='object')module.exports=detourFixture;
