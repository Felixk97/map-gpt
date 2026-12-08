import importlib.util,json,pathlib,tempfile
root=pathlib.Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('detail',root/'scripts/geographic-detail.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
ring=[[101.7,3.1],[101.701,3.1],[101.701,3.101],[101.7,3.101],[101.7,3.1]]
with tempfile.TemporaryDirectory() as d:
 p=pathlib.Path(d)/'landmarks.json'
 for shape in ('gabled','hipped','dome'):
  part={'footprint':ring,'height':30,'base':4,'roofShape':shape,'roofHeight':8,'roofMaterial':'tile'}
  data=[{'wikidata':'Q42','source':'Synthetic model fixture','parts':[part]}];p.write_text(json.dumps(data));lib=m.models(p);raw={'elements':[{'type':'way','tags':{'building':'yes','wikidata':'Q42'},'geometry':[{'lon':x,'lat':y} for x,y in ring]}]};m.add_models(raw,lib);t=raw['elements'][1]['tags'];assert t['roof:height']=='8' and t['roof:shape']==shape
  for bad in [True,0,26,100,None]:
   part['roofHeight']=bad;p.write_text(json.dumps(data))
   try:m.models(p)
   except ValueError:pass
   else:raise AssertionError('Invalid roof accepted')
print('PASS: three new attributed roof shape imports and invalid height rejection')
