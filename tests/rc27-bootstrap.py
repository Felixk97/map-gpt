import importlib.util,pathlib,tempfile,unittest,subprocess,json,hashlib
from unittest.mock import patch
root=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('bootstrap',root/'scripts/bootstrap-map-data.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class Tests(unittest.TestCase):
 def test_reuse_and_explicit_persist(self):
  with tempfile.TemporaryDirectory() as t:
   d=pathlib.Path(t);home=d/'home';app=d/'app';p=home/'Downloads'/m.NAME;p.parent.mkdir(parents=True);p.write_bytes(b'fixture');calls=[]
   def run(args,**kw):calls.append(args);return subprocess.CompletedProcess(args,0,'2026-11-30T12:00:00Z\n','')
   self.assertEqual(m.setup(app,home,runner=run,which=lambda _:True),p);self.assertEqual(len(calls),1);self.assertEqual(calls[0][0],'osmium')
   other=d/'custom.pbf';other.write_bytes(b'different');self.assertEqual(m.setup(app,home,explicit=other,runner=run,which=lambda _:True),other);self.assertEqual(m.setup(app,home,runner=run,which=lambda _:True),other)
 def test_download_verifies_before_replacing(self):
  with tempfile.TemporaryDirectory() as t:
   target=pathlib.Path(t)/m.NAME;target.write_bytes(b'previous');payload=b'fixture';bad=True
   def run(args,**kw):
    if args[0]=='curl':
     out=pathlib.Path(args[args.index('--output')+1]);out.write_bytes((hashlib.md5(payload).hexdigest()+'  '+m.NAME+'\n').encode() if args[-1].endswith('.md5') else (b'wrong' if bad else payload))
    return subprocess.CompletedProcess(args,0,'2026-11-30T00:00:00Z\n','')
   with patch.object(m.shutil,'disk_usage',return_value=type('Disk',(),{'free':2**40})()):
    with self.assertRaisesRegex(ValueError,'checksum mismatch'):m.acquire(target,run)
    self.assertEqual(target.read_bytes(),b'previous');bad=False;self.assertEqual(m.acquire(target,run),'2026-11-30');self.assertEqual(target.read_bytes(),payload)
 def test_missing_dependencies_and_no_download(self):
  with tempfile.TemporaryDirectory() as t:
   d=pathlib.Path(t)
   with self.assertRaisesRegex(ValueError,'Missing dependencies'):m.setup(d,d,install_tools=False,which=lambda _:False)
   with self.assertRaisesRegex(ValueError,'No valid local source'):m.setup(d,d,download=False,which=lambda _:True)
   self.assertFalse((d/'data-source').exists())
if __name__=='__main__':unittest.main()
