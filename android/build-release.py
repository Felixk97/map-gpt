#!/usr/bin/env python3
"""Build a private release APK using the registered Android certificate. Never persist credentials here."""
import argparse, getpass, os, pathlib, re, shutil, subprocess, sys, runpy
ROOT = pathlib.Path(__file__).resolve().parent
EXPECTED = '5575313F8017CE60CB3B62BDEA02D544D14B0779'

def normalized(value):
    return value.replace(':','').strip().upper()

def check_fingerprint(output, expected=EXPECTED):
    for match in re.finditer(r'(?:SHA1:|SHA-1 digest:)\s*([0-9A-Fa-f:]{40,59})',output):
        if normalized(match.group(1))==expected:
            return True
    return False

def version_output(cmd):
    try:
        result=subprocess.run(cmd,capture_output=True,text=True,timeout=20)
        return result.stdout+'\n'+result.stderr if result.returncode==0 else ''
    except (OSError,subprocess.TimeoutExpired):return ''

def vector_ready():
    # Use exactly the same integrity validation as asset staging, without writing files.
    try:
        check=runpy.run_path(str(ROOT/'stage-offline.py'))['validate_vector_bundle']
        return check(ROOT.parent/'assets/vendor/maplibre')
    except (OSError,ValueError,TypeError,KeyError,AttributeError):return False

def prerequisite_checks(sdk,keystore,gradle,release=True):
    checks=[
      ('Python 3.10+',sys.version_info >= (3,10),'Install Python 3.10 or newer.'),
      ('JDK tools (java, javac, keytool)',all(shutil.which(x) for x in ('java','javac','keytool')),'Install JDK 17 and add its bin directory to PATH.'),
      ('JDK 17 version',bool(re.search(r'version "17(?:[."]|$)',version_output(['java','-version']))),'On Mac: export JAVA_HOME=$(/usr/libexec/java_home -v 17); export PATH="$JAVA_HOME/bin:$PATH"'),
      ('Gradle 8.9 executable',bool(shutil.which(gradle)) and bool(re.search(r'(?m)^Gradle 8\.9(?:\s|$)',version_output([gradle,'--version']))),'Install Gradle 8.9 from https://gradle.org/releases/ or pass --gradle /path/to/gradle.'),
      ('Android SDK platform 35',(sdk/'platforms/android-35/android.jar').is_file(),'Install platforms;android-35 using Android SDK Manager.'),
      ('Android Build-Tools 35.0.0',(sdk/'build-tools/35.0.0/apksigner').is_file(),'Install build-tools;35.0.0 using Android SDK Manager.'),
      ('Local MapLibre bundle integrity',vector_ready(),'From package root: python3 scripts/install-offline-maplibre.py (or use a trusted official --archive).'),
    ]
    if release:checks.append(('Original external signing keystore present',keystore.is_file() and not keystore.is_relative_to(ROOT.parent),'Use the existing registered keystore; do not generate a replacement.'))
    return checks

