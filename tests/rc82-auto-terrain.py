"""Local automatic elevation job tests with simulated downloader/publisher."""
import importlib.util, pathlib, tempfile, json, subprocess, unittest
from unittest.mock import patch
ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('preview',ROOT/'scripts/preview-grid.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class AutoTerrain(unittest.TestCase):
 def test_staging_and_reuse(self):
  with tempfile.TemporaryDirectory() as d:
   root=pathlib.Path(d);calls=[]
   def run(args,**kw):
    calls.append(args);out=pathlib.Path(args[args.index('--output')+1]);out.mkdir(parents=True)
    box=list(map(float,args[args.index('--bbox')+1:args.index('--bbox')+5]));(out/'b203-6.json').write_text('{}');(out/'source-manifest.json').write_text(json.dumps({'bbox':box,'intervals':511,'blocks':1}))
   box=[101.65,3.08,101.67,3.10];out=m.terrain_directory(box,root,run);self.assertEqual(m.terrain_directory(box,root,run),out);self.assertEqual(len(calls),1);self.assertIn('--accept-license',calls[0]);self.assertIn('--max-tiles',calls[0]);self.assertTrue(out.is_dir())
 def test_fallback_and_opt_in(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'source';p.touch();calls=[]
   def run(args,**kw):calls.append(args);return subprocess.CompletedProcess(args,0)
   for opt in [False,True]:
    j=m.Jobs(p,runner=run,auto_terrain=opt)
    with patch.object(m,'terrain_directory',side_effect=ValueError('simulated download failure')) as prep:
     j.run([101.65,3.08,101.67,3.10]);self.assertEqual(j.snapshot()['state'],'done');self.assertEqual(j.snapshot()['terrain'],'unavailable' if opt else 'not-requested');self.assertEqual(prep.call_count,int(opt));self.assertNotIn('--dem-dir',calls[-1])
 def test_prepared_passed_to_publisher(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'source';p.touch();calls=[]
   def run(args,**kw):calls.append(args);return subprocess.CompletedProcess(args,0)
   j=m.Jobs(p,runner=run,auto_terrain=True)
   with patch.object(m,'terrain_directory',return_value=pathlib.Path(d)/'dem'):
    j.run([101.65,3.08,101.67,3.10]);self.assertEqual(j.snapshot()['terrain'],'prepared');self.assertEqual(calls[-1][-2:],['--dem-dir',str(pathlib.Path(d)/'dem')])
if __name__=='__main__':unittest.main()
