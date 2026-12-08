#!/usr/bin/env python3
"""Actual local preparation test; requires source and Osmium, not a simulated publisher. Run in a separate checkout."""
import json, time, urllib.request, subprocess, pathlib, argparse
ROOT=pathlib.Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--port',type=int,default=8001);p.add_argument('--timeout',type=int,default=1800);a=p.parse_args();base=f'http://127.0.0.1:{a.port}'
# One small central Kuala Lumpur grid cell, not a preset user download area.
box=[101.67,3.12,101.68,3.13]
def req(path,body=None):
    headers={'Origin':base,'X-Marauder-Local':'prepare','Content-Type':'application/json'} if body is not None else {}
    with urllib.request.urlopen(urllib.request.Request(base+path,data=json.dumps(body).encode() if body is not None else None,headers=headers),timeout=30) as r:return json.load(r)
s=req('/__local-grid/status');assert s['available'],s
req('/__local-grid/prepare',{'box':box});deadline=time.monotonic()+a.timeout
while True:
    s=req('/__local-grid/status');print(json.dumps(s),flush=True)
    if s['state']=='done':break
    if s['state']!='running' or time.monotonic()>deadline:raise RuntimeError('Actual preparation failed or timed out: '+str(s))
    time.sleep(3)
x,y=2033,62;index=req(f'/data/grid-detail/b{x//10}-{y//10}.json');pack=index['cells'][f'grid-{x}-{y}'];assert pack and pack['chunks'], 'No map in test cell'
counts={'roads':0,'buildings':0,'heights':0}
import hashlib
for c in pack['chunks']:
    assert c['mapDetailVersion']==2
    with urllib.request.urlopen(base+f"/data/regions/{pack['id']}/{pack['revision']}/{c['id']}.json",timeout=30) as r:raw=r.read()
    assert len(raw)==c['bytes'] and hashlib.sha256(raw).hexdigest()==c['sha256']
    for e in json.loads(raw)['elements']:
        t=e.get('tags',{});counts['roads']+=bool(t.get('highway'));counts['buildings']+=bool(t.get('building'));counts['heights']+=bool(t.get('building') and (t.get('height') or t.get('building:levels')))
assert counts['roads']>0 and counts['buildings']>0,counts
print('PASS real detailed cell:',counts,flush=True)
subprocess.run(['node','scripts/audit-grid-host.js'],cwd=ROOT,check=True)