def report_checks(checks):
    for name,ok,hint in checks:
        print(('Present: ' if ok else 'Missing or invalid: ')+name)
        if not ok:print('  '+hint)
    print('Tool and file checks only; SDK compatibility, certificate and rendering are separate. No API requests made.')
    return all(ok for _,ok,_ in checks)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--gradle',default='gradle',help='Gradle 8.9 executable path')
    parser.add_argument('--sdk',default=os.environ.get('ANDROID_HOME') or os.environ.get('ANDROID_SDK_ROOT') or str(pathlib.Path.home()/'Library/Android/sdk'))
    parser.add_argument('--keystore',default=str(pathlib.Path.home()/'MaraudersMap-Signing/marauders-release.jks'))
    modes=parser.add_mutually_exclusive_group()
    modes.add_argument('--check-only',action='store_true',help='Check local build prerequisites without prompting for secrets or building')
    modes.add_argument('--check-compile',action='store_true',help='Check compile prerequisites only, without signing files or secrets')
    modes.add_argument('--compile-only',action='store_true',help='Compile a debug APK with a dummy key, no release signing or live API access; do not use for navigation')
    parser.add_argument('--sdk-version',help='Optional Amap-approved Maven version override')
    a=parser.parse_args()
    sdk=pathlib.Path(a.sdk).expanduser().resolve(); keystore=pathlib.Path(a.keystore).expanduser().resolve()
    if a.check_only or a.check_compile:
        return 0 if report_checks(prerequisite_checks(sdk,keystore,a.gradle,release=a.check_only)) else 1
    if not report_checks(prerequisite_checks(sdk,keystore,a.gradle,release=not a.compile_only)):
        sys.exit('Build prerequisites incomplete. No credentials requested and no APK built.')
    if a.compile_only:
        if a.sdk_version and not re.fullmatch(r'[A-Za-z0-9_.-]{1,80}',a.sdk_version):sys.exit('Invalid SDK version.')
        gradle=shutil.which(a.gradle)
        if not gradle or not (sdk/'platforms/android-35/android.jar').is_file():sys.exit('Compile-only requires Gradle 8.9 and Android SDK platform 35.')
        if not all((ROOT.parent/'assets/vendor/maplibre'/f).is_file() for f in ('manifest.json','maplibre-gl.mjs','maplibre-gl-worker.mjs','maplibre-gl.css')):sys.exit('Install the pinned offline renderer first: python3 scripts/install-offline-maplibre.py')
        env=os.environ.copy()
        for name in ('MARAUDERS_ANDROID_AMAP_KEY','MARAUDERS_KEYSTORE','MARAUDERS_STORE_PASSWORD','MARAUDERS_KEY_PASSWORD'):env.pop(name,None)
        env.update(ANDROID_HOME=str(sdk),ANDROID_SDK_ROOT=str(sdk),MARAUDERS_ANDROID_AMAP_KEY='0'*32)
        cmd=[gradle,'--no-daemon','--no-configuration-cache','--console=plain','clean',':app:assembleDebug']
        if a.sdk_version:cmd.append('-PamapSdkVersion='+a.sdk_version)
        result=subprocess.run(cmd,cwd=ROOT,env=env)
        if result.returncode:sys.exit('Compile-only failed. No release APK verified.')
        apk=ROOT/'app/build/outputs/apk/debug/app-debug.apk'
        if not apk.is_file():sys.exit('Debug APK output missing.')
        print('Debug compile completed:',apk,'\nDummy API key. Not suitable for live navigation or release distribution.')
        return 0
    if not keystore.is_file():sys.exit('Signing keystore not found. Keep the original registered key; do not generate a replacement.')
    if keystore.is_relative_to(ROOT.parent):sys.exit('Keep the signing keystore outside this source project.')
    if not (sdk/'platforms/android-35/android.jar').is_file():sys.exit('Android SDK platform 35 is missing. See ANDROID_SETUP_RC168.md.')
    apksigner=sdk/'build-tools/35.0.0/apksigner'
    if not apksigner.is_file():sys.exit('Install Android SDK Build-Tools 35.0.0 first.')
    gradle=shutil.which(a.gradle);keytool=shutil.which('keytool')
    if not gradle or not keytool:sys.exit('Gradle 8.9 and JDK 17 are required.')
    if a.sdk_version and not re.fullmatch(r'[A-Za-z0-9_.-]{1,80}',a.sdk_version):sys.exit('Invalid SDK version.')
    if not (ROOT.parent/'assets/vendor/maplibre/manifest.json').is_file():sys.exit('Install the pinned offline engine first: python3 scripts/install-offline-maplibre.py (from package root).')
    if not sys.stdin.isatty():sys.exit('Run interactively in Terminal to enter credentials privately.')
    key=getpass.getpass('Amap Android SDK key (not the Web Service key): ').strip()
    if not re.fullmatch(r'[A-Za-z0-9]{32}',key) or key=='0'*32:sys.exit('A real Android SDK key is required for release.')
    store=getpass.getpass('Release keystore password: ')
    keypass=getpass.getpass('Release key password (Enter if same): ') or store
    if not store:sys.exit('Keystore password required.')
    env=os.environ.copy();env.update(ANDROID_HOME=str(sdk),ANDROID_SDK_ROOT=str(sdk),MARAUDERS_ANDROID_AMAP_KEY=key,MARAUDERS_KEYSTORE=str(keystore),MARAUDERS_STORE_PASSWORD=store,MARAUDERS_KEY_PASSWORD=keypass)
    out=subprocess.run([keytool,'-J-Duser.language=en','-J-Duser.country=US','-list','-v','-keystore',str(keystore),'-alias','maraudersmap','-storepass:env','MARAUDERS_STORE_PASSWORD'],env=env,text=True,capture_output=True)
    if out.returncode or not check_fingerprint(out.stdout):sys.exit('Signing certificate does not match the registered Amap Release SHA1, or keystore cannot be opened. No build started.')
    print('Registered Release SHA1 matches. Building privately; SDK download requires internet.',flush=True)
    # Avoid retaining a daemon or a configuration cache containing private input.
    cmd=[gradle,'--no-daemon','--no-configuration-cache','--console=plain','clean',':app:assembleRelease']
    if a.sdk_version:cmd.append('-PamapSdkVersion='+a.sdk_version)
    result=subprocess.run(cmd,cwd=ROOT,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    if result.returncode:sys.exit('Build failed. Check installed SDK/Gradle versions and Amap artifact availability. For debugging, use a dummy key in a separate debug build; do not publish private build logs.')
    apk=ROOT/'app/build/outputs/apk/release/app-release.apk'
    verify=subprocess.run([str(apksigner),'verify','--print-certs',str(apk)],text=True,capture_output=True)
    if verify.returncode or not check_fingerprint(verify.stdout):sys.exit('APK signature verification failed. Do not install this APK.')
    print('Signed APK verified:',apk)
    print('The Android API key is embedded in the APK manifest as required; do not publish a trial APK. No Web Service key or keystore is packaged.')
if __name__=='__main__': sys.exit(main())
