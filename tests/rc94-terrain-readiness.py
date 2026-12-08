import importlib.util,pathlib,tempfile,unittest
from unittest.mock import patch
spec=importlib.util.spec_from_file_location('preview',pathlib.Path(__file__).resolve().parents[1]/'scripts/preview-grid.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class Tests(unittest.TestCase):
 def test_readiness(self):
  with tempfile.TemporaryDirectory() as d,patch.object(m,'ROOT',pathlib.Path(d)),patch.object(m.importlib.util,'find_spec',return_value=None),patch.object(m.shutil,'which',return_value=None):
   j=m.Jobs(pathlib.Path(d)/'source');r=j.terrain_readiness();self.assertFalse(r['ready']);self.assertFalse(r['autoEnabled']);self.assertIn('rasterio',r['missingDependencies']);j.auto_terrain=True;self.assertFalse(j.terrain_readiness()['ready']);p=pathlib.Path(d)/'data-source'/'terrain-dem';p.mkdir(parents=True);(p/'b203-6.json').write_text('{}');self.assertTrue(j.terrain_readiness()['ready'])
if __name__=='__main__':unittest.main()
