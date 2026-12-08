import importlib.util,json,pathlib,tempfile
root=pathlib.Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('detail',root/'scripts/geographic-detail.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
with tempfile.TemporaryDirectory() as d:
 p=pathlib.Path(d)/'b203-6.json';g={'id':'fixture','origin':[101.7,3.1],'step':.001,'source':'Synthetic DEM','heights':[[0,10],[20,None]]};p.write_text(json.dumps(g));points=m.grid(p);assert len(points)==3;raw={'elements':[]};m.add_grid(raw,points,[101.699,3.099,101.701,3.101]);assert len(raw['elements'])==3
 g['heights']=[[0,True],[20,None]];p.write_text(json.dumps(g))
 try:m.grid(p)
 except ValueError:pass
 else:raise AssertionError('Boolean height accepted')
 ring=[[101.7,3.1],[101.701,3.1],[101.701,3.101],[101.7,3.1]];p.write_text(json.dumps([{'wikidata':'Q42','source':'Synthetic survey','parts':[{'footprint':ring,'height':35,'base':5}]}]));models=m.models(p);parent={'type':'way','tags':{'building':'yes','wikidata':'Q42'},'geometry':[{'lon':x,'lat':y} for x,y in ring]};raw={'elements':[parent]};m.add_models(raw,models);assert len(raw['elements'])==2 and raw['elements'][1]['tags']['model:source']=='Synthetic survey';raw={'elements':[{'type':'way','tags':{'building':'yes','wikidata':'Q42'},'geometry':[{'lon':x+1,'lat':y} for x,y in ring]}]};m.add_models(raw,models);assert len(raw['elements'])==1
print('PASS: DEM no-data, validation, spatial clipping and attributed landmark parts')
