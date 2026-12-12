#!/usr/bin/env bash
set -euo pipefail
apk="${1:?APK required}"
pkg=com.maraudersmap.navigation
mkdir -p smoke-logs
trap 'adb logcat -d -v threadtime > smoke-logs/logcat.txt || true; adb shell dumpsys activity activities > smoke-logs/activities.txt || true; adb exec-out screencap -p > smoke-logs/screen.png || true' EXIT
abis=$(adb shell getprop ro.product.cpu.abilist | tr -d '\r')
printf 'Emulator ABIs: %s\n' "$abis" | tee smoke-logs/abi.txt
python3 - "$apk" "$abis" <<'ABI'
import sys,zipfile
with zipfile.ZipFile(sys.argv[1]) as z:
    packaged={n.split('/')[1] for n in z.namelist() if n.startswith('lib/') and n.endswith('.so')}
reported=set(sys.argv[2].split(','))
print('Packaged native ABIs:', ', '.join(sorted(packaged)))
if packaged and not packaged.intersection(reported):
    raise SystemExit('ABI_UNSUPPORTED: emulator cannot install this ARM APK; Android version remains unverified.')
ABI
adb install -r "$apk"
# No location permission is granted by the test. Exercise repeated cold launches.
for attempt in 1 2; do
  adb shell am force-stop "$pkg"
  adb logcat -c
  adb shell am start -W -n "$pkg/.MapHomeActivity" | tee "smoke-logs/start-$attempt.txt"
  for i in $(seq 1 60); do
    adb logcat -d -s MarauderStartup:I AndroidRuntime:E > "smoke-logs/attempt-$attempt.txt"
    if grep -q 'STARTUP_RECOVERY' "smoke-logs/attempt-$attempt.txt"; then cat "smoke-logs/attempt-$attempt.txt"; exit 1; fi
    if grep -q 'HOME_READY RC190' "smoke-logs/attempt-$attempt.txt"; then break; fi
    sleep 1
  done
  grep -q 'HOME_READY RC190' "smoke-logs/attempt-$attempt.txt"
  sleep 3
  adb shell pidof "$pkg"
  adb shell dumpsys activity activities > "smoke-logs/activity-$attempt.txt"
  grep -E '(mResumedActivity|topResumedActivity).*com\.maraudersmap\.navigation/\.MapHomeActivity' "smoke-logs/activity-$attempt.txt"
  adb logcat -d -b crash > "smoke-logs/crash-$attempt.txt"
  if grep -q 'com.maraudersmap.navigation' "smoke-logs/crash-$attempt.txt"; then cat "smoke-logs/crash-$attempt.txt"; exit 1; fi
done
echo 'PASS: both installed-APK cold launches reached the map interface and remained foregrounded.'
