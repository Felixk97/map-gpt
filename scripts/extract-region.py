#!/usr/bin/env python3
"""Convert local OSM PBF extracts to bounded JSON chunks for build-region-pack.js.
Requires osmium-tool. Bounding-box grids, not official administrative boundaries.
"""
import argparse, json, math, pathlib, subprocess, tempfile, xml.etree.ElementTree as ET
ROAD=set('motorway trunk primary secondary tertiary unclassified residential living_street service pedestrian footway path steps cycleway track motorway_link trunk_link primary_link secondary_link tertiary_link'.split())
MAJOR=set('motorway trunk primary secondary tertiary motorway_link trunk_link primary_link secondary_link tertiary_link'.split())
LIMIT={'detail':4000,'streets':8000,'regional':20000}
def bounds(center,size):
    lon,lat=center; dy=size/2/111195; dx=dy/math.cos(math.radians(lat));return [lon-dx,lat-dy,lon+dx,lat+dy]
def detailed_way(tags):
    return bool(tags.get('building') not in (None,'no') or tags.get('building:part') not in (None,'no') or tags.get('waterway') or tags.get('natural')=='tree_row' or tags.get('natural') in ('water','wood','scrub','wetland','grassland','beach') or tags.get('landuse') in ('forest','grass','recreation_ground','residential','commercial','retail','industrial','cemetery','farmland','orchard','meadow','reservoir') or tags.get('leisure') in ('park','garden','pitch','playground','sports_centre','nature_reserve','golf_course') or tags.get('railway') in ('rail','light_rail','subway','monorail','tram','narrow_gauge') or tags.get('amenity') in ('parking','school','university','hospital','clinic','place_of_worship','marketplace') or tags.get('aeroway') in ('runway','taxiway','terminal'))
def detailed_node(tags):
    return bool(tags.get('natural') in ('tree','peak','hill','saddle') or tags.get('ele') or tags.get('shop') or tags.get('tourism') or tags.get('office') or tags.get('place') or tags.get('amenity') or tags.get('healthcare') or tags.get('leisure') or tags.get('highway')=='traffic_signals' or tags.get('railway') in ('station','halt','tram_stop','subway_entrance'))
def convert(xml,profile):
    nodes,ways,relations={},[],[]
    for _,e in ET.iterparse(xml,events=('end',)):
        if e.tag not in ('node','way','relation'):continue
        tags={x.attrib['k']:x.attrib['v'] for x in e.findall('tag')}; ident=int(e.attrib['id'])
        if e.tag=='node':nodes[ident]={'type':'node','id':ident,'lat':float(e.attrib['lat']),'lon':float(e.attrib['lon']),'tags':tags}
        elif e.tag=='way':
            refs=[int(x.attrib['ref']) for x in e.findall('nd')];closed=len(refs)>=4 and refs[0]==refs[-1]
            if tags.get('highway') in (MAJOR if profile=='regional' else ROAD) or profile=='detail' and detailed_way(tags) and (closed or tags.get('waterway') or tags.get('railway') or tags.get('aeroway') or tags.get('natural')=='tree_row'):ways.append({'type':'way','id':ident,'tags':tags,'nodes':refs})
        elif tags.get('type','').startswith('restriction'):relations.append({'type':'relation','id':ident,'tags':tags,'members':[{'type':x.attrib['type'],'ref':int(x.attrib['ref']),'role':x.attrib.get('role','')} for x in e.findall('member')]})
        e.clear()
    used=set();out=[]
    for w in ways:
        if not all(i in nodes for i in w['nodes']):raise ValueError('Incomplete OSM way '+str(w['id'])+'; regenerate with complete ways.')
        w['geometry']=[{k:nodes[i][k] for k in ('lat','lon')} for i in w['nodes']];used.update(w['nodes']);out.append(w)
    for i,n in nodes.items():
        t=n['tags']; poi=t.get('amenity') in ('hospital','clinic','pharmacy','toilets','bench','shelter','parking','parking_entrance','police','fire_station') or t.get('railway') in ('station','halt','subway_entrance') or t.get('highway') in ('bus_stop','crossing')
        if poi or (i in used and t) or (profile=='detail' and ('entrance' in t or 'barrier' in t or detailed_node(t))):out.append(n)
    out.extend(relations);return {'elements':out, **({'mapDetailVersion':2} if profile=='detail' else {})}
def grid(bbox,size):
    w,s,e,n=bbox
    if not (-180<w<e<180 and -70<s<n<70):raise ValueError('Invalid bounding box.')
    dy=size/111195*.9; dx=dy/max(math.cos(math.radians(s)),math.cos(math.radians(n)),1 if s<=0<=n else 0)
    nx=max(1,math.ceil((e-w)/dx));ny=max(1,math.ceil((n-s)/dy))
    if nx*ny>2000:raise ValueError('More than 2000 sections; divide into smaller regional packages.')
    return [[w+(x+.5)*(e-w)/nx,s+(y+.5)*(n-s)/ny] for y in range(ny) for x in range(nx)]
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=pathlib.Path);p.add_argument('--bbox',required=True,nargs=4,type=float,metavar=('WEST','SOUTH','EAST','NORTH'));p.add_argument('--id',required=True);p.add_argument('--name',required=True);p.add_argument('--source-date',required=True);p.add_argument('--detail',choices=LIMIT,default='streets');p.add_argument('--size',type=int,default=None);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();size=a.size or LIMIT[a.detail]
    if not 500<=size<=LIMIT[a.detail]:p.error('Invalid section size for detail level')
    if not a.source.is_file():p.error('Local OSM PBF not found')
    centers=grid(a.bbox,size);a.output.mkdir(parents=True,exist_ok=True);chunks=[]
    with tempfile.TemporaryDirectory() as temp:
        f=pathlib.Path(temp)/'section.osm'
        for i,c in enumerate(centers,1):
            ident=f'section-{i:04}'; bb=','.join(map(str,bounds(c,size)));print(f'Extracting {i}/{len(centers)}',flush=True)
            subprocess.run(['osmium','extract','-b',bb,'-s','complete_ways','-o',str(f),'--overwrite',str(a.source)],check=True)
            raw=convert(f,a.detail)
            if not any(x['type']=='way' and 'highway' in x['tags'] for x in raw['elements']):print('No mapped roads; section omitted.');continue
            out=a.output/(ident+'.json');out.write_text(json.dumps(raw,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
            chunks.append({'id':ident,'name':f'{a.name} · section {i} ({c[1]:.3f}, {c[0]:.3f})','center':c,'size':size,'detail':a.detail,'file':out.name})
    if not chunks:raise ValueError('No road-bearing sections; no package published.')
    plan={'id':a.id,'name':a.name,'sourceDate':a.source_date,'chunks':chunks};(a.output/'plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2));print('Next: node scripts/build-region-pack.js',a.output/'plan.json')
if __name__=='__main__':main()
