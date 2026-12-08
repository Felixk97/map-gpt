"""Read locally prepared WGS84 GeoJSON elevation contours (no remote data).
Each file is a half-degree block bX-Y.geojson. Source attribution required.
"""
import json, math, pathlib

def read_block(path):
    path=pathlib.Path(path)
    if not path.exists():return []
    if path.stat().st_size>32_000_000:raise ValueError('Contour block exceeds 32 MB')
    d=json.loads(path.read_text())
    if d.get('type')!='FeatureCollection' or not isinstance(d.get('features'),list) or len(d['features'])>50000:raise ValueError('Invalid contour feature collection')
    result=[]; count=0
    for f in d['features']:
        p=f.get('properties') or {};h=p.get('elevation');src=p.get('source');g=f.get('geometry') or {}
        if isinstance(h,bool) or not isinstance(h,(int,float)) or not math.isfinite(h) or not -500<=h<=9000 or not isinstance(src,str) or not src.strip() or len(src)>200:raise ValueError('Each contour needs numeric elevation (metres) and source attribution')
        lines=[g.get('coordinates')] if g.get('type')=='LineString' else g.get('coordinates') if g.get('type')=='MultiLineString' else None
        if not isinstance(lines,list):raise ValueError('Expected contour line geometry')
        for line in lines:
            if not isinstance(line,list) or len(line)<2:raise ValueError('Invalid contour line')
            for q in line:
                if not isinstance(q,list) or len(q)!=2 or any(isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) for v in q) or not -180<=q[0]<=180 or not -90<=q[1]<=90:raise ValueError('Expected WGS84 longitude,latitude')
            count+=len(line)
            if count>500000:raise ValueError('Contour point limit exceeded')
            result.append((h,src,line))
    return result

def clip_segment(a,b,box):
    w,s,e,n=box;x,y=a;dx=b[0]-x;dy=b[1]-y;lo=0;hi=1
    for p,q in [(-dx,x-w),(dx,e-x),(-dy,y-s),(dy,n-y)]:
        if p==0:
            if q<0:return None
        elif p<0:lo=max(lo,q/p)
        else:hi=min(hi,q/p)
        if lo>hi:return None
    if hi-lo<1e-12:return None
    return [[x+dx*t,y+dy*t] for t in (lo,hi)]

def add_contours(raw,lines,box):
    # Clip each segment to saved coverage. Join only consecutive connected fragments.
    for h,src,line in lines:
        if max(q[0] for q in line)<box[0] or min(q[0] for q in line)>box[2] or max(q[1] for q in line)<box[1] or min(q[1] for q in line)>box[3]:continue
        runs=[];run=[]
        for a,b in zip(line,line[1:]):
            clipped=clip_segment(a,b,box)
            if not clipped:
                if run:runs.append(run);run=[]
                continue
            if run and all(abs(x-y)<1e-10 for x,y in zip(run[-1],clipped[0])):run.append(clipped[1])
            else:
                if run:runs.append(run)
                run=clipped
        if run:runs.append(run)
        for r in runs:
            raw['elements'].append({'type':'way','tags':{'contour':'elevation','ele':str(h),'source':src},'geometry':[{'lon':x,'lat':y} for x,y in r]})
    return raw
