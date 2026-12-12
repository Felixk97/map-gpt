import importlib.util,pathlib,unittest,xml.etree.ElementTree as ET,tempfile
ROOT=pathlib.Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('stage_offline',ROOT/'android/stage-offline.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
class WorkspaceTests(unittest.TestCase):
    def test_stage_and_scope(self):
        out=ROOT/'android/app/build/generated/testWorkspaceAssets';mod.stage(out,True);d=out/'workspace'
        self.assertTrue(all((d/p).is_file() for p in mod.PAGES));self.assertFalse((d/'index.html').exists());self.assertFalse((d/'offline-worker.js').exists());self.assertFalse((d/'android').exists());self.assertFalse((d/'netlify').exists())
        self.assertIn('initialDestination:nativeCoverage', (d/'assets/region-pack-ui.js').read_text());self.assertIn('AndroidOfflineWorkspace.onlineURL(fresh)',(d/'assets/offline-nav-ui.js').read_text());self.assertIn('appassets.androidplatform.net',(d/'assets/offline-init.js').read_text());self.assertIn('Bundled MapLibre engine unavailable',(d/'assets/maplibre-loader.js').read_text());self.assertNotIn('AndroidOfflineWorkspace',(ROOT/'assets/region-pack-ui.js').read_text())
    def test_planning_shortcuts(self):
        out=ROOT/'android/app/build/generated/testWorkspaceAssets';mod.stage(out,True);d=out/'workspace';html=(d/'offline-area.html').read_text();js=(d/'assets/regional-view.js').read_text()
        self.assertIn('id="regionUseGPSStart"',html);self.assertIn('id="regionSaveDrive"',html);self.assertIn('navigator.geolocation.getCurrentPosition',js);self.assertIn('token===routeJob',js);self.assertIn('AndroidOfflineWorkspace.drivingSnapshot',js);self.assertIn("location.href='./offline-nav.html#open='",js);self.assertNotIn('regionUseGPSStart',(ROOT/'offline-area.html').read_text())
    def test_download_handoff(self):
        out=ROOT/'android/app/build/generated/testWorkspaceAssets';mod.stage(out,True);d=out/'workspace';html=(d/'offline-area.html').read_text();js=(d/'assets/region-pack-ui.js').read_text();self.assertIn('id="regionAmapNext"',html);self.assertIn('AndroidOfflineWorkspace.downloadReviewState(downloadRecord',js);self.assertNotIn('regionAmapNext',(ROOT/'offline-area.html').read_text());src=(ROOT/'android/app/src/main/java/com/maraudersmap/navigation/OfflineWorkspaceActivity.java').read_text();self.assertIn('if(!downloadMode||!OfflineHubActivity.online(this))',src);self.assertIn('putExtra("amapNext",true)',src);self.assertIn('NOT automatically applied',src)
    def test_freshness_and_turn_distance_wiring(self):
        out=ROOT/'android/app/build/generated/testWorkspaceAssets';mod.stage(out,True);d=out/'workspace';js=(d/'assets/offline-nav-ui.js').read_text()
        self.assertIn('AndroidOfflineWorkspace.fixExpiryDelay(f)',js);self.assertIn('showTunnelEstimate();},expiry)',js);self.assertIn("distance.textContent=AndroidOfflineWorkspace.turnDistance(cue)",js);self.assertIn("distance.className='apk-turn-distance'",js)
        self.assertNotIn('AndroidOfflineWorkspace.fixExpiryDelay', (ROOT/'assets/offline-nav-ui.js').read_text())
    def test_integrated_map_guidance_wiring(self):
        out=ROOT/'android/app/build/generated/testWorkspaceAssets';mod.stage(out,True);d=out/'workspace';html=(d/'offline-area.html').read_text();view=(d/'assets/regional-view.js').read_text();vector=(d/'assets/regional-vector-panel.js').read_text()
        self.assertIn('id="apkMapGuidance"',html);self.assertIn('id="apkTerrainNext"',html);self.assertIn('AndroidOfflineWorkspace.mapGuidance(route,t,f,globalThis.OfflineNav)',view);self.assertIn('function resetTracking(){updateMapGuidance(null)',view);self.assertIn('prefer3D:initialRoute',view);self.assertIn('getGuidance?.()',vector);self.assertIn('toggle.checked=true;toggle.onchange?.()',vector);self.assertNotIn('apkMapGuidance',(ROOT/'offline-area.html').read_text())
    def test_rc152_controls(self):
        out=ROOT/'android/app/build/generated/testWorkspaceAssets';mod.stage(out,True);d=out/'workspace';v=(d/'assets/regional-vector-panel.js').read_text();r=(d/'assets/regional-view.js').read_text();p=(d/'assets/region-pack-ui.js').read_text()
        self.assertIn('apk-vector-follow',v);self.assertIn('getFollow:()=>follow',r);self.assertIn('if(watch===null)return;followControl.checked=!follow',r);self.assertIn('selectionToken!==selectionEpoch',p);self.assertIn('downloadRecord={id:ident(p)',p)
    def test_native_comparison_wiring(self):
        out=ROOT/'android/app/build/generated/testWorkspaceAssets';mod.stage(out,True);d=out/'workspace';view=(d/'assets/regional-view.js').read_text();worker=(d/'assets/regional-route-worker.js').read_text();src=(ROOT/'android/app/src/main/java/com/maraudersmap/navigation/OfflineWorkspaceActivity.java').read_text()
        self.assertIn('id="apkNativeCompare"', (d/'offline-area.html').read_text());self.assertIn('compareNative:!preserve',view);self.assertIn('route===r',view);self.assertIn('NativeGraphAdapter.comparison',worker);self.assertIn('const route=RegionalRoute.plan',worker);self.assertIn('createWebMessageChannel()',src);self.assertIn('Uri.parse("https://"+OfflineWorkspacePolicy.HOST)',src);self.assertIn('routeExecutor.shutdownNow()',src);self.assertIn('routeJobs.cancel(id)',src);self.assertIn('routeJobs.finish(job)',src);self.assertIn('job.cancelled()',src);self.assertNotIn('addJavascriptInterface',src);self.assertNotIn('apkNativeCompare',(ROOT/'offline-area.html').read_text())
    def test_foreground_gps_wiring(self):
        out=ROOT/'android/app/build/generated/testWorkspaceAssets';mod.stage(out,True);d=out/'workspace';view=(d/'assets/regional-view.js').read_text();src=(ROOT/'android/app/src/main/java/com/maraudersmap/navigation/OfflineWorkspaceActivity.java').read_text()
        self.assertIn('AndroidOfflineWorkspace.mapFixFresh(gps)',view);self.assertIn("window.addEventListener('marauder-native-resume',recheckForegroundGPS)",view);self.assertIn("window.removeEventListener('marauder-native-resume',recheckForegroundGPS)",view);self.assertIn('resetTracking();recovery?.lost();',view);self.assertIn("window.dispatchEvent(new Event('marauder-native-resume'))",src)
    def test_rc156_voice_and_review(self):
        out=ROOT/'android/app/build/generated/testWorkspaceAssets';mod.stage(out,True);d=out/'workspace';view=(d/'assets/regional-view.js').read_text();vector=(d/'assets/regional-vector-panel.js').read_text();src=(ROOT/'android/app/src/main/java/com/maraudersmap/navigation/OfflineWorkspaceActivity.java').read_text()
        self.assertIn('id="apkMapVoice"',(d/'offline-area.html').read_text());self.assertIn('AndroidOfflineWorkspace.mapVoiceGate()',view);self.assertIn('AndroidOfflineWorkspace.selectVoice',view);self.assertIn('apk-vector-voice',vector);self.assertIn('marauder-native-pause',view);self.assertIn('OfflineWorkspacePolicy.savedRouteReview',src);self.assertNotIn('restoreState(',src)
    def test_direct_map_online_review(self):
        out=ROOT/'android/app/build/generated/testWorkspaceAssets';mod.stage(out,True);d=out/'workspace';view=(d/'assets/regional-view.js').read_text();vector=(d/'assets/regional-vector-panel.js').read_text()
        self.assertIn('id="apkOnlineReview"', (d/'offline-area.html').read_text());self.assertIn('apkSelectedReview(true)',view);self.assertIn('watch!==null||rehearsalPoint||railPreview',view);self.assertIn('AndroidOfflineWorkspace.onlineReviewAvailable()',view);self.assertIn('apk-vector-online',vector);self.assertNotIn('apkOnlineReview',(ROOT/'offline-area.html').read_text())
    def test_rc163_render_and_foreground(self):
        out=ROOT/'android/app/build/generated/testWorkspaceAssets';mod.stage(out,True);d=out/'workspace';view=(d/'assets/regional-view.js').read_text();vector=(d/'assets/regional-vector-panel.js').read_text();src=(ROOT/'android/app/src/main/java/com/maraudersmap/navigation/OfflineWorkspaceActivity.java').read_text()
        self.assertIn('if(!vectorPanel?.isActive())draw()',view);self.assertIn('onStandardView:schedule',view);self.assertIn('if(wasActive&&!closed)onStandardView?.()',vector);self.assertIn('currentHighlight!==lastHighlight',vector);self.assertIn('if(!foreground||port!=routePort',src);self.assertIn('foreground=false;stopWatch()',src);self.assertIn('foreground=true;',src)
    def test_rc172_android_layout_resources(self):
        ns='{http://schemas.android.com/apk/res/android}'
        manifest=ET.parse(ROOT/'android/app/src/main/AndroidManifest.xml').getroot()
        app=manifest.find('application')
        self.assertEqual(app.get(ns+'icon'),'@mipmap/ic_launcher')
        self.assertEqual(app.get(ns+'roundIcon'),'@mipmap/ic_launcher_round')
        res=ROOT/'android/app/src/main/res'
        for name in ('ic_launcher','ic_launcher_round'):
            icon=ET.parse(res/'mipmap-anydpi-v26'/f'{name}.xml').getroot()
            self.assertEqual(icon.tag,'adaptive-icon')
            self.assertEqual(icon.find('foreground').get(ns+'drawable'),'@drawable/ic_map_foreground')
        native=(ROOT/'android/app/src/main/java/com/maraudersmap/navigation/MapHomeActivity.java').read_text()
        self.assertIn('setDecorFitsSystemWindows(false)',native)
        self.assertIn('root.setOnApplyWindowInsetsListener',native)
        self.assertIn('WindowInsets.Type.displayCutout()',native)
        self.assertIn('setContentView(root)',native)
        self.assertIn('root.post(',native)
        self.assertIn('onRenderProcessGone',native)
        self.assertIn('STARTUP_RECOVERY',native)
        self.assertIn('HOME_READY RC190',native)
        self.assertIn('startupBudget.pause(',native)
        self.assertIn('startupBudget.resume(',native)
        self.assertIn('if(v!=web||recovery)return true;',native)
        self.assertIn('if(!hasPreciseLocation())',native)
        self.assertNotIn('OfflineHubActivity.online(this)',native)
        self.assertNotIn('clearCache(',native)
        self.assertNotIn('clearHistory(',native)
        self.assertIn('Math.max(bars.bottom,ime.bottom)',native)
        self.assertNotIn('web.setOnApplyWindowInsetsListener',native)
        self.assertIn('MapHomePolicy.locationRequestToken(url)',native)
        self.assertIn('requestLocationPermission()',native)
        self.assertIn('locationPermissionResult(',native)
        self.assertIn('clearLocationDecision()',native)
        self.assertIn('reportKeyboard()',native)
    def test_map_first_home(self):
        out=ROOT/'android/app/build/generated/testWorkspaceAssets';mod.stage(out,True);d=out/'workspace/home'
        html=(d/'index.html').read_text()
        self.assertNotIn('platform-viewport.js',html)
        self.assertNotIn('platform-viewport.css',html)
        self.assertIn('platform-viewport.js',(ROOT/'index.html').read_text())
        self.assertIn('platform-viewport.css',(ROOT/'index.html').read_text())
        self.assertIn('1.0 RC190',html)
        self.assertIn('isNativeAndroid(w.navigator.userAgent)',(d/'assets/android-map-home.js').read_text());self.assertIn('android-map-home.js',html);self.assertIn('androidGpsFallback',html)
        self.assertNotIn("if(navigator.onLine===false&&!ready)fail('Internet connection lost');",html)
        self.assertIn("No usable cached map frame",html)
        self.assertIn("navigator.onLine===false?5000:35000",html)
        self.assertIn('if(false&&window.AndroidHandoff?.eligible',html)
        self.assertNotIn('service.register(', (d/'assets/offline-init.js').read_text())
        self.assertIn('Bundled map engine unavailable',(d/'assets/maplibre-loader.js').read_text())
    def test_stage_guard(self):
        with self.assertRaises(ValueError):mod.stage(ROOT/'assets',True)
    def test_manifest_private(self):
        ns='{http://schemas.android.com/apk/res/android}';root=ET.parse(ROOT/'android/app/src/main/AndroidManifest.xml').getroot();a=next(x for x in root.find('application').findall('activity') if x.get(ns+'name')=='.OfflineWorkspaceActivity');self.assertEqual(a.get(ns+'exported'),'false');self.assertIsNone(a.find('intent-filter'))
    def test_security_wiring(self):
        src=(ROOT/'android/app/src/main/java/com/maraudersmap/navigation/OfflineWorkspaceActivity.java').read_text();self.assertIn('setAllowFileAccess(false)',src);self.assertIn('setAllowContentAccess(false)',src);self.assertIn('setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW)',src);self.assertIn('setInstanceFollowRedirects(false)',src);self.assertNotIn('addJavascriptInterface',src);self.assertIn('OfflineWorkspacePolicy.publicData(path)',src);self.assertIn('OfflineWorkspacePolicy.overpass(url)',src);self.assertIn('OfflineWorkspacePolicy.onlineReview(',src);self.assertIn('finishGeo(false)',src)
    def test_build_wiring(self):
        src=(ROOT/'android/app/build.gradle').read_text();self.assertIn("versionName '1.0 RC190'",src);self.assertIn('stageOfflineWorkspace',src);self.assertIn('sourceSets.main.assets.srcDir(offlineAssets)',src);self.assertIn('dependsOn',src)
if __name__=='__main__':unittest.main()
