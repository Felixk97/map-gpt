"""Private search bridge: quota, origin, validation and key isolation."""
import importlib.util, io, json, pathlib, threading, types
from unittest.mock import patch
root=pathlib.Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('preview',root/'scripts/preview-grid.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
q={'kind':'tips','query':'KLCC','center':[101.7,3.1]};server=types.SimpleNamespace(server_port=8001,amap_key='a'*32,amap_lock=threading.Lock(),amap_remaining=10,amap_search_remaining=20,amap_search_city='123456789')
def h(body=q,origin='http://127.0.0.1:8001',header='amap-search'):
    o=object.__new__(mod.Handler);o.server=server;raw=json.dumps(body).encode();o.headers={'Host':'127.0.0.1:8001','Origin':origin,'Content-Type':'application/json','Content-Length':str(len(raw)),'X-Marauder-Local':header};o.rfile=io.BytesIO(raw);o.json_response=lambda c,b:(c,b);return o
with patch.object(mod.subprocess,'run',return_value=types.SimpleNamespace(stdout='{"status":200,"body":{"features":[]}}')) as run:
    assert h(origin='https://evil.test').local_amap_search()[0]==403
    assert h(header='').local_amap_search()[0]==403
    assert h(body={**q,'center':[False,3.1]}).local_amap_search()[0]==400
    assert h(body={**q,'query':'x'}).local_amap_search()[0]==400
    assert run.call_count==0
    for bad in [{'kind':'around','center':[101.7,3.1],'category':'bad','radius':2000},{'kind':'around','center':[101.7,3.1],'category':'fuel','radius':True},{'kind':'reverse','center':[False,3.1]}]:assert h(body=bad).local_amap_search()[0]==400
    assert run.call_count==0
    assert h(body={'kind':'reverse','center':[101.7,3.1]}).local_amap_search()[0]==200
    assert h(body={'kind':'around','center':[101.7,3.1],'category':'fuel','radius':2000}).local_amap_search()[0]==200
    for _ in range(18):assert h().local_amap_search()[0]==200
    assert h().local_amap_search()[0]==429 and run.call_count==20 and server.amap_remaining==10
    for call in run.call_args_list:assert server.amap_key not in str(call.args) and server.amap_key not in call.kwargs['input']
print('PASS: reverse/nearby request validation, shared search quota, key isolation')
