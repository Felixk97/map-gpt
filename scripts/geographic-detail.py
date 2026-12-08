"""Local attributed DEM grids and landmark footprint-part imports. No network access."""
import json, math, pathlib, re

def number(x, lo, hi):
    return not isinstance(x,bool) and isinstance(x,(int,float)) and math.isfinite(x) and lo<=x<=hi

def source(x):
    if not isinstance(x,str) or not x.strip() or len(x)>200:raise ValueError('Source attribution required (1–200 characters)')
    return x.strip()

def load(path):
    path=pathlib.Path(path)
    if path.stat().st_size>16_000_000:raise ValueError('Detail file exceeds 16 MB')
    return json.loads(path.read_text())

def grid(path,box=None):
    d=load(path);src=source(d.get('source'));key=d.get('id');origin=d.get('origin');step=d.get('step');rows=d.get('heights')
    if not isinstance(key,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,64}',key) or not isinstance(origin,list) or len(origin)!=2 or not number(origin[0],-180,180) or not number(origin[1],-90,90) or not number(step,.00005,.05) or not isinstance(rows,list) or not 2<=len(rows)<=512 or not isinstance(rows[0],list) or not 2<=len(rows[0])<=512:raise ValueError('Invalid elevation grid')
    width=len(rows[0]);points=[]
    for r,row in enumerate(rows):
        if not isinstance(row,list) or len(row)!=width:raise ValueError('Ragged elevation grid')
        for c,h in enumerate(row):
            x=round(origin[0]+c*step,6);y=round(origin[1]+r*step,6)
            if not number(x,-180,180) or not number(y,-90,90) or (h is not None and not number(h,-500,9000)):raise ValueError('Invalid elevation sample')
            if h is not None and (box is None or box[0]<=x<=box[2] and box[1]<=y<=box[3]):points.append((x,y,h,key,r,c,src))
    return points

def grid_index(directory):
    """Read only filenames; reject mixed resolutions within a half-degree block."""
    entries=[];modes={}
    for f in sorted(pathlib.Path(directory).glob('b*-*.json')):
        m=re.fullmatch(r'b(\d+)-(\d+)(?:-p([24])-(\d+)-(\d+))?\.json',f.name)
        if not m:raise ValueError('Unexpected DEM filename: '+f.name)
        x,y,p,c,r=m.groups();x,y=int(x),int(y);p=int(p or 1);c,r=int(c or 0),int(r or 0)
        if not (0<=c<p and 0<=r<p):raise ValueError('Invalid DEM subdivision: '+f.name)
        if (x,y) in modes and modes[x,y]!=p:raise ValueError('Mixed DEM resolutions within block; use a clean staging directory')
        modes[x,y]=p;w,s=x/2+c*.5/p,y/2+r*.5/p
        entries.append((f,(w,s,w+.5/p,s+.5/p)))
    return entries

def grid_for_box(index,box):
    """Load intersecting subgrids only, retain samples within the requested cell."""
    w,s,e,n=box;out=[]
    for path,b in index:
        if b[0]>e or b[2]<w or b[1]>n or b[3]<s:continue
        out.extend(grid(path,box))
        if len(out)>100000:raise ValueError('Too many elevation samples in publishing cell; use a coarser source')
    return out

def add_grid(raw,points,box):
    w,s,e,n=box
    for x,y,h,key,r,c,src in points:
        if w<=x<=e and s<=y<=n:raw['elements'].append({'type':'node','id':f'dem:{key}:{r}:{c}','lon':x,'lat':y,'tags':{'natural':'terrain_sample','ele':str(h),'source':src,'dem:grid':key,'dem:row':str(r),'dem:col':str(c)}})

def models(path):
    d=load(path);out={}
    if not isinstance(d,list) or len(d)>1000:raise ValueError('Invalid landmark list')
    for m in d:
        key=m.get('wikidata');src=source(m.get('source'));parts=m.get('parts')
        if not isinstance(key,str) or not re.fullmatch(r'Q[1-9]\d{0,14}',key) or key in out or not isinstance(parts,list) or not 1<=len(parts)<=128:raise ValueError('Invalid or duplicate landmark ID')
        result=[]
        for p in parts:
            ring=p.get('footprint');h=p.get('height');base=p.get('base',0)
            if not number(h,.1,1000) or not number(base,0,999) or base>=h or not isinstance(ring,list) or not 4<=len(ring)<=256 or ring[0]!=ring[-1] or any(not isinstance(q,list) or len(q)!=2 or not number(q[0],-180,180) or not number(q[1],-90,90) for q in ring):raise ValueError('Invalid landmark footprint or heights')
            if abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(ring,ring[1:])))<1e-12:raise ValueError('Degenerate landmark footprint')
            material=p.get('material','')
            if material not in ('','glass','brick','concrete','stone','wood','metal','plaster','steel'):raise ValueError('Unsupported architectural material')
            roof=p.get('roofShape','');rh=p.get('roofHeight');rm=p.get('roofMaterial','')
            if roof not in ('','pyramidal','gabled','hipped','dome') or (roof and not number(rh,.1,h-base-.000001)) or (not roof and rh is not None):raise ValueError('Invalid architectural roof geometry')
            if rm not in ('','tile','metal','concrete','slate','glass','wood','gravel'):raise ValueError('Unsupported roof material')
            result.append((ring,h,base,material,roof,rh,rm))
        out[key]=(src,result)
    return out

def add_models(raw,library):
    # Match only a mapped, non-part building with exactly one occurrence of the ID.
    parents={}
    for el in raw['elements']:
        t=el.get('tags',{});key=t.get('wikidata')
        if el.get('type')=='way' and t.get('building') not in (None,'no') and not t.get('building:part') and key in library and len(el.get('geometry',[]))>=4:parents.setdefault(key,[]).append(el)
    for key,found in parents.items():
        if len(found)!=1:continue
        parent=found[0];g=parent['geometry'];xs=[q['lon'] for q in g];ys=[q['lat'] for q in g];src,parts=library[key]
        # Reject misplaced models and retain the original building unchanged.
        if any(not(min(xs)<=x<=max(xs) and min(ys)<=y<=max(ys)) for ring,*_ in parts for x,y in ring):continue
        for i,(ring,h,base,material,roof,rh,rm) in enumerate(parts):
            raw['elements'].append({'type':'way','id':f'model:{key}:{i}','tags':{'building:part':'yes','height':str(h),'min_height':str(base),'building:material':material,'wikidata':key,'model:source':src,'model:part':'yes',**({'roof:shape':roof,'roof:height':str(rh)} if roof else {}),**({'roof:material':rm} if rm else {})},'geometry':[{'lon':x,'lat':y} for x,y in ring]})
