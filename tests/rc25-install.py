import importlib.util, pathlib, tempfile, tarfile, io, json, unittest
P=pathlib.Path(__file__).resolve().parents[1]/'scripts/install-offline-maplibre.py';spec=importlib.util.spec_from_file_location('install',P);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class InstallTest(unittest.TestCase):
 def test_local_archive(self):
  with tempfile.TemporaryDirectory() as d:
   m.ROOT=pathlib.Path(d);archive=m.ROOT/'fixture.tgz'
   def write(version):
    with tarfile.open(archive,'w:gz') as t:
     for name,data in {'package/package.json':json.dumps({'name':'maplibre-gl','version':version}).encode(),'package/dist/maplibre-gl.mjs':b'fixture','package/dist/maplibre-gl-worker.mjs':b'worker','package/dist/maplibre-gl.css':b'css','package/dist/maplibre-gl-shared.mjs':b'shared','package/LICENSE':b'fixture license','package/dist/../../bad.mjs':b'bad'}.items():
      info=tarfile.TarInfo(name);info.size=len(data);t.addfile(info,io.BytesIO(data))
   write(m.VERSION);m.install(archive);target=m.ROOT/'assets/vendor/maplibre';self.assertTrue((target/'maplibre-gl-shared.mjs').exists());self.assertEqual(len(json.loads((target/'manifest.json').read_text())['files']),4);self.assertFalse((m.ROOT/'bad.mjs').exists());write('wrong');self.assertRaises(ValueError,m.install,archive);self.assertTrue((target/'manifest.json').exists())
if __name__=='__main__':unittest.main()
