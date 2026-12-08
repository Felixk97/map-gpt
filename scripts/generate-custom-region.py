#!/usr/bin/env python3
"""Publisher tool: build bounded, resumable section packages from a local OSM PBF.
Does not download a source file or deploy to GitHub/Netlify.
"""
import argparse, hashlib, importlib.util, json, math, pathlib, re, subprocess, tempfile
APP=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('extract', APP/'scripts/extract-region.py')
extract=importlib.util.module_from_spec(spec);spec.loader.exec_module(extract)
VALIDATE=r'''const fs=require('node:fs'),A=require(process.argv[1]);const [file,lon,lat,size,detail]=process.argv.slice(2);try{const b=fs.readFileSync(file);if(b.length>A.MAX_BYTES)throw Error('Section exceeds 8 MB');A.checkSize([+lon,+lat],+size,detail);const a=A.normalize(JSON.parse(b),[+lon,+lat],+size,'Map section');if(!A.valid(a))throw Error('Normalized map failed validation');}catch(e){console.error(e.message);process.exit(1);}'''

def selection(lon,lat,km,detail):
    if not all(map(math.isfinite,[lon,lat,km])) or not (99<=lon<=120 and 0<=lat<=8 and .5<=km<=100):raise ValueError('Choose a centre in the Malaysia source region and width 0.5–100 km.')
    size=round(km*1000);bbox=extract.bounds([lon,lat],size);step={'detail':2000,'streets':4000,'regional':12000}[detail]
    centers=extract.grid(bbox,step)
    # The actual section footprints extend beyond the requested square.
    boxes=[extract.bounds(c,step) for c in centers]
    buffer=[min(b[0] for b in boxes)-.01,min(b[1] for b in boxes)-.01,max(b[2] for b in boxes)+.01,max(b[3] for b in boxes)+.01]
    return bbox,step,centers,buffer

def children(center,size):
    child=max(500,math.ceil(size*.55));lon,lat=center
    if child>=size:raise ValueError('Minimum section size reached.')
    dy=size/4/111195;dx=dy/math.cos(math.radians(lat));return [([lon+x*dx,lat+y*dy],child) for y in (-1,1) for x in (-1,1)]

def validate(file,c,size,detail):
    r=subprocess.run(['node','-e',VALIDATE,str(APP/'assets/offline-area.js'),str(file),str(c[0]),str(c[1]),str(size),detail],capture_output=True,text=True)
    if r.returncode==0:return None
    msg=r.stderr.strip()
    if any(x in msg for x in ('Area data incomplete or too large','Area too detailed','Section exceeds 8 MB')):return msg
    raise RuntimeError(f'{file.name}: {msg}')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=pathlib.Path,default=pathlib.Path.home()/'Downloads/malaysia-singapore-brunei-latest.osm.pbf');p.add_argument('--center',required=True,nargs=2,type=float,metavar=('LAT','LON'));p.add_argument('--width-km',required=True,type=float);p.add_argument('--id',required=True);p.add_argument('--name',required=True);p.add_argument('--detail',choices=['streets','regional','detail'],default='streets');p.add_argument('--plan-only',action='store_true');a=p.parse_args()
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,63}',a.id) or not a.name.strip() or len(a.name)>75:p.error('Use a safe package ID and name up to 75 characters.')
    lat,lon=a.center;box,step,centers,buffer=selection(lon,lat,a.width_km,a.detail)
    print(f'Selected {a.width_km:g} km square; {len(centers)} initial sections of {step} m. Dense sections may subdivide.',flush=True)
    if a.plan_only:return
    src=a.source.expanduser().resolve()
    if not src.is_file() or not src.stat().st_size:p.error('Existing OSM PBF not found. Supply --source; no new download started.')
    date=subprocess.check_output(['osmium','fileinfo','-g','header.option.osmosis_replication_timestamp',str(src)],text=True).strip()[:10]
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}',date):p.error('Source snapshot date unavailable.')
    st=src.stat();fingerprint=hashlib.sha256(json.dumps([str(src),st.st_size,st.st_mtime_ns,date,box,a.detail,a.id,a.name]).encode()).hexdigest()[:20]
    work=APP/'.custom-region-build'/fingerprint;out=work/'sections';out.mkdir(parents=True,exist_ok=True);region=work/'region.osm.pbf'
    if not region.exists():
        tmp=work/'region.tmp.osm.pbf';subprocess.run(['osmium','extract','-b',','.join(map(str,buffer)),'-s','complete_ways','-o',str(tmp),'--overwrite',str(src)],check=True);subprocess.run(['osmium','fileinfo',str(tmp)],check=True,stdout=subprocess.DEVNULL);tmp.replace(region)
    chunks=[];total=attempts=0
    with tempfile.TemporaryDirectory(dir=work) as t:
        xml=pathlib.Path(t)/'section.osm'
        def visit(c,size,ident):
            nonlocal total,attempts
            attempts+=1
            if attempts>4000:raise RuntimeError('Too many extraction attempts. Reduce area or detail.')
            print(f'Checking {ident}: {size} m | accepted {len(chunks)}',flush=True)
            file=out/(ident+'.json');empty=out/(ident+'.empty');split=out/(ident+'.split')
            def subdivide():
                for i,(cc,ss) in enumerate(children(c,size),1):visit(cc,ss,f'{ident}-{i}')
            if empty.exists():return
            if split.exists():subdivide();return
            if not file.exists():
                subprocess.run(['osmium','extract','-b',','.join(map(str,extract.bounds(c,size))),'-s','complete_ways','-o',str(xml),'--overwrite',str(region)],check=True,stdout=subprocess.DEVNULL)
                data=extract.convert(xml,a.detail)
                if not any(x['type']=='way' and 'highway' in x['tags'] for x in data['elements']):empty.touch();return
                tmp=file.with_suffix('.tmp');tmp.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf-8');tmp.replace(file)
            reason=validate(file,c,size,a.detail)
            if reason:
                if size<=500:raise RuntimeError(f'{ident}: {reason} at minimum width; catalog unchanged.')
                split.touch();file.unlink();subdivide();return
            total+=file.stat().st_size;chunks.append({'id':ident,'name':f'{a.name} · {ident}'[:100],'center':c,'size':size,'detail':a.detail,'file':file.name})
            if len(chunks)>2000 or total>1500000000:raise RuntimeError('Package limit exceeded; reduce area or detail. Catalog unchanged.')
        for i,c in enumerate(centers,1):visit(c,step,f'section-{i:04}')
    if not chunks:raise RuntimeError('No road-bearing sections; catalog unchanged.')
    plan={'id':a.id,'name':a.name,'sourceDate':date,'chunks':chunks};f=out/'plan.json';tmp=f.with_suffix('.tmp');tmp.write_text(json.dumps(plan,ensure_ascii=False,indent=2));tmp.replace(f)
    subprocess.run(['node',str(APP/'scripts/build-region-pack.js'),str(f)],cwd=APP,check=True);subprocess.run(['node',str(APP/'scripts/stage-public.js')],cwd=APP,check=True);subprocess.run(['node',str(APP/'scripts/verify-public.js')],cwd=APP,check=True)
    print(f'Published local package: {len(chunks)} sections, {total/1000000:.1f} MB. Check coverage in the custom download interface.',flush=True)
if __name__=='__main__':main()
