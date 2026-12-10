import pathlib, runpy, tempfile, unittest, zipfile
v=runpy.run_path(str(pathlib.Path(__file__).resolve().parents[1]/'verify-debug-apk.py'))
class ApkVerifier(unittest.TestCase):
    def test_workspace_contents(self):
        with tempfile.TemporaryDirectory() as d:
            root=pathlib.Path(d);workspace=root/'workspace';apk=root/'test.apk'
            for name in v['REQUIRED']:
                p=workspace/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(name.encode())
            def write(corrupt=False,extra=False):
                with zipfile.ZipFile(apk,'w') as z:
                    z.writestr('AndroidManifest.xml','fixture');z.writestr('classes.dex','fixture')
                    for n in v['REQUIRED']:z.writestr('assets/workspace/'+n,b'wrong' if corrupt and n==v['REQUIRED'][0] else n.encode())
                    if extra:z.writestr('assets/workspace/extra','extra')
            write();self.assertEqual(v['verify_workspace'](apk,workspace),len(v['REQUIRED']))
            write(corrupt=True);self.assertRaisesRegex(ValueError,'checksum',v['verify_workspace'],apk,workspace)
            write(extra=True);self.assertRaisesRegex(ValueError,'file list',v['verify_workspace'],apk,workspace)
    def test_badging(self):
        good="package: name='com.maraudersmap.navigation' versionCode='178' versionName='1.0 RC178'\nsdkVersion:'26'\ntargetSdkVersion:'35'\nlaunchable-activity: name='com.maraudersmap.navigation.MapHomeActivity' icon='res/mipmap/ic_launcher.xml'\napplication-icon-160:'res/mipmap/ic_launcher.xml'\napplication-debuggable"
        v['verify_badging'](good,178,'1.0 RC178')
        for bad in (good.replace('178','177'),good.replace('35','34'),good.replace('MapHomeActivity','Other'),good.replace('application-debuggable',''),good.replace('application-icon-160:','missing-icon-160:'),good+"\nuses-permission: name='android.permission.ACCESS_BACKGROUND_LOCATION'"):
            self.assertRaises(ValueError,v['verify_badging'],bad,178,'1.0 RC178')
if __name__=='__main__':unittest.main()
