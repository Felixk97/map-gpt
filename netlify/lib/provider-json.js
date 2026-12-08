'use strict';
// Bound decoded response bytes, not just Content-Length (which may be absent or compressed).
async function readBytes(response,limit,acceptType){
  if(!Number.isSafeInteger(limit)||limit<=0)throw Error('Invalid provider response limit');
  const reader=response.body?.getReader();
  if(!reader)throw Error('Provider response unavailable');
  const chunks=[];let size=0,finished=false;
  try{
    const type=response.headers.get('content-type')?.split(';')[0].trim().toLowerCase();
    if(!response.ok||(acceptType&&!acceptType(type)))throw Error('Invalid provider response');
    const length=response.headers.get('content-length');
    if(length!==null&&(!/^\d+$/.test(length)||Number(length)>limit))throw Error('Oversized provider response');
    while(true){const {done,value}=await reader.read();if(done){finished=true;break;}size+=value.byteLength;if(size>limit)throw Error('Oversized provider response');chunks.push(Buffer.from(value));}
    return Buffer.concat(chunks,size);
  }finally{if(!finished)await reader.cancel().catch(()=>{});reader.releaseLock();}
}
async function readJSON(response,limit,secrets=[]){
  const bytes=await readBytes(response,limit,type=>type==='application/json'||/^application\/[\w.+-]+\+json$/.test(type||''));
  const data=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes));
  const serialized=JSON.stringify(data).toLowerCase();
  if(secrets.some(v=>typeof v==='string'&&v.length>0&&serialized.includes(JSON.stringify(v).slice(1,-1).toLowerCase())))throw Error('Invalid provider response');
  return data;
}
module.exports={readBytes,readJSON};
