#!/usr/bin/env python3
"""Developer-only fixed geographic grid publisher. No city presets or end-user generation.
Uses local PBF and osmium multi-extract batches. Indexes each cell independently.
Run only one publisher at a time. Empty cells mean no supported mapped features in the extract.
"""
import argparse, hashlib, importlib.util, json, math, pathlib, re, subprocess, tempfile
APP=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('gen',APP/'scripts/generate-custom-region.py');gen=importlib.util.module_from_spec(spec);spec.loader.exec_module(gen)
terrain_spec=importlib.util.spec_from_file_location('terrain',APP/'scripts/terrain-contours.py');terrain=importlib.util.module_from_spec(terrain_spec);terrain_spec.loader.exec_module(terrain)
detail_spec=importlib.util.spec_from_file_location('geodetail',APP/'scripts/geographic-detail.py');detail=importlib.util.module_from_spec(detail_spec);detail_spec.loader.exec_module(detail)
SCALE=20; SIZE=6000
# Bounding envelopes, not an administrative boundary; includes some sea/neighboring land.
ENVELOPES=[(99,1,105,7.5),(108,0,120,8)]
def grid(box):
    w,s,e,n=box
    if not (99<=w<e<=120 and 0<=s<n<=8):raise ValueError('Bounding box outside supported source envelope')
    return [(x,y) for y in range(math.floor(s*SCALE),math.ceil(n*SCALE)) for x in range(math.floor(w*SCALE),math.ceil(e*SCALE))]
def center(x,y):return [(x+.5)/SCALE,(y+.5)/SCALE]
def write(f,v):
    tmp=f.with_suffix('.tmp');tmp.write_text(json.dumps(v,ensure_ascii=False,separators=(',',':')),encoding='utf-8');tmp.replace(f)
