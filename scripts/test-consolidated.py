#!/usr/bin/env python3
"""Run the current release's automated checks in one command; browser checks need Playwright and Chromium."""
import argparse,pathlib,subprocess,sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--browser',action='store_true',help='Include browser simulations; not live road certification');a=p.parse_args()
def run(args):
    print('\n>>> '+' '.join(str(x) for x in args),flush=True)
    subprocess.run(args,cwd=ROOT,check=True)
run(['node','--test',*sorted(str(x.relative_to(ROOT)) for x in (ROOT/'tests').glob('*.test.js'))])
run(['node','scripts/stage-public.js'])
for t in ['rc27-bootstrap.py','rc25-install.py','rc15-preview.py','rc19-extract.py']:
    run([sys.executable,'tests/'+t])
run(['node','scripts/verify-public.js'])
if a.browser:
    for t in ['rc129-amap-preview-browser.py','rc128-amap-explore-browser.py','rc127-amap-browser.py','rc122-cleanup-browser.py','rc58-paired-browser.py','rc57-walking-browser.py','rc56-access-browser.py','rc55-recovery-browser.py','rc53-guidance-browser.py','rc50-language-browser.py','rc49-gps-browser.py','rc46-rehearsal-browser.py','rc45-combined-browser.py','rc43-navigation-browser.py','rc43-vector-follow-browser.py','rc42-replacement-browser.py','rc41-shared-vector-browser.py','rc37-transfer-browser.py','rc34-stations-browser.py','rc31-startup-browser.py','rc31-native-browser.py','rc31-poi-browser.py','rc29-shell-browser.py','rc38-gps-browser.py','rc23-rehearsal-browser.py','rc21-fallback-browser.py','v89-gps-browser.py','v91-transit-stress.py','v86-driving-browser.py','rc4-language-browser.py']:
        run([sys.executable,'tests/'+t])
else: print('Browser simulations skipped. Add --browser to include them.')
print('All selected automated checks passed. Real provider, device GPS, voice and driving tests are separate.')
