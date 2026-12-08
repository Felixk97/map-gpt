#!/usr/bin/env python3
"""Convert a local, attributed elevation GeoTIFF (metres) to half-degree publisher grids.
Requires rasterio and numpy. Nodata remains null; nearest pixel, no extrapolation.
"""
import argparse,hashlib,json,math,pathlib
from contextlib import ExitStack

def convert(src,out,bbox,source,intervals=250):
    import rasterio
    import numpy as np
    from rasterio.warp import reproject,Resampling
    from rasterio.transform import from_origin
    if not (10<=intervals<=511 or intervals in (1022,2044)):raise ValueError('Intervals must be 10–511, 1022 or 2044')
    parts=1 if intervals<=511 else intervals//511
    local=intervals//parts
    w,s,e,n=bbox
    if not 99<=w<e<=120 or not 0<=s<n<=8:raise ValueError('Outside supported map envelope')
    if not source.strip() or len(source)>200:raise ValueError('Attribution required (1–200 chars)')
    out.mkdir(parents=True,exist_ok=True);step=.5/intervals;dim=local+1;written=0
    sources=[src] if isinstance(src,(str,pathlib.Path)) else list(src)
    if not sources:raise ValueError('At least one elevation raster required')
    # All input tiles must use the same vertical datum and metres; caller supplies attribution.
    with ExitStack() as stack:
        datasets=[stack.enter_context(rasterio.open(f)) for f in sources]
        for ds in datasets:
            if not ds.crs:raise ValueError('Raster CRS required')
            if ds.count<1:raise ValueError('Missing elevation band')
        for y in range(math.floor(s*2),math.ceil(n*2)):
            for x in range(math.floor(w*2),math.ceil(e*2)):
                # Fine grids retain shared edge samples; each file remains <=512x512.
                for row in range(parts):
                    for col in range(parts):
                        west=x/2+col*local*step;south=y/2+row*local*step
                        north=south+local*step
                        z=np.full((dim,dim),np.nan,dtype='float64')
                        for ds in datasets:
                            tile=np.full((dim,dim),np.nan,dtype='float64')
                            reproject(source=rasterio.band(ds,1),destination=tile,src_transform=ds.transform,src_crs=ds.crs,src_nodata=ds.nodata,dst_transform=from_origin(west-step/2,north+step/2,step,step),dst_crs='EPSG:4326',dst_nodata=np.nan,resampling=Resampling.nearest)
                            valid=np.isfinite(tile)&(tile>=-500)&(tile<=9000)
                            overlap=valid&np.isfinite(z)
                            if np.any(np.abs(z[overlap]-tile[overlap])>.05):raise ValueError(f'Conflicting elevation tiles at block {x},{y}; reconcile sources before publishing')
                            fill=valid&~np.isfinite(z);z[fill]=tile[fill]
                        z=z[::-1];valid=np.isfinite(z)&(z>=-500)&(z<=9000)
                        if not valid.any():continue
                        suffix='' if parts==1 else f'-p{parts}-{col}-{row}'
                        data={'id':f'dem-{x}-{y}{suffix}-'+hashlib.sha256(source.encode()).hexdigest()[:12],'source':source,'origin':[west,south],'step':step,'heights':[[round(float(v),2) if ok else None for v,ok in zip(rowdata,mask)] for rowdata,mask in zip(z,valid)]}
                        dest=out/f'b{x}-{y}{suffix}.json';tmp=dest.with_suffix('.tmp');tmp.write_text(json.dumps(data,separators=(',',':')));tmp.replace(dest);written+=1
    return written
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);p.add_argument('--bbox',type=float,nargs=4,required=True);p.add_argument('--attribution',required=True);p.add_argument('--intervals',type=int,default=250);p.add_argument('--tile',type=pathlib.Path,action='append',default=[],help='Additional GeoTIFF tile, same vertical datum and metre units; repeat as needed');a=p.parse_args();print('Written blocks:',convert([a.source,*a.tile],a.output,a.bbox,a.attribution,a.intervals))
