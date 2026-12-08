#!/usr/bin/env python3
"""One explicit live AMap Web Service test. Key is never saved or echoed."""
import argparse,getpass,os,pathlib,subprocess,sys,warnings
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--avoid-tolls',action='store_true');a=p.parse_args()
print('This sends one public Kuala Lumpur sample route to AMap and may consume API credit. No personal GPS coordinates are used.')
if not sys.stdin.isatty():sys.exit('Run in an interactive Terminal to enter the key privately.')
if input('Continue? [y/N] ').strip().lower()!='y':sys.exit('Cancelled; no request sent.')
with warnings.catch_warnings():
    warnings.simplefilter('error',getpass.GetPassWarning)
    try:key=getpass.getpass('AMap Web Service key (hidden): ').strip()
    except (getpass.GetPassWarning,EOFError):sys.exit('Secure key entry unavailable; cancelled.')
try:result=subprocess.run(['node',str(pathlib.Path(__file__).with_suffix('.js')),*(['--avoid-tolls'] if a.avoid_tolls else [])],env={**os.environ,'AMAP_API_KEY':key},check=False)
except OSError:sys.exit('Node.js is required.')
sys.exit(result.returncode)
