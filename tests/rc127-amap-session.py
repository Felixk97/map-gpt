"""Session credentials are private loopback-only, no routing key in display response."""
import importlib.util,pathlib,types
root=pathlib.Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('preview',root/'scripts/preview-grid.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
server=types.SimpleNamespace(server_port=8001,amap_key='c'*32,amap_display=('a'*32,'b'*32))
def handler(origin='http://127.0.0.1:8001',host='127.0.0.1:8001',header='amap-display'):
 h=object.__new__(mod.Handler);h.server=server;h.headers={'Host':host,'Origin':origin,'X-Marauder-Local':header};h.json_response=lambda code,body:(code,body);return h
for h in [handler(origin='https://evil.example'),handler(host='evil.example'),handler(header=''),handler(origin='null')]:assert h.local_amap_display()[0]==403
status,body=handler().local_amap_display();assert status==200 and body=={'enabled':True,'key':'a'*32,'code':'b'*32};assert server.amap_key not in str(body)
server.amap_display=None;assert handler().local_amap_display()==(200,{'enabled':False})
print('PASS: authorised local display session, cross-origin rejection, disabled default, no routing key in response.')
