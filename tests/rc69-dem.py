import importlib.util,pathlib,tempfile,json
import numpy as np
import rasterio
from rasterio.transform import from_origin
root=pathlib.Path(__file__).resolve().parents[1]
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
m=module('dem',root/'scripts/import-dem-geotiff.py');detail=module('detail',root/'scripts/geographic-detail.py')
with tempfile.TemporaryDirectory() as d:
    d=pathlib.Path(d);p=d/'test.tif';v=np.arange(121,dtype='float32').reshape(11,11);v[0,0]=-9999
    with rasterio.open(p,'w',driver='GTiff',height=11,width=11,count=1,dtype='float32',crs='EPSG:4326',transform=from_origin(101.5-.025,3.5+.025,.05,.05),nodata=-9999) as ds:ds.write(v,1)
    assert m.convert(p,d/'out',(101.5,3,102,3.5),'Synthetic test DEM',10)==1
    path=d/'out/b203-6.json';g=json.loads(path.read_text());assert g['heights'][0][0]==110 and g['heights'][-1][0] is None and g['heights'][-1][-1]==10
    assert len(detail.grid(path))==120
print('PASS: local GeoTIFF coordinate orientation, nodata and publisher compatibility')
