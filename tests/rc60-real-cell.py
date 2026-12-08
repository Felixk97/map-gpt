#!/usr/bin/env python3
"""Assert the actual pilot extract includes mapped roads and buildings, not only an empty manifest."""
import pathlib,json,hashlib,argparse
p=argparse.ArgumentParser();p.add_argument("--require-terrain",action="store_true");args=p.parse_args()
ROOT=pathlib.Path(__file__).resolve().parents[1]
x,y=2033,62
index=json.loads((ROOT/f'data/grid-detail/b{x//10}-{y//10}.json').read_text())
pack=index['cells'][f'grid-{x}-{y}'];assert pack and pack['chunks'],'Pilot has no map data'
counts={'roads':0,'buildings':0,'heightOrLevels':0,'terrainSamples':0}
for c in pack['chunks']:
    assert c['mapDetailVersion']==2
    raw=(ROOT/'data/regions'/pack['id']/pack['revision']/(c['id']+'.json')).read_bytes()
    assert len(raw)==c['bytes'] and hashlib.sha256(raw).hexdigest()==c['sha256']
    for e in json.loads(raw)['elements']:
        t=e.get('tags',{});counts['terrainSamples']+=bool(t.get('natural')=='terrain_sample' and t.get('ele') and t.get('source'));counts['roads']+=bool(t.get('highway'));counts['buildings']+=bool(t.get('building'));counts['heightOrLevels']+=bool(t.get('building') and (t.get('height') or t.get('building:levels')))
assert counts['roads']>0 and counts['buildings']>0,counts
if args.require_terrain:assert counts['terrainSamples']>0,'Pilot has no attributed elevation samples'
print('PASS real detailed cell:',counts)
