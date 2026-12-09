#!/usr/bin/env python3
"""Verify the debug APK identity, signature and packaged offline workspace (no installation)."""
import argparse, hashlib, os, pathlib, re, subprocess, zipfile
ROOT=pathlib.Path(__file__).resolve().parent
PACKAGE='com.maraudersmap.navigation'
REQUIRED=('offline-area.html','offline-nav.html','assets/android-offline-workspace.js','assets/vendor/maplibre/maplibre-gl.mjs','assets/vendor/maplibre/maplibre-gl-worker.mjs','assets/vendor/maplibre/maplibre-gl.css','assets/vendor/maplibre/manifest.json','home/index.html','home/assets/android-map-home.js','home/assets/android-map-home.css','home/assets/vendor/maplibre/maplibre-gl.mjs')
def digest(stream):
    h=hashlib.sha256()
    for chunk in iter(lambda:stream.read(1024*1024),b''):h.update(chunk)
    return h.digest()
def verify_workspace(apk,workspace):
    with zipfile.ZipFile(apk) as z:
        names=z.namelist()
        if len(names)!=len(set(names)):raise ValueError('Duplicate APK entries')
        prefix='assets/workspace/'
        actual={n[len(prefix):] for n in names if n.startswith(prefix) and not n.endswith('/')}
        expected={p.relative_to(workspace).as_posix() for p in workspace.rglob('*') if p.is_file()}
        if not set(REQUIRED)<=expected:raise ValueError('Staged offline workspace incomplete')
        if actual!=expected:
            missing=sorted(expected-actual); extra=sorted(actual-expected)
            raise ValueError(f'APK workspace differs from staged file list: {len(missing)} missing {missing[:20]!r}; {len(extra)} extra {extra[:20]!r}')
        for name in sorted(expected):
            with z.open(prefix+name) as a,(workspace/name).open('rb') as b:
                if digest(a)!=digest(b):raise ValueError('APK workspace checksum mismatch: '+name)
        if 'AndroidManifest.xml' not in names or 'classes.dex' not in names:raise ValueError('Missing Android manifest or DEX')
    return len(expected)
def verify_badging(text,version_code,version_name):
    package=next((l for l in text.splitlines() if l.startswith('package: ')),'')
    fields=dict(re.findall(r"(\w+)='([^']*)'",package))
    if any(fields.get(k)!=v for k,v in {'name':PACKAGE,'versionCode':str(version_code),'versionName':version_name}.items()):raise ValueError('APK package/version mismatch')
    if "sdkVersion:'26'" not in text.splitlines() or "targetSdkVersion:'35'" not in text.splitlines():raise ValueError('APK SDK version mismatch')
    if not any(l.startswith('launchable-activity: name=\''+PACKAGE+'.MapHomeActivity\'') for l in text.splitlines()):raise ValueError('Expected launcher missing')
    if not any(l.startswith('application-icon-') and re.search(r":'[^']+'",l) for l in text.splitlines()):raise ValueError('Application launcher icon missing')
    if not any(l.startswith('application-debuggable') for l in text.splitlines()):raise ValueError('Expected debug build')
    if any('android.permission.ACCESS_BACKGROUND_LOCATION' in l for l in text.splitlines() if l.startswith('uses-permission')):raise ValueError('Unexpected background location permission')
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--apk',type=pathlib.Path,default=ROOT/'app/build/outputs/apk/debug/app-debug.apk');p.add_argument('--sdk',type=pathlib.Path,default=os.environ.get('ANDROID_HOME') or os.environ.get('ANDROID_SDK_ROOT'));a=p.parse_args()
    if a.sdk is None:p.error('Specify --sdk or ANDROID_HOME')
    gradle=(ROOT/'app/build.gradle').read_text();code=re.search(r'(?m)^\s*versionCode\s+(\d+)\s*$',gradle).group(1);name=re.search(r"(?m)^\s*versionName\s+'([^']+)'\s*$",gradle).group(1)
    tools=a.sdk/'build-tools/35.0.0';subprocess.run([str(tools/'apksigner'),'verify',str(a.apk)],check=True)
    badging=subprocess.check_output([str(tools/'aapt'),'dump','badging',str(a.apk)],text=True);verify_badging(badging,code,name)
    n=verify_workspace(a.apk,ROOT/'app/build/generated/offlineAssets/workspace');print(f'APK {name}: signature, identity, SDK, launcher, debug flag and {n} packaged offline files verified.')
if __name__=='__main__':main()
