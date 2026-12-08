"""HTTP tests with simulated publisher; no actual PBF extraction."""
import importlib.util, pathlib, tempfile, threading, time, unittest, urllib.request, urllib.error, json, subprocess
from unittest.mock import patch
root=pathlib.Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('preview',root/'scripts/preview-grid.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class PreviewTests(unittest.TestCase):
    def test_rectangle(self):
        self.assertEqual(m.validate_box([100.70,4.80,100.80,4.90]),4)
        for b in [[100,4,102,6],[99,3,98,4],[100,4,float('nan'),5],[True,4,101,5],['100',4,101,5]]:
            with self.assertRaises(ValueError):m.validate_box(b)
    def test_trong_rectangle(self):
        self.assertEqual(m.validate_box([100.56226,4.55265,100.84321,4.83266]),36)
        self.assertEqual(m.validate_box([100,4,100.5,4.5]),100)
        self.assertEqual(m.validate_box([100,4,100.9,4.9]),324)
        with self.assertRaisesRegex(ValueError,"600 cells"):m.validate_box([100,4,102,6])
    def test_http(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/'source.pbf';p.touch();entered=threading.Event();release=threading.Event();calls=[]
            def runner(args,**kw):calls.append(args);entered.set();release.wait(3);return subprocess.CompletedProcess(args,0)
            jobs=m.Jobs(p,runner);server=m.http.server.ThreadingHTTPServer(('127.0.0.1',0),m.Handler);server.jobs=jobs
            t=threading.Thread(target=server.serve_forever,daemon=True);t.start();base=f'http://127.0.0.1:{server.server_port}'
            def req(path,body=None,headers=None):
                r=urllib.request.Request(base+path,data=None if body is None else json.dumps(body).encode(),headers=headers or {})
                try:
                    with urllib.request.urlopen(r,timeout=3) as resp:return resp.status,resp.read()
                except urllib.error.HTTPError as e:return e.code,e.read()
            h={'Origin':base,'X-Marauder-Local':'prepare','Content-Type':'application/json'};box=[100.7,4.8,100.8,4.9]
            try:
                with patch.object(jobs,'available',return_value=True):
                    self.assertEqual(req('/index.html')[0],200);self.assertEqual(req('/scripts/preview-grid.py')[0],404)
                    self.assertEqual(req('/__local-grid/prepare',{'box':box})[0],403)
                    self.assertEqual(req('/__local-grid/prepare',{'box':box},{**h,'Origin':'https://example.com'})[0],403)
                    self.assertEqual(req('/__local-grid/prepare',{'box':[100,4,102,6]},h)[0],400)
                    self.assertEqual(req('/__local-grid/prepare',{'box':box},h)[0],202);self.assertTrue(entered.wait(1))
                    self.assertEqual(req('/__local-grid/prepare',{'box':box},h)[0],409)
                    self.assertEqual(json.loads(req('/__local-grid/status')[1])['state'],'running');release.set()
                    for i in range(100):
                        if jobs.snapshot()['state']=='done':break
                        time.sleep(.01)
                    self.assertEqual(jobs.snapshot()['state'],'done');self.assertEqual(len(calls),1);self.assertEqual(calls[0][-4:],list(map(str,box)))
            finally:release.set();server.shutdown();server.server_close();t.join()
if __name__=='__main__':unittest.main()
