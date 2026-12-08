/* Distance-aligned route snapshot. Unmatched geometry stays unknown. */
(function(root){const unknown='#8494a4',colors={low:'#16b487',moderate:'#e9a52d',heavy:'#e25555',severe:'#9e264a'};
function bands(route,idx){if(!idx?.total||idx.coords.length<2)return [];let ann=(route?.legs||[]).flatMap(l=>l.annotation?.congestion||[]),n=idx.coords.length-1;if(route?.provider!=='Mapbox'||ann.length!==n)return [{start:0,end:100,color:unknown}];let out=[];for(let i=0;i<n;i++){let a=idx.offsets[i]/idx.total*100,b=idx.offsets[i+1]/idx.total*100,c=colors[ann[i]]||unknown;if(b<=a)continue;if(out.at(-1)?.color===c)out.at(-1).end=b;else out.push({start:a,end:b,color:c})}return out;}
const api={bands,unknown};if(typeof module!=='undefined')module.exports=api;else root.TrafficProgress=api;})(globalThis);
