#!/usr/bin/env python3
"""Cumulative install from the extracted RC125 distribution. Preserve local data and browser origin."""
import argparse,json,pathlib,shutil,subprocess,sys,tempfile,hashlib
SOURCE=pathlib.Path(__file__).resolve().parents[1]
VERSION='1.0.0-rc.125'
def files(root):
    for p in sorted(root.rglob('*')):
        rel=p.relative_to(root)
        if not p.is_file() or p.is_symlink() or any(part in ('dist','__pycache__','.git','.grid-build','data-source','node_modules') for part in rel.parts) or rel.parts[0]=='data' or rel.parts[:2]==('assets','vendor'):continue
        yield p,rel

def install(root):
    root=root.resolve();meta=root/'RELEASE_VERSION.json';fresh=not root.exists()
    if root==SOURCE:raise ValueError('Extract the package separately from the application folder.')
    if not fresh:
        if not meta.is_file():raise ValueError('Target exists but is not a recognised application directory: '+str(root))
        current=json.loads(meta.read_text()).get('version')
        if current not in {f'1.0.0-rc.{n}' for n in range(18,126)}:raise ValueError('Unsupported installed version: '+str(current))
    if not shutil.which('node') and sys.platform=='darwin' and shutil.which('brew'):subprocess.run(['brew','install','node'],check=True)
    if not shutil.which('node'):raise ValueError('Node.js is required for preview and testing.')
    root.mkdir(parents=True,exist_ok=True)
    backup=pathlib.Path(tempfile.mkdtemp(prefix='marauders-rc125-backup-',dir=root.parent));changed=[]
    try:
        for p,rel in files(SOURCE):
            target=root/rel
            if not target.resolve().is_relative_to(root):raise ValueError('Unsafe existing target: '+str(rel))
            if target.exists():
                old=backup/rel;old.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(target,old)
            changed.append(rel);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
            if rel.as_posix()=='assets/grid-source.js' and (backup/rel).exists():
                import re
                cfg=re.search(r'const GRID_BASE_URL=("[^"\n]*");',(backup/rel).read_text())
                if cfg and cfg.group(1)!='""':target.write_text(target.read_text().replace('const GRID_BASE_URL="";',f'const GRID_BASE_URL={cfg.group(1)};'))
        if fresh:shutil.copytree(SOURCE/'data',root/'data',dirs_exist_ok=True)
        # Existing data is never copied or deleted. It may contain unpublished local sections.
        subprocess.run(['node','scripts/stage-public.js'],cwd=root,check=True)
        subprocess.run(['node','scripts/verify-public.js'],cwd=root,check=True)
    except BaseException:
        for rel in reversed(changed):
            target=root/rel;old=backup/rel
            if old.is_file():shutil.copy2(old,target)
            elif target.is_file():target.unlink()
        if not fresh:subprocess.run(['node','scripts/stage-public.js'],cwd=root,check=False)
        raise
    print('Source files backed up at:',backup,flush=True)
    return root

def vector_ready(manifest):
    try:
        m=json.loads(manifest.read_text());files=m['files'];required={'maplibre-gl.mjs','maplibre-gl-worker.mjs','maplibre-gl.css'}
        return m['version']=='6.4.1' and required.issubset(files) and len(files)<=32 and all(pathlib.Path(n).name==n and (manifest.parent/n).is_file() and (manifest.parent/n).stat().st_size==v['bytes'] and hashlib.sha256((manifest.parent/n).read_bytes()).hexdigest()==v['sha256'] for n,v in files.items())
    except (OSError,ValueError,KeyError,TypeError):return False

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--target',type=pathlib.Path,default=pathlib.Path.home()/'MaraudersMap-RC18');p.add_argument('--start',action='store_true',help='Start loopback preview after installation');p.add_argument('--no-source-setup',action='store_true',help='Skip optional source bootstrap');p.add_argument('--no-vector',action='store_true',help='Do not attempt optional npm installation');p.add_argument('--vector-archive',type=pathlib.Path,help='Local official MapLibre npm archive');p.add_argument('--source',type=pathlib.Path,help='Existing Malaysian PBF source');p.add_argument('--auto-terrain',action='store_true',help='Enable optional terrain downloads after reviewing Copernicus license');a=p.parse_args();root=install(a.target.expanduser())
    if not a.no_source_setup:
        print('Checking developer map source and dependencies…',flush=True)
        try:subprocess.run([sys.executable,'scripts/bootstrap-map-data.py',*(['--source',str(a.source.expanduser().resolve())] if a.source else [])],cwd=root,check=True)
        except (subprocess.SubprocessError,OSError):print('Source setup incomplete; existing downloaded maps remain available. Rerun bootstrap-map-data.py when connected.',flush=True)
    manifest=root/'assets/vendor/maplibre/manifest.json'
    if not a.no_vector and not vector_ready(manifest) and (a.vector_archive or shutil.which('npm')):
        print('Attempting optional local MapLibre installation (one time only if successful)…',flush=True)
        try:subprocess.run([sys.executable,'scripts/install-offline-maplibre.py',*(['--archive',str(a.vector_archive.expanduser().resolve())] if a.vector_archive else [])],cwd=root,check=True,timeout=200)
        except (subprocess.SubprocessError,OSError):print('Vector engine unavailable. Standard offline viewer remains available.',flush=True)
        else:subprocess.run(['node','scripts/stage-public.js'],cwd=root,check=True)
    print('RC125 installed. Start: cd '+str(root)+' && python3 scripts/preview-grid.py',flush=True)
    if a.start:subprocess.run([sys.executable,'scripts/preview-grid.py',*(['--auto-terrain'] if a.auto_terrain else [])],cwd=root,check=True)
if __name__=='__main__':main()
