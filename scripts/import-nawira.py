"""Rebuild distributable, attributed JSON data from the user's Nawira CSV export."""
import csv,io,json,zipfile,sys,re
from pathlib import Path
z=zipfile.ZipFile(sys.argv[1]); out=Path(__file__).resolve().parents[1]/'data'/'nawira';out.mkdir(parents=True,exist_ok=True)
def rows(n):return list(csv.DictReader(io.TextIOWrapper(z.open('nawira-data/'+n+'.csv'),encoding='utf-8-sig')))
def pt(r,lat='lat',lon='lon'):
 try:return [round(float(r[lon]),6),round(float(r[lat]),6)]
 except (ValueError,KeyError,TypeError):return None
def save(n,d): (out/(n+'.json')).write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
fixed=[dict(id=r['plaza_id'],name=r['plaza'],highway=r['highway'],code=r['highway_code'],coord=pt(r),direction=r['charges_one_way'],rm=float(r['amount_rm']),source=r['source'],effective=r['effective'],verified=r['verified']=='yes') for r in rows('roads/toll_fares') if r['class']=='1' and pt(r) and r['amount_rm']!='']
closed=[dict(network=r['network'],a=r['from_plaza_id'],an=r['from_plaza'],ac=pt(r,'from_lat','from_lon'),b=r['to_plaza_id'],bn=r['to_plaza'],bc=pt(r,'to_lat','to_lon'),rm=float(r['amount_rm']),source=r['source'],effective=r['effective'],verified=r['verified']=='yes') for r in rows('roads/toll_fares_closed') if r['class']=='1' and pt(r,'from_lat','from_lon') and pt(r,'to_lat','to_lon') and r['amount_rm']!='']
save('tolls',{'date':'2026-11-25','fixed':fixed,'closed':closed,'booths':[pt(r) for r in rows('map/toll_booths') if pt(r)]})
city=rows('roads/city_hours'); holidays=rows('calendar/public_holidays');save('traffic',{'date':'2026-11-25','hours':city,'holidays':holidays,'festive':rows('roads/festive_days')})
# Keep data in independent licensed files, not mixed into application source.
poi={}
for k,n in [('fuel','map/fuel_stations'),('clinic','map/hospitals_and_clinics'),('parking','map/car_parks'),('ev','map/ev_chargers'),('rest','map/rest_areas'),('exits','map/highway_exits'),('camera','map/speed_cameras')]:
 poi[k]=[{'name':r.get('name') or r.get('brand') or r.get('operator') or ('Mapped speed camera' if k=='camera' else 'Unnamed '+k),'coord':pt(r),'detail':' · '.join(dict.fromkeys(x for x in [r.get('brand'),r.get('operator'),r.get('amenity'),r.get('ref'),('Mapped limit '+r['maxspeed']+' km/h') if r.get('maxspeed') else None] if x)),**({'direction':r.get('direction',''),'limit':r.get('maxspeed','')} if k=='camera' else {})} for r in rows(n) if pt(r)]
save('places',poi)
save('transit-stops',{'stops':[dict(name=r['name'],coord=pt(r),operator=r['operator'],feed=r['feed'],id=r['stop_id'],mode=r['mode']) for r in rows('transit/stops') if pt(r)],'routes':rows('transit/routes')});save('bus-waits',rows('transit/bus_waits'))
limits=[]
for r in rows('map/speed_limits'):
 try:
  coords=[[round(float(n),5) for n in p.strip().split()] for p in r['wkt'].removeprefix('LINESTRING(').removesuffix(')').split(',')]; v=int(r['kmh']);
  if len(coords)>1 and all(len(c)==2 for c in coords) and 0<v<=150:limits.append([v,r['name'],coords])
 except (ValueError,TypeError):pass
save('speed-limits',limits)
(out/'SOURCE-README.txt').write_bytes(z.read('nawira-data/README.txt'))
print('Data:',len(fixed),len(closed),len(limits),{k:len(v) for k,v in poi.items()})
