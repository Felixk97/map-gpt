#!/usr/bin/env python3
"""Prepare a bounded Copernicus GLO-30 surface elevation dataset for local publishing.
No network access in plan mode. No existing published maps are modified.
"""
import argparse, hashlib, importlib.util, json, math, pathlib, shutil, subprocess, tempfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE='https://copernicus-dem-30m.s3.amazonaws.com/'
ATTR='Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved'
LICENSE='https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf'
MAX_BYTES=150_000_000

def plan(bbox,limit=4):
    w,s,e,n=bbox
    if not all(math.isfinite(v) for v in bbox) or not 99<=w<e<=120 or not 0<=s<n<=8:raise ValueError('Choose a valid west south east north rectangle inside the supported Malaysia envelope')
    if not 1<=limit<=64:raise ValueError('Tile limit must be 1–64')
    # Publisher rounds to half-degree blocks; include the neighbouring tile at an exact integer boundary.
    w,s,e,n=math.floor(w*2)/2,math.floor(s*2)/2,math.ceil(e*2)/2,math.ceil(n*2)/2
    tiles=[]
    for y in range(math.floor(s),math.floor(n)+1):
        for x in range(math.floor(w),math.floor(e)+1):
            name=f'Copernicus_DSM_COG_10_N{y:02d}_00_E{x:03d}_00_DEM'
            tiles.append({'name':name+'.tif','url':BASE+name+'/'+name+'.tif','lon':x,'lat':y})
    if len(tiles)>limit:raise ValueError(f'{len(tiles)} tiles required; limit is {limit}. Choose a smaller area or explicitly increase --max-tiles.')
    return tiles

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()

def validate(path,tile):
    import rasterio
    if not 0<path.stat().st_size<=MAX_BYTES:raise ValueError('Invalid elevation file size')
    with rasterio.open(path) as ds:
        if ds.driver!='GTiff' or ds.crs is None or ds.crs.to_epsg()!=4326 or ds.count!=1:raise ValueError('Unexpected elevation raster format or CRS')
        b=ds.bounds;x,y=tile['lon'],tile['lat']
        if not (abs(b.left-x)<.002 and abs(b.bottom-y)<.002 and abs(b.right-x-1)<.002 and abs(b.top-y-1)<.002):raise ValueError('Raster does not match expected geographic tile')
        if not (1000<=ds.width<=4000 and 1000<=ds.height<=4000):raise ValueError('Unexpected raster dimensions')
        ds.read(1,window=((0,1),(0,1)))

def acquire(tile,cache,runner=subprocess.run):
    cache.mkdir(parents=True,exist_ok=True);target=cache/tile['name'];meta=target.with_suffix('.sha256')
    if target.is_file() and meta.is_file() and sha(target)==meta.read_text().strip():
        validate(target,tile);return target
    if shutil.disk_usage(cache).free<MAX_BYTES*2:raise ValueError('Insufficient free disk space for elevation download')
    with tempfile.TemporaryDirectory(dir=cache) as d:
        tmp=pathlib.Path(d)/tile['name']
        runner(['curl','--fail','--location','--proto','=https','--proto-redir','=https','--connect-timeout','15','--max-time','180','--max-filesize',str(MAX_BYTES),'--retry','1','--output',str(tmp),tile['url']],check=True,timeout=400)
        validate(tmp,tile);checksum=sha(tmp);tmp.replace(target)
        note=pathlib.Path(d)/'digest';note.write_text(checksum+'\n');note.replace(meta)
    return target

def prepare(bbox,out,cache,limit=4,intervals=511):
    tiles=plan(bbox,limit)
    if out.exists():raise ValueError('Output already exists; choose a new staging directory')
    if not (10<=intervals<=511 or intervals in (1022,2044)):raise ValueError('Intervals must be 10–511, 1022 or 2044')
    import rasterio, numpy # fail before attempting downloads if dependencies absent
    out.parent.mkdir(parents=True,exist_ok=True)
    paths=[acquire(t,cache) for t in tiles]
    spec=importlib.util.spec_from_file_location('dem',ROOT/'scripts/import-dem-geotiff.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    with tempfile.TemporaryDirectory(dir=out.parent) as d:
        stage=pathlib.Path(d)/'prepared';count=m.convert(paths,stage,bbox,ATTR,intervals)
        if count==0:raise ValueError('No valid elevation samples')
        manifest={'source':'Copernicus GLO-30 digital surface model (not bare-earth DTM)','attribution':ATTR,'license':LICENSE,'bbox':list(bbox),'intervals':intervals,'blocks':count,'gridFiles':count,'sampleSpacingDegrees':.5/intervals,'tiles':[dict(t,sha256=sha(p),bytes=p.stat().st_size) for t,p in zip(tiles,paths)]}
        (stage/'source-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');stage.rename(out)
    return count

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--bbox',type=float,nargs=4,required=True);p.add_argument('--max-tiles',type=int,default=4);p.add_argument('--intervals',type=int,default=511);p.add_argument('--output',type=pathlib.Path);p.add_argument('--cache',type=pathlib.Path,default=ROOT/'data-source/copernicus-glo30');p.add_argument('--plan-only',action='store_true');p.add_argument('--accept-license',action='store_true',help='Confirm source license and attribution requirements have been reviewed');a=p.parse_args()
    if a.plan_only:print(json.dumps({'tiles':plan(a.bbox,a.max_tiles),'license':LICENSE,'attribution':ATTR,'sourceType':'DSM'},indent=2));return
    if not a.output or not a.accept_license:p.error('Specify --output and --accept-license after reviewing '+LICENSE)
    print('Prepared elevation blocks:',prepare(a.bbox,a.output.resolve(),a.cache.resolve(),a.max_tiles,a.intervals))
if __name__=='__main__':main()
