import importlib.util, pathlib, tempfile
root=pathlib.Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('extract',root/'scripts/extract-region.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
with tempfile.TemporaryDirectory() as d:
    p=pathlib.Path(d)/'sample.osm';p.write_text('<osm><node id="1" lat="3.1" lon="101.7"><tag k="barrier" v="gate"/></node><node id="2" lat="3.101" lon="101.701"/><way id="3"><nd ref="1"/><nd ref="2"/><tag k="highway" v="residential"/></way><way id="4"><nd ref="1"/><nd ref="2"/><tag k="highway" v="primary"/></way><relation id="5"><member type="way" ref="3" role="from"/><member type="node" ref="1" role="via"/><member type="way" ref="4" role="to"/><tag k="type" v="restriction"/></relation></osm>')
    data=m.convert(p,'streets')['elements'];assert len([x for x in data if x['type']=='way'])==2;assert any(x['type']=='relation' for x in data);assert any(x['type']=='node' and x['tags'].get('barrier')=='gate' for x in data);assert len([x for x in m.convert(p,'regional')['elements'] if x['type']=='way'])==1
    p.write_text(p.read_text().replace('<nd ref="2"/>','<nd ref="9"/>'));try_failed=False
    try:m.convert(p,'streets')
    except ValueError:try_failed=True
    assert try_failed
    g=m.grid([101.6,3.0,101.8,3.2],8000);assert len(g)>1
print('Local OSM XML conversion, road filtering, restriction preservation, missing geometry rejection and grid planning passed.')
