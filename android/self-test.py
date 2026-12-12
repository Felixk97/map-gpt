#!/usr/bin/env python3
"""Local synthetic regression checks; no API credentials or live navigation."""
import argparse, pathlib, shutil, subprocess, sys, tempfile
ROOT=pathlib.Path(__file__).resolve().parent.parent
ANDROID=ROOT/'android'; TESTS=ANDROID/'tests'
PURE=('Handoff','NativeRouteComparison','NativeRouteSearch','NavEvidence','OfflinePolicy','OfflineWorkspacePolicy','RecoveryReview','RouteComparisonJobs','RouteInput','SdkCountryMethod','MapHomePolicy','StartupBudget')
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--browser',action='store_true',help='Include Chromium simulations and full-origin storage test');a=p.parse_args()
    results=[]
    def run(name,args,blocked=()):
        print('\n=== '+name+' ===',flush=True)
        try:r=subprocess.run(args,cwd=ROOT,timeout=300);status='PASS' if r.returncode==0 else 'BLOCKED' if r.returncode in blocked else 'FAIL'
        except (OSError,subprocess.TimeoutExpired):status='FAIL'
        results.append((name,status));return status=='PASS'
    def skip(name,reason):
        print(name+': BLOCKED — '+reason,flush=True);results.append((name,'BLOCKED'))
    staged=run('Stage offline workspace',[sys.executable,str(ANDROID/'stage-offline.py'),'--allow-missing-vector'])
    run('Build configuration',[sys.executable,str(TESTS/'test-build.py')]);run('APK verifier fixtures',[sys.executable,str(TESTS/'test-apk-verifier.py')]);run('Workspace configuration',[sys.executable,str(TESTS/'test-workspace.py')])
    if shutil.which('node') and shutil.which('javac') and shutil.which('java'):
        tests=sorted((ROOT/'tests').glob('*.test.js'))+sorted(TESTS.glob('*.test.js'))+sorted(TESTS.glob('*.test.cjs'))
        if not staged:tests=[t for t in tests if t.name!='verified-resume.test.js'];skip('Verified resume tests','workspace staging failed')
        run('Node regression',['node','--test',*map(str,tests)])
    else:skip('Node regression','Node and JDK tools required for native parity fixtures')
    if shutil.which('javac') and shutil.which('java'):
        with tempfile.TemporaryDirectory(prefix='marauder-java-') as d:
            source=ANDROID/'app/src/main/java/com/maraudersmap/navigation';java_tests=sorted(TESTS.glob('*Test.java'))
            if run('Compile pure Java tests',['javac','-d',d,*[str(source/(n+'.java')) for n in PURE],*map(str,java_tests)]):
                for t in java_tests:run(t.stem,['java','-cp',d,'com.maraudersmap.navigation.'+t.stem])
    else:skip('Pure Java tests','JDK tools missing')
    if a.browser:
        try:import playwright.sync_api
        except ImportError:skip('Browser checks','install Playwright and a compatible Chromium')
        else:
            if staged:
                for name in ('workspace-ui-simulation.py','nav-lifecycle-simulation.py','vector-render-simulation.py','workspace-browser.py','map-home-browser.py','locate-permission-render-browser.py','route-sheet-browser.py','locate-route-browser.py','viewport-isolation-browser.py','native-permission-bridge-browser.py','compact-guidance-browser.py'):run(name,[sys.executable,str(TESTS/name)],blocked=(77,) if name=='workspace-browser.py' else ())
                run('Shared browser viewport',[sys.executable,str(ROOT/'tests/platform-viewport-browser.py')])
            else:skip('Browser checks','workspace staging failed')
    else:print('Browser checks not requested; use --browser to include.')
    print('\n=== Summary ===');[print(s+' '+n) for n,s in results]
    print('Android SDK compilation, physical WebView and live Amap coverage are separate checks. No live API calls requested.')
    return 1 if any(s=='FAIL' for _,s in results) else 77 if any(s=='BLOCKED' for _,s in results) else 0
if __name__=='__main__':sys.exit(main())
