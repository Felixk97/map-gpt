#!/usr/bin/env python3
"""Non-destructive developer readiness report; checks dependencies and local assets, not field navigation."""
import hashlib,importlib.util,json,pathlib,shutil,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('preview',ROOT/'scripts/preview-grid.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
source=p.source_path();jobs=p.Jobs(source);vendor=ROOT/'assets/vendor/maplibre';engine=False
try:
    m=json.loads((vendor/'manifest.json').read_text());engine=m['version']=='6.4.1' and all(n in m['files'] for n in ['maplibre-gl.mjs','maplibre-gl-worker.mjs','maplibre-gl.css']) and all(pathlib.Path(n).name==n and (vendor/n).is_file() and (vendor/n).stat().st_size==info['bytes'] and hashlib.sha256((vendor/n).read_bytes()).hexdigest()==info['sha256'] for n,info in m['files'].items())
except (OSError,ValueError,KeyError,TypeError):pass
print(json.dumps({'sourcePath':str(source),'sourcePresent':source.is_file(),'missingPreparationDependencies':jobs.missing(),'localPreparationReady':jobs.available(),'vectorAssetsVerified':engine,'fieldNavigationVerified':False},indent=2),flush=True)
if shutil.which('node'):subprocess.run(['node','scripts/coverage-report.js'],cwd=ROOT,check=True)
