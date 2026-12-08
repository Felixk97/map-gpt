import importlib.util,pathlib,tempfile,json,shutil
import numpy as np,rasterio
from rasterio.transform import from_origin
root=pathlib.Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('terrain',root/'scripts/prepare-terrain-data.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
box=(101.55,3.05,101.65,3.15);tiles=m.plan(box);assert len(tiles)==2 and tiles[0]['name']=='Copernicus_DSM_COG_10_N03_00_E101_00_DEM.tif'
for bad,limit in [((99,0,120,8),4),((101,4,100,5),4),((101,3,float('nan'),4),4),(box,0)]:
 try:m.plan(bad,limit);raise AssertionError('Invalid plan accepted')
 except ValueError:pass
with tempfile.TemporaryDirectory() as d:
 d=pathlib.Path(d);cache=d/'cache';cache.mkdir()
 for t in tiles:
  p=cache/t['name'];x,y=t['lon'],t['lat']
  with rasterio.open(p,'w',driver='GTiff',width=1200,height=1200,count=1,dtype='float32',crs='EPSG:4326',transform=from_origin(x,y+1,1/1200,1/1200)) as ds:ds.write(np.full((1200,1200),33,dtype='float32'),1)
  p.with_suffix('.sha256').write_text(m.sha(p))
  m.validate(p,t)
  try:m.validate(p,{**t,'lon':x+3});raise AssertionError('wrong tile accepted')
  except ValueError:pass
 out=d/'staging';assert m.prepare(box,out,cache,intervals=10)==1
 manifest=json.loads((out/'source-manifest.json').read_text());assert manifest['blocks']==1 and len(manifest['tiles'])==2 and 'surface model' in manifest['source']
 grid=json.loads((out/'b203-6.json').read_text());assert any(v==33 for row in grid["heights"] for v in row) and all(v in (33,None) for row in grid["heights"] for v in row)
 try:m.prepare(box,out,cache,intervals=10);raise AssertionError('existing output overwritten')
 except ValueError:pass
print('PASS: bounded tile selection, raster validation, cached input, source provenance, atomic staging, existing output protected')
