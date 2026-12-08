import importlib.util, pathlib, tempfile, json
root=pathlib.Path(__file__).resolve().parents[1]
def load(name):
    spec=importlib.util.spec_from_file_location(name,root/'scripts'/f'{name}.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
m=load('terrain-contours');e=load('extract-region')
with tempfile.TemporaryDirectory() as t:
    p=pathlib.Path(t)/'b203-6.geojson';p.write_text(json.dumps({'type':'FeatureCollection','features':[{'type':'Feature','properties':{'elevation':25,'source':'synthetic DEM'},'geometry':{'type':'LineString','coordinates':[[101,3.1],[102,3.1]]}}]}));lines=m.read_block(p);assert len(lines)==1
    out=m.add_contours({'elements':[]},lines,[101.4,3,101.8,3.2]);g=out['elements'][0]['geometry'];assert abs(g[0]['lon']-101.4)<1e-9 and abs(g[-1]['lon']-101.8)<1e-9
    assert m.clip_segment([101,2],[102,2],[101.4,3,101.8,3.2]) is None
    d=json.loads(p.read_text());del d['features'][0]['properties']['source'];p.write_text(json.dumps(d))
    try:m.read_block(p)
    except ValueError:pass
    else:raise AssertionError('Missing source accepted')
    xml=pathlib.Path(t)/'fixture.osm';xml.write_text('<osm><node id="1" lat="3.1" lon="101.7"><tag k="natural" v="tree"/></node><node id="2" lat="3.2" lon="101.7"><tag k="natural" v="peak"/><tag k="ele" v="100"/></node><way id="3"><nd ref="1"/><nd ref="2"/><tag k="natural" v="tree_row"/></way></osm>');assert len(e.convert(xml,'detail')['elements'])==3;assert len(e.convert(xml,'streets')['elements'])==0
print('PASS: local contour import, clipping, attribution validation and mapped vegetation extraction')
