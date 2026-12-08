#!/usr/bin/env python3
"""One-time developer setup. Existing valid source is reused; download is verified before promotion."""
import argparse, hashlib, pathlib, re, shutil, subprocess, sys, tempfile, json, os
ROOT=pathlib.Path(__file__).resolve().parents[1]
NAME='malaysia-singapore-brunei-latest.osm.pbf'
URL='https://download.geofabrik.de/asia/'+NAME

def digest(path):
    h=hashlib.md5(usedforsecurity=False)
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()

def validate(path,runner=subprocess.run):
    if not path.is_file() or path.stat().st_size==0:raise ValueError('Source is missing or empty: '+str(path))
    r=runner(['osmium','fileinfo','-g','header.option.osmosis_replication_timestamp',str(path)],check=True,capture_output=True,text=True,timeout=60)
    date=r.stdout.strip()[:10]
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}',date):raise ValueError('OSM source has no snapshot date')
    return date

def candidates(root,home):
    paths=[root/'data-source'/NAME,*(home/d/NAME for d in ('Downloads','Documents','Desktop'))]
    try:
        configured=pathlib.Path(json.loads((root/'data-source/source-config.json').read_text())['path'])
        if configured.is_absolute():paths.insert(0,configured)
    except (OSError,ValueError,KeyError,TypeError):pass
    return list(dict.fromkeys(paths))

def acquire(target,runner=subprocess.run):
    target.parent.mkdir(parents=True,exist_ok=True)
    if shutil.disk_usage(target.parent).free<1024**3:raise ValueError('At least 1 GB free disk space required for source download; map generation needs additional space.')
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        d=pathlib.Path(tmp);check=d/'checksum';payload=d/NAME
        def get(url,out):runner(['curl','--fail','--location','--retry','2','--connect-timeout','15','--max-time','1800','--output',str(out),url],check=True)
        get(URL+'.md5',check);match=re.fullmatch(r'([a-fA-F0-9]{32})\s+\*?'+re.escape(NAME),check.read_text().strip())
        if not match:raise ValueError('Unexpected Geofabrik checksum format')
        get(URL,payload)
        if digest(payload)!=match[1].lower():raise ValueError('Source checksum mismatch; source may have updated during download. Retry setup.')
        date=validate(payload,runner);payload.replace(target)
        return date

def setup(root=ROOT,home=pathlib.Path.home(),*,download=True,install_tools=True,explicit=None,runner=subprocess.run,which=shutil.which):
    missing=[n for n in ('node','osmium') if not which(n)]
    if missing and install_tools and sys.platform=='darwin' and which('brew'):
        runner(['brew','install',*('osmium-tool' if n=='osmium' else n for n in missing)],check=True)
    missing=[n for n in ('node','osmium') if not which(n)]
    if missing:raise ValueError('Missing dependencies: '+', '.join(missing)+'. Install with Homebrew, then rerun setup.')
    if explicit:
        path=explicit.expanduser().resolve();date=validate(path,runner)
    else:
        path=None
        for candidate in candidates(root,home):
            if not candidate.is_file():continue
            try:date=validate(candidate,runner);path=candidate.resolve();break
            except (OSError,ValueError,subprocess.SubprocessError) as e:print('Skipping invalid source:',candidate,e,flush=True)
        if path is None:
            if not download:raise ValueError('No valid local source; rerun with download enabled.')
            path=root/'data-source'/NAME;print('Downloading official OSM source (~242 MB; size varies).',flush=True);date=acquire(path,runner);path=path.resolve()
    config=root/'data-source'/'source-config.json';config.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w',dir=config.parent,delete=False) as f:json.dump({'path':str(path),'date':date},f);temp=pathlib.Path(f.name)
    temp.replace(config);print('Local map source ready:',path,'snapshot',date,flush=True);return path

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=pathlib.Path);p.add_argument('--no-download',action='store_true');p.add_argument('--no-install-tools',action='store_true');a=p.parse_args()
    try:setup(download=not a.no_download,install_tools=not a.no_install_tools,explicit=a.source)
    except (ValueError,OSError,subprocess.SubprocessError) as e:print('Map source setup incomplete:',e,file=sys.stderr);return 1
    return 0
if __name__=='__main__':sys.exit(main())
