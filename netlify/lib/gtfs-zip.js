'use strict';
const {inflateRawSync,crc32}=require('node:zlib');
const {readBytes}=require('./provider-json');
const LIMITS=Object.freeze({download:32*1024*1024,member:150000000,total:180*1024*1024,entries:2048});
const wanted=new Set(['stops.txt','routes.txt','trips.txt','stop_times.txt','shapes.txt','transfers.txt','calendar.txt','calendar_dates.txt','frequencies.txt','fare_attributes.txt','fare_rules.txt','pathways.txt','levels.txt']);
const invalid=()=>{throw Error('Invalid GTFS ZIP');};
function unzip(buf,limits=LIMITS){
  if(!Buffer.isBuffer(buf)||buf.length<22||buf.length>limits.download)invalid();
  let end=-1;
  for(let i=buf.length-22;i>=Math.max(0,buf.length-65557);i--){if(buf.readUInt32LE(i)===0x06054b50&&i+22+buf.readUInt16LE(i+20)===buf.length){end=i;break;}}
  if(end<0||buf.readUInt16LE(end+4)||buf.readUInt16LE(end+6))invalid();
  const n=buf.readUInt16LE(end+10),directory=buf.readUInt32LE(end+16),directorySize=buf.readUInt32LE(end+12);
  if(n!==buf.readUInt16LE(end+8)||n>limits.entries||directory+directorySize!==end)invalid();
  let p=directory,total=0;const selected=[],names=new Set();
  for(let i=0;i<n;i++){
    if(p+46>end||buf.readUInt32LE(p)!==0x02014b50)invalid();
    const flags=buf.readUInt16LE(p+8),method=buf.readUInt16LE(p+10),checksum=buf.readUInt32LE(p+16),size=buf.readUInt32LE(p+20),rawSize=buf.readUInt32LE(p+24),nl=buf.readUInt16LE(p+28),xl=buf.readUInt16LE(p+30),cl=buf.readUInt16LE(p+32),disk=buf.readUInt16LE(p+34),offset=buf.readUInt32LE(p+42);
    const next=p+46+nl+xl+cl;
    if(next>end||disk)invalid();
    const fullName=buf.subarray(p+46,p+46+nl),name=fullName.toString().split('/').pop();p=next;
    if(!wanted.has(name))continue;
    if(names.has(name)||flags&0x2041||![0,8].includes(method)||offset+30>directory||buf.readUInt32LE(offset)!==0x04034b50)invalid();
    const localNameLength=buf.readUInt16LE(offset+26),localExtra=buf.readUInt16LE(offset+28),start=offset+30+localNameLength+localExtra;
    if(start+size>directory||buf.readUInt16LE(offset+6)!==flags||buf.readUInt16LE(offset+8)!==method||!fullName.equals(buf.subarray(offset+30,offset+30+localNameLength)))invalid();
    if(!(flags&8)&&(buf.readUInt32LE(offset+14)!==checksum||buf.readUInt32LE(offset+18)!==size||buf.readUInt32LE(offset+22)!==rawSize))invalid();
    if(rawSize>limits.member||total+rawSize>limits.total||(method===0&&size!==rawSize))throw Error('GTFS expansion limit exceeded');
    total+=rawSize;names.add(name);selected.push({name,start,size,rawSize,method,checksum});
  }
  if(p!==end)invalid();
  // Validate the complete directory and total declared expansion before inflating any selected member.
  const out={};
  for(const item of selected){const bytes=buf.subarray(item.start,item.start+item.size);const decoded=item.method===0?bytes:inflateRawSync(bytes,{maxOutputLength:Math.max(1,item.rawSize)});if(decoded.length!==item.rawSize||crc32(decoded)!==item.checksum)invalid();out[item.name]=new TextDecoder('utf-8',{fatal:true}).decode(decoded);}
  return out;
}
async function readGTFS(response){return unzip(await readBytes(response,LIMITS.download));}
module.exports={unzip,readGTFS,LIMITS};
