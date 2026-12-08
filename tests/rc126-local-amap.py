"""Loopback bridge tests without socket or real credentials/provider calls."""
import importlib.util, io, json, pathlib, types, threading
from unittest.mock import patch
root=pathlib.Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('preview',root/'scripts/preview-grid.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
q={'mode':'drive','from':[101.7,3.1],'to':[101.71,3.11],'avoid':False,'excludes':[]}
server=types.SimpleNamespace(server_port=8001,amap_key='a'*32,amap_lock=threading.Lock(),amap_remaining=10)
def handler(origin='http://127.0.0.1:8001',body=q,host='127.0.0.1:8001'):
    h=object.__new__(mod.Handler);h.server=server;raw=json.dumps(body).encode();h.headers={'Host':host,'Origin':origin,'Content-Type':'application/json','Content-Length':str(len(raw))};h.rfile=io.BytesIO(raw);h.json_response=lambda code,body:(code,body);return h
with patch.object(mod.subprocess,'run',return_value=types.SimpleNamespace(stdout='{"status":200,"body":{"routes":[]}}')) as run:
    assert handler(origin='https://elsewhere.test').local_amap()[0]==403
    assert handler(host='bad.test').local_amap()[0]==403
    assert handler(body={**q,'mode':'walk'}).local_amap()[0]==400
    assert run.call_count==0
    for i in range(10):assert handler().local_amap()[0]==200
    assert handler().local_amap()[0]==429 and run.call_count==10
    for call in run.call_args_list:
        assert server.amap_key not in str(call.args) and server.amap_key not in call.kwargs['input']
server.amap_key=None
assert handler().local_amap()[0]==503
print('PASS: local bridge rejects cross-origin and invalid requests, enforces ten-attempt cap, disabled by default.')
