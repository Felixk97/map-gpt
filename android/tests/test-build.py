import importlib.util, pathlib, unittest, xml.etree.ElementTree as ET, tempfile, hashlib, json, runpy
from unittest.mock import patch
root=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('build_release',root/'build-release.py');b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
class BuildChecks(unittest.TestCase):
    def test_keytool_match(self):self.assertTrue(b.check_fingerprint('SHA1: '+':'.join(b.EXPECTED[i:i+2] for i in range(0,40,2))))
    def test_apksigner_match(self):self.assertTrue(b.check_fingerprint('Signer #1 certificate SHA-1 digest: '+b.EXPECTED.lower()))
    def test_mismatch(self):self.assertFalse(b.check_fingerprint('SHA1: '+'0'*40))
    def test_compile_preflight_excludes_signing(self):
        with patch.object(b,'vector_ready',return_value=True), patch.object(b,'version_output',return_value=''), patch.object(b.shutil,'which',return_value=None):
            sdk=root/'nonexistent-sdk';key=root/'nonexistent-keystore'
            compile_checks=b.prerequisite_checks(sdk,key,'gradle',release=False)
            release_checks=b.prerequisite_checks(sdk,key,'gradle',release=True)
            self.assertFalse(any('keystore' in name for name,_,_ in compile_checks))
            self.assertFalse(next(ok for name,ok,_ in release_checks if 'keystore' in name))
            self.assertFalse(all(ok for _,ok,_ in compile_checks))
    def test_renderer_integrity(self):
        validate=runpy.run_path(str(root/'stage-offline.py'))['validate_vector_bundle']
        with tempfile.TemporaryDirectory() as d:
            vendor=pathlib.Path(d);files={}
            self.assertFalse(validate(vendor,True))
            for n in ('maplibre-gl.mjs','maplibre-gl-worker.mjs','maplibre-gl.css'):
                data=n.encode();(vendor/n).write_bytes(data);files[n]={'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
            (vendor/'manifest.json').write_text(json.dumps({'version':'6.4.1','files':files}))
            self.assertTrue(validate(vendor))
            (vendor/'maplibre-gl.mjs').write_bytes(b'corrupt')
            with self.assertRaises(ValueError):validate(vendor)
    def test_manifest(self):
        ns='{http://schemas.android.com/apk/res/android}';app=ET.parse(root/'app/src/main/AndroidManifest.xml').getroot().find('application')
        self.assertEqual(app.get(ns+'usesCleartextTraffic'),'false');self.assertEqual(app.get(ns+'allowBackup'),'false')
        self.assertEqual(app.find('meta-data').get(ns+'value'),'${amapKey}')
        self.assertEqual(app.find('activity').get(ns+'exported'),'false')
    def test_offline_components_private(self):
        ns='{http://schemas.android.com/apk/res/android}';app=ET.parse(root/'app/src/main/AndroidManifest.xml').getroot().find('application')
        for name in ('.OfflineHubActivity','.OfflineMapPreviewActivity','com.amap.api.maps.offlinemap.OfflineMapActivity'):
            component=next(a for a in app.findall('activity') if a.get(ns+'name')==name)
            self.assertEqual(component.get(ns+'exported'),'false');self.assertIsNone(component.find('intent-filter'))
    def test_offline_wiring(self):
        java=root/'app/src/main/java/com/maraudersmap/navigation'
        main=(java/'MainActivity.java').read_text();hub=(java/'OfflineHubActivity.java').read_text();preview=(java/'OfflineMapPreviewActivity.java').read_text()
        self.assertIn('openOfflineHub(target)',main)
        self.assertIn('OfflinePolicy.canOpenAmap(configured(),true,download,online(this))',hub)
        self.assertIn('OfflinePolicy.AREAS+"?select=1"',hub)
        self.assertIn('OfflinePolicy.ROUTES',hub)
        self.assertLess(hub.index('MapsInitializer.updatePrivacyAgree'),hub.index('startActivity(intent)'))
        for method in ('onCreate','onResume','onPause','onDestroy','onSaveInstanceState'):
            self.assertIn('view.'+method+'(',preview)
        self.assertNotIn('setMyLocationEnabled(true)',preview)
    def test_planner_recovery_requires_explicit_action(self):
        main=(root/'app/src/main/java/com/maraudersmap/navigation/MainActivity.java').read_text()
        self.assertIn('observer.evidence.planFailedBeforeStart()',main)
        self.assertIn('fallbackTarget=OfflinePolicy.localTarget(target)',main)
        self.assertIn('setPositiveButton("Open saved maps",(d,w)->{if(expireFallback()||fallbackReviewTime!=reviewTime||fallbackTarget!=target)return;openOfflineWorkspace(target);})',main)
        self.assertIn('observer.evidence.unfinishedDriving()',main)
        self.assertIn('expireFallback();connectionStatus();watchConnection();',main)
        self.assertIn('getPackageInfo(getPackageName(),0).versionName',main)
    def test_sdk_checked_initialisation_guards(self):
        java=root/'app/src/main/java/com/maraudersmap/navigation'
        callsites=[]
        for source in sorted(java.glob('*.java')):
            text=source.read_text()
            if 'AMapNavi.getInstance(' in text:
                callsites.append(source.name)
                self.assertIn('catch(Exception|LinkageError',text)
            self.assertNotIn('NaviSetting.updateCountryCode(',text)
        self.assertEqual(callsites,['SdkObserver.java','SimulationActivity.java'])
        for name in ('MainActivity.java','SimulationActivity.java'):
            self.assertIn('if(!SdkCountry.selectMalaysia())',(java/name).read_text())
        self.assertIn('android.webkit.CookieManager.getInstance()', (java/'OfflineWorkspaceActivity.java').read_text())
    def test_sdk_preflight_before_consent(self):
        java=root/'app/src/main/java/com/maraudersmap/navigation'
        main=(java/'MainActivity.java').read_text()
        self.assertLess(main.index('!OfflinePolicy.validKey(k)'),main.index('consentOpen=true;AlertDialog dialog='))
        self.assertLess(main.index('!SdkCountry.supportsMalaysia()'),main.index('consentOpen=true;AlertDialog dialog='))
        self.assertLess(main.index('NaviSetting.updatePrivacyAgree'),main.index('!SdkCountry.selectMalaysia()'))
    def test_map_first_launcher(self):
        ns='{http://schemas.android.com/apk/res/android}'
        app=ET.parse(root/'app/src/main/AndroidManifest.xml').getroot().find('application')
        activities={a.get(ns+'name'):a for a in app.findall('activity')}
        self.assertEqual(activities['.MapHomeActivity'].get(ns+'exported'),'true')
        self.assertEqual(activities['.MainActivity'].get(ns+'exported'),'false')
        self.assertIsNone(activities['.MainActivity'].find('intent-filter'))
        self.assertEqual(activities['.MapHomeActivity'].find('intent-filter/category').get(ns+'name'),'android.intent.category.LAUNCHER')
    def test_build_identity(self):self.assertIn("applicationId 'com.maraudersmap.navigation'",(root/'app/build.gradle').read_text())
if __name__=='__main__':unittest.main()
