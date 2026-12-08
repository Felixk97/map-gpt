#!/usr/bin/env python3
"""Non-fail-fast, local release audit. Browser fixtures are simulations, not road certification."""
import argparse, concurrent.futures, json, pathlib, subprocess, sys, time
ROOT=pathlib.Path(__file__).resolve().parents[1]
FIXTURES=['rc10-extract.py','rc15-preview.py','rc19-extract.py','rc25-install.py','rc27-bootstrap.py','rc67-terrain.py','rc68-detail.py','rc69-dem.py','rc71-dem.py','rc72-terrain-data.py','rc74-fine-dem.py','rc75-roof-import.py','rc76-roof-import.py']
BROWSER=['rc58-paired-browser.py','rc57-walking-browser.py','rc56-access-browser.py','rc55-recovery-browser.py','rc53-guidance-browser.py','rc50-language-browser.py','rc49-gps-browser.py','rc46-rehearsal-browser.py','rc45-combined-browser.py','rc43-navigation-browser.py','rc43-vector-follow-browser.py','rc42-replacement-browser.py','rc41-shared-vector-browser.py','rc37-transfer-browser.py','rc34-stations-browser.py','rc31-startup-browser.py','rc31-native-browser.py','rc31-poi-browser.py','rc29-shell-browser.py','rc38-gps-browser.py','rc23-rehearsal-browser.py','rc21-fallback-browser.py','v89-gps-browser.py','v91-transit-stress.py','v86-driving-browser.py','rc4-language-browser.py','rc61-parking-browser.py','rc62-parking-journey-browser.py','rc63-moving-browser.py','rc63-parking-options-browser.py','rc77-map-browser.py','rc78-texture-browser.py']
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--report',type=pathlib.Path,default=pathlib.Path('extended-report.json'));p.add_argument('--jobs',type=int,default=2);p.add_argument('--no-browser',action='store_true');a=p.parse_args();report=a.report.resolve();report.parent.mkdir(parents=True,exist_ok=True);results={}
 def run(name,cmd):
  start=time.monotonic()
  try:
   r=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,timeout=90);log=r.stdout+'\n'+r.stderr;status='pass' if not r.returncode else 'blocked' if 'ERR_BLOCKED_BY_ADMINISTRATOR' in log else 'fail';return name,dict(status=status,exitCode=r.returncode,seconds=round(time.monotonic()-start,2),log=log[-6000:])
  except subprocess.TimeoutExpired:return name,dict(status='fail',reason='90-second test timeout')
  except OSError as e:return name,dict(status='blocked',reason=str(e))
 def record(result):
  name,data=result;results[name]=data;print(name,data['status'],flush=True);report.write_text(json.dumps({'release':json.loads((ROOT/'RELEASE_VERSION.json').read_text())['displayVersion'],'results':results,'fieldNavigationVerified':False},indent=2)+'\n')
 record(run('Node regressions',['node','--test',*map(str,sorted((ROOT/'tests').glob('*.test.js')))]));record(run('Public build',['node','scripts/stage-public.js']));record(run('Public integrity',['node','scripts/verify-public.js']));
 tasks=FIXTURES+([] if a.no_browser else BROWSER)
 with concurrent.futures.ThreadPoolExecutor(max_workers=max(1,min(a.jobs,4))) as pool:
  for f in concurrent.futures.as_completed([pool.submit(run,t,[sys.executable,'tests/'+t]) for t in tasks]):record(f.result())
 return 0 if all(r['status']=='pass' for r in results.values()) else 1
if __name__=='__main__':sys.exit(main())
