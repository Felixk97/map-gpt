import importlib.util,pathlib,tempfile,json
import numpy as np,rasterio
from rasterio.transform import from_origin
root=pathlib.Path(__file__).resolve().parents[1]
def load(name):
 s=importlib.util.spec_from_file_location(name,root/'scripts'/f'{name}.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
m=load('import-dem-geotiff');detail=load('geographic-detail')
with tempfile.TemporaryDirectory() as d:
 d=pathlib.Path(d);p=d/'fixture.tif';a=np.arange(600*600,dtype='float32').reshape(600,600)%1000
 with rasterio.open(p,'w',driver='GTiff',height=600,width=600,count=1,dtype='float32',crs='EPSG:4326',transform=from_origin(101.49,3.51,.52/600,.52/600)) as ds:ds.write(a,1)
 out=d/'fine';assert m.convert(p,out,(101.51,3.01,101.52,3.02),'Synthetic elevation',1022)==4
 files=detail.grid_index(out);assert len(files)==4
 left=json.loads((out/'b203-6-p2-0-0.json').read_text());right=json.loads((out/'b203-6-p2-1-0.json').read_text());assert len(left['heights'])==512 and all(len(r)==512 for r in left['heights']);assert abs(left['step']-.5/1022)<1e-12;assert [r[-1] for r in left['heights']]==[r[0] for r in right['heights']]
 box=(101.749,3.1,101.751,3.102);pts=detail.grid_for_box(files,box);assert pts and all(box[0]<=x<=box[2] and box[1]<=y<=box[3] for x,y,*_ in pts);assert len({q[3] for q in pts})==2
 out2=d/'fine27';assert m.convert(p,out2,(101.51,3.01,101.52,3.02),'Synthetic elevation',2044)==16;assert len(detail.grid_index(out2))==16
 (out/'b203-6.json').write_text('{}')
 try:detail.grid_index(out);raise AssertionError('Mixed grid formats accepted')
 except ValueError:pass
 print('PASS: 54m and 27m sample grids, shared edge samples, bounded spatial import, mixed resolution rejection')