def main():
    p=argparse.ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group(required=True);g.add_argument('--bbox',type=float,nargs=4,metavar=('W','S','E','N'));g.add_argument('--nationwide',action='store_true');p.add_argument('--source',type=pathlib.Path,default=pathlib.Path.home()/'Downloads/malaysia-singapore-brunei-latest.osm.pbf');p.add_argument('--plan-only',action='store_true');p.add_argument('--batch',type=int,default=32);p.add_argument('--max-cells',type=int,default=0,help='Stop after this many cells (0=all); restart resumes');p.add_argument('--contours-dir',type=pathlib.Path,help='Optional local half-degree contour GeoJSON files');p.add_argument('--dem-dir',type=pathlib.Path,help='Local elevation grids bX-Y.json');p.add_argument('--landmark-models',type=pathlib.Path,help='Local attributed architectural footprint parts JSON');a=p.parse_args()
    if not 1<=a.batch<=64 or a.max_cells<0:p.error('Use batch 1–64 and nonnegative max cells')
    cells=sorted(set(c for b in (ENVELOPES if a.nationwide else [a.bbox]) for c in grid(b)))
    print(f'{len(cells)} fixed 0.05° grid cells selected; each starts with four overlapping 3.3 km detailed sections. Dense areas subdivide. No city presets.',flush=True)
    if a.plan_only:return
    src=a.source.expanduser().resolve()
    if not src.is_file():p.error('Local PBF not found. Use --source; no automatic download.')
    date=subprocess.check_output(['osmium','fileinfo','-g','header.option.osmosis_replication_timestamp',str(src)],text=True).strip()[:10]
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}',date):p.error('Source snapshot date unavailable')
    contour_dir=a.contours_dir.resolve() if a.contours_dir else None
    if contour_dir and not contour_dir.is_dir():p.error('Contour directory not found')
    contour_files=sorted(contour_dir.glob('b*-*.geojson')) if contour_dir else []
    contour_revision=[(f.name,hashlib.sha256(f.read_bytes()).hexdigest()) for f in contour_files]
    dem_dir=a.dem_dir.resolve() if a.dem_dir else None
    if dem_dir and not dem_dir.is_dir():p.error('DEM directory not found')
    dem_index=detail.grid_index(dem_dir) if dem_dir else []
    dem_files=[f for f,b in dem_index]
    model_file=a.landmark_models.resolve() if a.landmark_models else None
    model_library=detail.models(model_file) if model_file else {}
    extra_revision=[(f.name,hashlib.sha256(f.read_bytes()).hexdigest()) for f in dem_files+([model_file] if model_file else [])]
    st=src.stat();fingerprint=hashlib.sha256(json.dumps([str(src),st.st_size,st.st_mtime_ns,date,'rc75-detail-v5',contour_revision,extra_revision]).encode()).hexdigest()[:20];work=APP/'.grid-build'/fingerprint;work.mkdir(parents=True,exist_ok=True)
    def published(x,y):
        f=APP/'data/grid-detail'/f'b{x//10}-{y//10}.json';marker=work/f'{x}-{y}.done'
        if not marker.exists() or not f.exists():return False
        try:
            cells=json.loads(f.read_text())['cells'];key=f'grid-{x}-{y}'
            if key not in cells:return False
            pack=cells[key]
            expected=marker.read_text().strip()
            if pack is None:return expected=='empty'
            if pack.get('sourceDate')!=date or expected!=pack.get('revision'):return False
            for c in pack['chunks']:
                path=APP/'data/regions'/key/pack['revision']/(c['id']+'.json')
                if path.stat().st_size!=c['bytes'] or hashlib.sha256(path.read_bytes()).hexdigest()!=c['sha256']:return False
            return True
        except (OSError,ValueError,KeyError):return False
    todo=[(x,y) for x,y in cells if not published(x,y)];completed=len(cells)-len(todo);print(f'{len(cells)-len(todo)} already published; {len(todo)} remaining',flush=True)
    if a.max_cells:todo=todo[:a.max_cells]
    print(f'GRID_PROGRESS {completed} {len(cells)}',flush=True)
    def process_cells(todo,coarse_source,contours):
        nonlocal completed
        for start in range(0,len(todo),a.batch):
            batch=todo[start:start+a.batch]
            with tempfile.TemporaryDirectory(dir=work) as tmp:
                d=pathlib.Path(tmp);config={'directory':str(d),'extracts':[]}
                for x,y in batch:
                    # Extra margin allows recursive subdivisions that overlap the parent edge.
                    b=gen.extract.bounds(center(x,y),SIZE);b=[b[0]-.01,b[1]-.01,b[2]+.01,b[3]+.01];config['extracts'].append({'output':f'{x}-{y}.osm.pbf','bbox':b})
                cf=d/'extract.json';write(cf,config)
                subprocess.run(['osmium','extract','--config',str(cf),'--strategy','complete_ways','--overwrite',str(coarse_source)],check=True)
                for x,y in batch:
                    samples=detail.grid_for_box(dem_index,gen.extract.bounds(center(x,y),SIZE+1800)) if dem_index else []
                    source=d/f'{x}-{y}.osm.pbf';out=d/f'{x}-{y}';out.mkdir();xml=out/'section.osm';chunks=[]
                    def visit(c,size,ident):
                        subprocess.run(['osmium','extract','-b',','.join(map(str,gen.extract.bounds(c,size))),'-s','complete_ways','-o',str(xml),'--overwrite',str(source)],check=True,stdout=subprocess.DEVNULL)
                        data=gen.extract.convert(xml,'detail')
                        if contours:terrain.add_contours(data,contours,gen.extract.bounds(c,size))
                        if samples:detail.add_grid(data,samples,gen.extract.bounds(c,size))
                        if model_library:detail.add_models(data,model_library)
                        if not any(e['type']=='way' or e['type']=='node' and (gen.extract.detailed_node(e.get('tags',{})) or e.get('tags',{}).get('natural')=='terrain_sample') for e in data['elements']):return
                        f=out/(ident+'.json');write(f,data)
                        try:reason=gen.validate(f,c,size,'detail')
                        except RuntimeError as ex:
                            if 'No mapped streets returned for this area.' in str(ex):f.unlink();return
                            raise
                        if reason:
                            if size<=500:raise RuntimeError('Dense cell exceeds section limit even at minimum size: '+ident)
                            f.unlink()
                            for i,(cc,ss) in enumerate(gen.children(c,size),1):visit(cc,ss,f'{ident}-{i}')
                            return
                        chunks.append({'id':ident,'name':f'Grid {x}/{y} · {ident}','center':c,'size':size,'detail':'detail','file':f.name})
                        if len(chunks)>2000:raise RuntimeError('Cell section cap exceeded')
                    for i,(cc,ss) in enumerate(gen.children(center(x,y),SIZE),1):visit(cc,ss,f's1-{i}')
                    plan=out/'plan.json';write(plan,{'x':x,'y':y,'sourceDate':date,'mapDetailVersion':2,'chunks':chunks});subprocess.run(['node',str(APP/'scripts/build-grid-cell.js'),str(plan)],check=True);index=json.loads((APP/'data/grid-detail'/f'b{x//10}-{y//10}.json').read_text());pack=index['cells'][f'grid-{x}-{y}'];(work/f'{x}-{y}.done').write_text(pack['revision'] if pack else 'empty');completed+=1;print(f'GRID_PROGRESS {completed} {len(cells)}',flush=True)
    # Build broad half-degree source blocks in small batches, then process fine cells
    # from each block, instead of scanning the entire country once per fine-cell batch.
    groups={}
    for x,y in todo:groups.setdefault((x//10,y//10),[]).append((x,y))
    blocks=sorted(groups)
    for start in range(0,len(blocks),8):
        batch=blocks[start:start+8]
        with tempfile.TemporaryDirectory(dir=work) as tmp:
            d=pathlib.Path(tmp);config={'directory':str(d),'extracts':[]}
            for bx,by in batch:
                w,s=bx/2,by/2
                config['extracts'].append({'output':f'{bx}-{by}.osm.pbf','bbox':[w-.025,s-.025,w+.525,s+.525]})
            cf=d/'blocks.json';write(cf,config)
            subprocess.run(['osmium','extract','--config',str(cf),'--strategy','complete_ways','--overwrite',str(src)],check=True)
            for bx,by in batch:
                print(f'Processing grid block {bx}/{by} ({len(groups[bx,by])} selected cells)',flush=True)
                # Load adjacent blocks too: overlapping sections extend across block edges.
                contours=[line for x in range(bx-1,bx+2) for y in range(by-1,by+2) for line in terrain.read_block(contour_dir/f'b{x}-{y}.geojson')] if contour_dir else []
                process_cells(groups[bx,by],d/f'{bx}-{by}.osm.pbf',contours)
    print('Completed selected grid cells. Stage for local preview with node scripts/stage-public.js. Production data hosting is separate.',flush=True)
if __name__=='__main__':main()
