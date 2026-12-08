#!/usr/bin/env python3
"""Isolated real browser and real map acceptance. No existing browser or published map data is changed."""
import argparse, importlib.util, json, pathlib, shutil, subprocess, sys, tempfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--setup',action='store_true',help='Prepare optional local source and vector assets; may download large files')
    p.add_argument('--source',type=pathlib.Path,help='Use an existing official Malaysian PBF')
    p.add_argument('--vector-archive',type=pathlib.Path,help='Use the official pinned npm archive')
    p.add_argument('--dem-dir',type=pathlib.Path,help='Prepared attributed DEM directory; include terrain in the isolated pilot')
    p.add_argument('--report',type=pathlib.Path,default=pathlib.Path('acceptance-report.json'))
    a=p.parse_args();results={};report=a.report.expanduser().resolve()
    def step(name,cmd,cwd=ROOT,timeout=300):
        print('\n>>> '+name,flush=True)
        try:
            r=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True,timeout=timeout)
            print(r.stdout,end='',flush=True);print(r.stderr,end='',file=sys.stderr,flush=True)
            result={'status':'pass' if r.returncode==0 else 'blocked' if 'ERR_BLOCKED_BY_ADMINISTRATOR' in r.stderr else 'fail','exitCode':r.returncode,'log':(r.stdout+'\n'+r.stderr)[-20000:]}
        except (OSError,subprocess.TimeoutExpired) as e:result={'status':'blocked','reason':str(e)}
        results[name]=result;return result['status']=='pass'
    def block(name,reason):results[name]={'status':'blocked','reason':reason};print(name+': '+reason,flush=True)
    try:
        preview=load('preview',ROOT/'scripts/preview-grid.py');installer=load('installer',ROOT/'scripts/install-rc60.py')
        if a.setup:
            step('source setup',[sys.executable,'scripts/bootstrap-map-data.py',*(['--source',str(a.source.expanduser().resolve())] if a.source else [])],timeout=2400)
            if not installer.vector_ready(ROOT/'assets/vendor/maplibre/manifest.json'):
                step('vector setup',[sys.executable,'scripts/install-offline-maplibre.py',*(['--archive',str(a.vector_archive.expanduser().resolve())] if a.vector_archive else [])],timeout=200)
        source=preview.source_path(a.source);missing=preview.Jobs(source).missing();vector=installer.vector_ready(ROOT/'assets/vendor/maplibre/manifest.json')
        if not a.dem_dir:block('real Malaysian elevation','No prepared, attributed DEM directory supplied; run prepare-terrain-data.py and pass --dem-dir.')
        elif not a.dem_dir.is_dir():block('real Malaysian elevation','Provided DEM directory does not exist.')
        elif missing:block('real Malaysian elevation','Road source or extraction tools missing; cannot verify terrain in a real published cell.')
        with tempfile.TemporaryDirectory(prefix='marauders-acceptance-') as d:
            work=pathlib.Path(d)
            for name in ('assets','scripts','tests'):
                shutil.copytree(ROOT/name,work/name,ignore=shutil.ignore_patterns('__pycache__'))
            # Omit generated grids and packages: test a clean, real extraction, not previously published data.
            (work/'data').mkdir();shutil.copytree(ROOT/'data/nawira',work/'data/nawira');shutil.copy2(ROOT/'data/manifest.json',work/'data/manifest.json');(work/'data/regions').mkdir()
            for file in ROOT.iterdir():
                if file.is_file() and (file.suffix in ('.html','.webmanifest') or file.name in ('offline-worker.js','RELEASE_VERSION.json')):shutil.copy2(file,work/file.name)
            step('public build and preflight',['node','scripts/stage-public.js'],work)
            step('public integrity',['node','scripts/verify-public.js'],work)
            if missing:block('real Malaysian extraction','Missing: '+', '.join(missing))
            else:
                # Validate the input source and record its date before testing a real cell.
                if step('source validation',[sys.executable,'scripts/bootstrap-map-data.py','--source',str(source),'--no-download','--no-install-tools'],work):
                    # Direct publisher avoids conflicting with an existing local preview server.
                    if step('real Malaysian extraction',[sys.executable,'scripts/publish-map-grid.py','--source',str(source),'--bbox','101.67','3.12','101.68','3.13',*(['--dem-dir',str(a.dem_dir.resolve())] if a.dem_dir else [])],work,1800):
                        step('published cell integrity',['node','scripts/audit-grid-host.js'],work)
                        terrain_ok=step('real road and building content',[sys.executable,'tests/rc60-real-cell.py',*(['--require-terrain'] if a.dem_dir else [])],work)
                        if a.dem_dir:results['real Malaysian elevation']={'status':'pass' if terrain_ok else 'fail','reason':'Attributed elevation content checked in isolated pilot; not nationwide coverage.'}
                else:block('real Malaysian extraction','Source validation failed')
            step('real-origin offline reload',[sys.executable,'scripts/test-real-offline.py','--skip-vector'],work,300)
            if not vector:block('actual MapLibre rendering','Verified local vector engine absent')
            elif results['real-origin offline reload']['status']=='pass':
                # The strict rerun confirms that the vector stage was not skipped.
                step('actual MapLibre rendering',[sys.executable,'scripts/test-real-offline.py','--require-vector'],work,300)
            else:block('actual MapLibre rendering','Real-origin browser acceptance did not pass')
            if a.dem_dir and 'real Malaysian elevation' not in results:block('real Malaysian elevation','Pilot extraction or data verification did not complete.')
    except Exception as e:block('acceptance runner',str(e))
    finally:
        out={'release':json.loads((ROOT/'RELEASE_VERSION.json').read_text())['displayVersion'],'results':results,'fieldNavigationVerified':False,'notice':'Browser tests use synthetic saved data. Source extraction covers one small test cell, not nationwide coverage.'}
        report.parent.mkdir(parents=True,exist_ok=True);report.write_text(json.dumps(out,indent=2)+'\n');print('\nReport:',report,flush=True)
    return 0 if all(x['status']=='pass' for x in results.values()) and results else 1
if __name__=='__main__':sys.exit(main())
