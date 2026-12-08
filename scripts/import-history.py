"""ODbL derivative of Nawira roads/road_times.csv, roads.csv and road_lines.csv.
Usage: python scripts/import-history.py original.zip
"""
import csv,io,json,zipfile,sys,math,base64,collections
from pathlib import Path
z=zipfile.ZipFile(sys.argv[1]); dest=Path(__file__).resolve().parents[1]/'data/nawira/history';dest.mkdir(parents=True,exist_ok=True)
def rows(n):return csv.DictReader(io.TextIOWrapper(z.open('nawira-data/roads/'+n+'.csv'),encoding='utf-8-sig'))
days=['Monday to Thursday','Friday','Saturday','Sunday or public holiday'];hours=[f'{i//4:02}:{i%4*15:02}' for i in range(96)]
roads={r['key']:[r['name'],round(float(r['readings']),1),bytearray(384)] for r in rows('roads') if float(r['readings'] or 0)>=5 and int(r['quarter_hours_known'] or 0)>=12}
for r in rows('road_times'):
 if r['key'] not in roads or r['day'] not in days:continue
 b=roads[r['key']][2];o=days.index(r['day'])*96
 for i,h in enumerate(hours):
  try:
   x=float(r[h]);b[o+i]=max(1,round(x*25)) if .2<=x<=10 else 0
  except (ValueError,TypeError):pass
tiles=collections.defaultdict(list);n=0
for r in rows('road_lines'):
 if r['key'] not in roads:continue
 name,readings,b=roads[r['key']]
 if not any(b):continue
 try:coords=[[round(float(x),6) for x in p.split()] for p in r['wkt'].removeprefix('LINESTRING(').removesuffix(')').split(',')]
 except ValueError:continue
 if len(coords)<2 or any(len(p)!=2 for p in coords):continue
 xs,ys=zip(*coords);x1,x2=math.floor(min(xs)*10),math.floor(max(xs)*10);y1,y2=math.floor(min(ys)*10),math.floor(max(ys)*10)
 if (x2-x1+1)*(y2-y1+1)>40:continue
 rec=[r['key'],name,readings,coords,base64.b64encode(b).decode()];n+=1
 for x in range(x1,x2+1):
  for y in range(y1,y2+1):tiles[f'{x}_{y}'].append(rec)
for k,records in tiles.items():(dest/(k+'.json')).write_text(json.dumps(records,separators=(',',':'),ensure_ascii=False))
(dest/'manifest.json').write_text(json.dumps({'date':'2026-11-25','roads':n,'tiles':sorted(tiles),'licence':'ODbL 1.0','source':'Nawira, © OpenStreetMap contributors','ratioScale':25}))
print(n,'roads',len(tiles),'tiles')
