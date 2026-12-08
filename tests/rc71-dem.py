import importlib.util,pathlib,tempfile,json
import numpy as np,rasterio
from rasterio.transform import from_origin
root=pathlib.Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('dem',root/'scripts/import-dem-geotiff.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
with tempfile.TemporaryDirectory() as d:
 d=pathlib.Path(d)
 def tile(name,value,x):
  p=d/name
  with rasterio.open(p,'w',driver='GTiff',height=11,width=6,count=1,dtype='float32',crs='EPSG:4326',transform=from_origin(x,3.525,.05,.05),nodata=-9999) as ds:ds.write(np.full((11,6),value,dtype='float32'),1)
  return p
 a=tile('a.tif',10,101.475);b=tile('b.tif',10,101.725);c=tile('c.tif',20,101.725)
 assert m.convert([a,b],d/'out',(101.5,3,102,3.5),'Synthetic mosaic',10)==1
 output=d/'out/b203-6.json';old=output.read_bytes();assert all(x==10 for row in json.loads(old)['heights'] for x in row)
 try:m.convert([a,c],d/'out',(101.5,3,102,3.5),'Synthetic mosaic',10);raise AssertionError('Conflict accepted')
 except ValueError as e:assert 'Conflicting' in str(e)
 assert output.read_bytes()==old
print('PASS: multi-tile coverage, conflicting overlap rejected, previous block preserved')
