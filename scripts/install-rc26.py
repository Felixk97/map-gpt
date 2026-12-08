#!/usr/bin/env python3
"""Cumulative install from the extracted RC26 distribution. Preserve local data and browser origin."""
import argparse,json,pathlib,shutil,subprocess,sys,tempfile
SOURCE=pathlib.Path(__file__).resolve().parents[1]
VERSION='1.0.0-rc.26'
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
        if current not in {f'1.0.0-rc.{n}' for n in range(18,27)}:raise ValueError('Unsupported installed version: '+str(current))
    if not shutil.which('node'):raise ValueError('Node.js is required for preview and testing.')
    root.mkdir(parents=True,exist_ok=True)
    backup=pathlib.Path(tempfile.mkdtemp(prefix='marauders-rc26-backup-',dir=root.parent));changed=[]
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

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--target',type=pathlib.Path,default=pathlib.Path.home()/'MaraudersMap-RC18');p.add_argument('--no-vector',action='store_true',help='Do not attempt optional npm installation');a=p.parse_args();root=install(a.target.expanduser())
    manifest=root/'assets/vendor/maplibre/manifest.json'
    if not a.no_vector and not manifest.is_file() and shutil.which('npm'):
        print('Attempting optional local MapLibre installation (one time only if successful)…',flush=True)
        try:subprocess.run([sys.executable,'scripts/install-offline-maplibre.py'],cwd=root,check=True,timeout=200)
        except (subprocess.SubprocessError,OSError):print('Vector engine unavailable. Standard offline viewer remains available.',flush=True)
        else:subprocess.run(['node','scripts/stage-public.js'],cwd=root,check=True)
    print('RC26 installed. Start: cd '+str(root)+' && python3 scripts/preview-grid.py',flush=True)
if __name__=='__main__':main()
