#!/usr/bin/env python3
"""Install the pinned official MapLibre npm distribution locally, without npm lifecycle scripts."""
import argparse, hashlib, json, pathlib, shutil, subprocess, tarfile, tempfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
VERSION='6.4.1'
REQUIRED={'maplibre-gl.mjs','maplibre-gl-worker.mjs','maplibre-gl.css'}
def install(archive):
    target=ROOT/'assets'/'vendor'/'maplibre'; target.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as temp:
        staged=pathlib.Path(temp)/'package'; staged.mkdir(); files={}
        with tarfile.open(archive,'r:gz') as t:
            meta=json.load(t.extractfile('package/package.json'))
            if meta.get('name')!='maplibre-gl' or meta.get('version')!=VERSION: raise ValueError('Incorrect MapLibre package/version')
            for m in t.getmembers():
                p=pathlib.PurePosixPath(m.name)
                if not m.isfile():continue
                if len(p.parts)==3 and p.parts[:2]==('package','dist') and (p.name.endswith('.mjs') or p.name=='maplibre-gl.css') and p.name.startswith('maplibre-gl') and not '-dev.' in p.name:
                    if m.size>30_000_000:raise ValueError('Unexpected large asset')
                    data=t.extractfile(m).read();(staged/p.name).write_bytes(data);files[p.name]={'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
                elif len(p.parts)==2 and p.parts[0]=='package' and p.name.upper().startswith('LICENSE'):
                    (staged/p.name).write_bytes(t.extractfile(m).read())
        if not REQUIRED.issubset(files):raise ValueError('Required distribution assets missing')
        (staged/'manifest.json').write_text(json.dumps({'version':VERSION,'files':files},indent=2)+'\n')
        # Keep the old bundle if installing a new one fails before validation.
        old=pathlib.Path(temp)/'old'
        if target.exists():target.rename(old)
        try:staged.rename(target)
        except BaseException:
            if old.exists():old.rename(target)
            raise
    print('Installed local MapLibre',VERSION,'with',len(files),'assets. Prepare offline viewer in your browser before disconnecting.')
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--archive',type=pathlib.Path,help='Official npm tarball already downloaded');a=p.parse_args()
    if a.archive:install(a.archive);return
    with tempfile.TemporaryDirectory() as d:
        base=['npm','pack','maplibre-gl@'+VERSION,'--ignore-scripts','--registry=https://registry.npmjs.org','--pack-destination',d]
        try:subprocess.run(base+['--offline'],check=True,timeout=30)
        except (OSError,subprocess.SubprocessError):subprocess.run(base+['--fetch-retries=1','--fetch-timeout=25000'],check=True,timeout=90)
        install(pathlib.Path(d)/('maplibre-gl-'+VERSION+'.tgz'))
if __name__=='__main__':main()
