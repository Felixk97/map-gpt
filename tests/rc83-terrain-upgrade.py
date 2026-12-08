"""Explicit terrain upgrade must not downgrade to a road-only publication."""
import importlib.util,pathlib,tempfile,unittest,subprocess
from unittest.mock import patch
ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('preview',ROOT/'scripts/preview-grid.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class Tests(unittest.TestCase):
 def test_strict_failure(self):
  with tempfile.TemporaryDirectory() as d:
   root=pathlib.Path(d);calls=[]
   def runner(args,**kw):calls.append(args);return subprocess.CompletedProcess(args,0)
   for opt in [False,True]:
    job=m.Jobs(root/'source',runner,auto_terrain=opt)
    with patch.object(m,'ROOT',root),patch.object(m,'terrain_directory',side_effect=ValueError('no DEM')):
     job.run([101.65,3.08,101.67,3.10],True)
    self.assertEqual(job.snapshot()['state'],'failed');self.assertTrue(job.snapshot()['requireTerrain']);self.assertEqual(calls,[])
 def test_strict_success(self):
  with tempfile.TemporaryDirectory() as d:
   root=pathlib.Path(d);calls=[]
   def runner(args,**kw):calls.append(args);return subprocess.CompletedProcess(args,0)
   job=m.Jobs(root/'source',runner,auto_terrain=True)
   with patch.object(m,'ROOT',root),patch.object(m,'terrain_directory',return_value=root/'dem'):
    job.run([101.65,3.08,101.67,3.10],True)
   self.assertEqual(job.snapshot()['state'],'done');self.assertTrue(job.snapshot()['requireTerrain']);self.assertEqual(calls[0][-2:],['--dem-dir',str(root/'dem')])
if __name__=='__main__':unittest.main()
