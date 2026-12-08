#!/usr/bin/env python3
"""Loopback-only developer preview. Never deploy this server to the internet."""
import importlib.util
import os, getpass, warnings, argparse, functools, http.server, json, math, pathlib, re, shutil, subprocess, sys, threading, mimetypes, hashlib
from urllib.parse import urlsplit
ROOT=pathlib.Path(__file__).resolve().parents[1]
mimetypes.add_type("text/javascript", ".mjs")
MAX_CELLS=600
DOMAIN=(99,0,120,8)
def validate_box(box):
    if not isinstance(box,list) or len(box)!=4 or any(type(v) not in (int,float) or not math.isfinite(v) for v in box):raise ValueError('Invalid rectangle.')
    w,s,e,n=box
    if not (99<=w<e<=120 and 0<=s<n<=8):raise ValueError('Outside Malaysia source envelope.')
    count=(math.ceil(e*20)-math.floor(w*20))*(math.ceil(n*20)-math.floor(s*20))
    if count>MAX_CELLS:raise ValueError(f'Local preparation is limited to {MAX_CELLS} cells per selection. Zoom in and retry.')
    return count
def terrain_directory(box, root=ROOT, runner=subprocess.run):
    # Include overlapping road sections outside the user rectangle. Bound all work to four DEM tiles.
    w,s,e,n=box
    padded=[max(99,w-.04),max(0,s-.04),min(120,e+.04),min(8,n+.04)]
    blocks=[math.floor(padded[0]*2),math.floor(padded[1]*2),math.ceil(padded[2]*2),math.ceil(padded[3]*2)]
    envelope=[v/2 for v in blocks]
    key=hashlib.sha256(json.dumps(blocks).encode()).hexdigest()[:16]
    out=root/'data-source'/'auto-terrain'/key
    manifest=out/'source-manifest.json'
    def ready():
        try:
            m=json.loads(manifest.read_text())
            return m['bbox']==envelope and m['intervals']==511 and m['blocks']>0 and len(list(out.glob('b*-*.json')))==m['blocks']
        except (OSError,ValueError,KeyError,TypeError):return False
    if not ready():
        if out.exists():raise ValueError('Incomplete terrain staging directory; inspect before retrying.')
        runner([sys.executable,str(root/'scripts/prepare-terrain-data.py'),'--bbox',*map(str,envelope),'--output',str(out),'--cache',str(root/'data-source'/'copernicus-glo30'),'--max-tiles','4','--intervals','511','--accept-license'],cwd=root,check=True,timeout=1800)
    if not ready():raise ValueError('Terrain preparation did not produce validated grids.')
    return out

class Jobs:
    def __init__(self,source,runner=subprocess.run,auto_terrain=False):self.source=source;self.runner=runner;self.auto_terrain=auto_terrain;self.lock=threading.Lock();self.state={'state':'idle'}
    def missing(self):return [name for name,ok in [('Malaysian PBF source file',self.source.is_file()),('Osmium',bool(shutil.which('osmium'))),('Node.js',bool(shutil.which('node')))] if not ok]
    def available(self):return not self.missing()
    def terrain_readiness(self):
        dem=ROOT/'data-source'/'terrain-dem'
        local=dem.is_dir() and any(dem.glob('b*-*.json'))
        missing=[n for n in ('rasterio','numpy') if importlib.util.find_spec(n) is None]
        if not shutil.which('curl'):missing.append('curl')
        return {'localGrid':local,'autoEnabled':self.auto_terrain,'missingDependencies':missing,'ready':local or (self.auto_terrain and not missing)}
    def snapshot(self):
        with self.lock:return dict(self.state)
    def start(self,box,require_terrain=False):
        count=validate_box(box)
        if not self.available():raise ValueError('Local PBF, Osmium and Node.js are required.')
        with self.lock:
            if self.state['state']=='running':raise RuntimeError('A map preparation job is already running.')
            self.state={'state':'running','box':box,'cells':count,'requireTerrain':require_terrain}
        threading.Thread(target=self.run,args=(box,require_terrain),daemon=True).start()
    def run(self,box,require_terrain=False):
        try:
            args=[sys.executable,str(ROOT/'scripts/publish-map-grid.py'),'--source',str(self.source),'--bbox',*map(str,box)]
            # Explicitly enabled developer option; manually prepared data takes precedence.
            dem=ROOT/'data-source'/'terrain-dem'
            terrain_state='not-requested'
            if dem.is_dir() and any(dem.glob('b*-*.json')):terrain_state='local-grid'
            elif self.auto_terrain:
                with self.lock:self.state.update(terrain='preparing')
                try:
                    dem=terrain_directory(box,runner=self.runner);terrain_state='prepared'
                except Exception as exc:
                    print('Optional terrain unavailable:',exc,flush=True);terrain_state='unavailable'
            if require_terrain and terrain_state not in ('local-grid','prepared'):
                with self.lock:self.state={'state':'failed','box':box,'requireTerrain':True,'terrain':terrain_state,'message':'Elevation unavailable. Enable automatic terrain preparation or provide local elevation grids. Existing map kept.'}
                return
            if terrain_state in ('local-grid','prepared'):args.extend(['--dem-dir',str(dem)])
            with self.lock:self.state.update(terrain=terrain_state)
            if self.runner is subprocess.run:
                with subprocess.Popen(args,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1) as proc:
                    for line in proc.stdout:
                        print(line,end='',flush=True)
                        m=re.fullmatch(r'GRID_PROGRESS (\d+) (\d+)\s*',line)
                        if m:
                            with self.lock:self.state.update(completedCells=int(m[1]),totalCells=int(m[2]))
                    result=subprocess.CompletedProcess(args,proc.wait())
            else:result=self.runner(args,cwd=ROOT,check=False)
            state={'state':'done' if result.returncode==0 else 'failed','box':box,'terrain':terrain_state,'message':'Grid prepared. Check coverage again.' if result.returncode==0 else 'Map preparation failed. See Terminal; completed cells are kept.'}
        except Exception:state={'state':'failed','box':box,'message':'Map preparation failed. See Terminal.'}
        with self.lock:self.state={**state,'requireTerrain':require_terrain}
class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(ROOT/'dist'),**kwargs)
    def valid_host(self):return self.headers.get('Host')==f'127.0.0.1:{self.server.server_port}'
    def json_response(self,code,body):
        raw=json.dumps(body).encode();self.send_response(code);self.send_header('Content-Type','application/json');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
    def do_GET(self):
        if not self.valid_host():return self.send_error(403)
        path=urlsplit(self.path).path
        if path=='/__local-grid/status':return self.json_response(200,{'available':self.server.jobs.available(),'maxCells':MAX_CELLS,'autoTerrain':self.server.jobs.auto_terrain,'terrainReadiness':self.server.jobs.terrain_readiness(),'missing':self.server.jobs.missing(),**self.server.jobs.snapshot()})
        return super().do_GET()
    def do_HEAD(self):
        if not self.valid_host():return self.send_error(403)
        return super().do_HEAD()
    def translate_path(self,path):
        p=urlsplit(path).path
        if re.fullmatch(r'/data/(?:grid(?:-detail)?/b\d+-\d+\.json|regions/grid-\d+-\d+/[a-f0-9]{64}/[a-z0-9-]+\.json)',p):
            f=ROOT/p[1:]
            if f.resolve().is_relative_to((ROOT/'data').resolve()):return str(f)
        return super().translate_path(path)
    def list_directory(self,path):return self.send_error(403,'Directory listing disabled')
    def local_amap_display(self):
        # Explicitly approved private browser test only. Never return routing credentials.
        if not self.valid_host() or self.headers.get('Origin')!=f'http://127.0.0.1:{self.server.server_port}' or self.headers.get('X-Marauder-Local')!='amap-display':return self.json_response(403,{'error':'Loopback requests only'})
        display=getattr(self.server,'amap_display',None)
        if not display:return self.json_response(200,{'enabled':False})
        return self.json_response(200,{'enabled':True,'key':display[0],'code':display[1]})
    def local_amap(self):
        if not self.valid_host() or self.headers.get('Origin')!=f'http://127.0.0.1:{self.server.server_port}' or self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.json_response(403,{'error':'Loopback requests only'})
        key=getattr(self.server,'amap_key',None)
        if not key:return self.json_response(503,{'error':'Local AMap routing not enabled'})
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=4096:raise ValueError()
            q=json.loads(self.rfile.read(length))
            def point(p):return isinstance(p,list) and len(p)==2 and all(type(v) in (int,float) and math.isfinite(v) for v in p) and 99<=p[0]<=120 and 0<=p[1]<=8
            if not isinstance(q,dict) or q.get('mode')!='drive' or not point(q.get('from')) or not point(q.get('to')) or type(q.get('avoid')) is not bool or q.get('excludes') not in (None,[]) or q.get('trafficCheck'):raise ValueError()
        except (ValueError,TypeError,OverflowError):return self.json_response(400,{'error':'Unsupported local AMap request'})
        with self.server.amap_lock:
            if self.server.amap_remaining<=0:return self.json_response(429,{'error':'Local AMap request limit reached'})
            self.server.amap_remaining-=1
        try:
            result=subprocess.run(['node',str(ROOT/'scripts/local-amap-route.js')],input=json.dumps(q),text=True,capture_output=True,timeout=10,env={**os.environ,'AMAP_API_KEY':key},check=True)
            r=json.loads(result.stdout);return self.json_response(r['status'],r['body'])
        except (OSError,ValueError,KeyError,subprocess.SubprocessError):return self.json_response(502,{'error':'Local AMap route unavailable'})
    def local_amap_search(self):
        if not self.valid_host() or self.headers.get('Origin')!=f'http://127.0.0.1:{self.server.server_port}' or self.headers.get('X-Marauder-Local')!='amap-search' or self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.json_response(403,{'error':'Loopback requests only'})
        key=getattr(self.server,'amap_key',None);city=getattr(self.server,'amap_search_city',None)
        if not key or not city:return self.json_response(503,{'error':'Local AMap search not enabled'})
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=4096:raise ValueError()
            q=json.loads(self.rfile.read(length))
            if not isinstance(q,dict) or q.get('kind') not in ('tips','place','geocode','reverse','around'):raise ValueError()
            if q['kind']=='around':
                if q.get('category') not in ('restaurant','fuel','parking','pharmacy','hospital') or type(q.get('radius')) is not int or not 100<=q['radius']<=5000:raise ValueError()
            elif q['kind']!='reverse' and (not isinstance(q.get('query'),str) or not 2<=len(q['query'].strip())<=len(q['query'])<=160 or any(ord(c)<32 or ord(c)==127 for c in q['query'])):raise ValueError()
            p=q.get('center')
            if not isinstance(p,list) or len(p)!=2 or not all(type(v) in (int,float) and math.isfinite(v) for v in p) or not (99<=p[0]<=120 and 0<=p[1]<=8):raise ValueError()
        except (ValueError,TypeError,OverflowError):return self.json_response(400,{'error':'Invalid local search'})
        with self.server.amap_lock:
            if self.server.amap_search_remaining<=0:return self.json_response(429,{'error':'Local AMap search limit reached'})
            self.server.amap_search_remaining-=1
        try:
            result=subprocess.run(['node',str(ROOT/'scripts/local-amap-search.js')],input=json.dumps(q),text=True,capture_output=True,timeout=6,env={**os.environ,'AMAP_API_KEY':key,'AMAP_SEARCH_CITY':city},check=True)
            r=json.loads(result.stdout);return self.json_response(r['status'],r['body'])
        except (OSError,ValueError,KeyError,subprocess.SubprocessError):return self.json_response(502,{'error':'Local AMap search unavailable'})
    def do_POST(self):
        if self.path=='/__local-grid/amap-search':return self.local_amap_search()
        if self.path=='/__local-grid/amap-display':return self.local_amap_display()
        if self.path=='/.netlify/functions/routing':return self.local_amap()
        if not self.valid_host() or self.headers.get('Origin')!=f'http://127.0.0.1:{self.server.server_port}' or self.headers.get('X-Marauder-Local')!='prepare':return self.send_error(403)
        if self.path!='/__local-grid/prepare':return self.send_error(404)
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=1024:raise ValueError('Invalid request size.')
            request=json.loads(self.rfile.read(length));box=request['box'];terrain=request.get('requireTerrain',False)
            if not isinstance(terrain,bool):raise ValueError('Invalid terrain request.')
            if terrain:self.server.jobs.start(box,True)
            else:self.server.jobs.start(box)
            return self.json_response(202,{'state':'running'})
        except RuntimeError as e:return self.json_response(409,{'message':str(e)})
        except (ValueError,KeyError,TypeError) as e:return self.json_response(400,{'message':str(e)})
def source_path(explicit=None):
    if explicit is not None:return explicit.expanduser().resolve()
    try:
        configured=pathlib.Path(json.loads((ROOT/'data-source/source-config.json').read_text())['path'])
        if configured.is_absolute() and configured.is_file():return configured.resolve()
    except (OSError,ValueError,KeyError,TypeError):pass
    name='malaysia-singapore-brunei-latest.osm.pbf' 
    candidates=[ROOT/'data-source'/name, pathlib.Path.home()/'Downloads'/name,pathlib.Path.home()/'Documents'/name,pathlib.Path.home()/'Desktop'/name]
    return next((p.resolve() for p in candidates if p.is_file()),candidates[1])
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=pathlib.Path,default=None);p.add_argument('--port',type=int,default=8001);p.add_argument('--auto-terrain',action='store_true',help='After reviewing Copernicus GLO-30 license, allow bounded elevation downloads during missing-area preparation');p.add_argument('--amap-test',action='store_true',help='Opt-in private routing bridge, at most 10 AMap requests per server run');p.add_argument('--amap-3d',action='store_true',help='With --amap-test: configure automatic AMap Explore and driving display for this private server session');p.add_argument('--amap-search-city',help='Opt-in private search with verified nine-digit overseas area code; 20 attempts per session');a=p.parse_args()
    key=None;display=None
    if a.amap_3d and not a.amap_test:p.error('--amap-3d requires --amap-test')
    if a.amap_search_city and (not a.amap_test or not re.fullmatch(r'[0-9]{9}',a.amap_search_city)):p.error('--amap-search-city requires --amap-test and a verified nine-digit area code')
    if a.amap_test:
        if not sys.stdin.isatty():sys.exit('Interactive Terminal required.')
        print('AMap test mode sends route coordinates to AMap and may consume credits (maximum 10 routing attempts per server run; map SDK use is separate).')
        if input('Confirm overseas authorisation and acceptable charges? [y/N] ').strip().lower()!='y':sys.exit('Cancelled.')
        with warnings.catch_warnings():
            warnings.simplefilter('error',getpass.GetPassWarning)
            try:key=getpass.getpass('AMap Web Service key (hidden): ').strip()
            except (getpass.GetPassWarning,EOFError):sys.exit('Secure key entry unavailable.')
        if not re.fullmatch(r'[a-fA-F0-9]{32}',key):sys.exit('Invalid key format.')
        if a.amap_search_city:
            print('AMap search sends typed search text, selected nearby categories and requested map center to AMap; up to 20 separate search attempts per session.')
            if input('Approve AMap search usage and applicable charges? [y/N] ').strip().lower()!='y':sys.exit('Cancelled.')
        if a.amap_3d:
            print('Automatic 3D uses domain-restricted test credentials in browser memory. Explore loads AMap on opening the map and sends map view coordinates to the provider. SDK usage is separate from the routing cap. No production proxy is configured.')
            if input('Approve automatic AMap Explore map and supported driving display? [y/N] ').strip().lower()!='y':sys.exit('Cancelled.')
            with warnings.catch_warnings():
                warnings.simplefilter('error',getpass.GetPassWarning)
                try:
                    jskey=getpass.getpass('AMap JavaScript API key (hidden): ').strip()
                    code=getpass.getpass('AMap JavaScript security code (hidden): ').strip()
                except (getpass.GetPassWarning,EOFError):sys.exit('Secure key entry unavailable.')
            if not all(re.fullmatch(r'[a-fA-F0-9]{32}',x) for x in (jskey,code)):sys.exit('Invalid display credential format.')
            display=(jskey,code)
    subprocess.run(['node',str(ROOT/'scripts/stage-public.js')],check=True,cwd=ROOT)
    jobs=Jobs(source_path(a.source),auto_terrain=a.auto_terrain)
    with http.server.ThreadingHTTPServer(('127.0.0.1',a.port),Handler) as server:
        server.jobs=jobs;server.amap_key=key;server.amap_display=display;server.amap_lock=threading.Lock();server.amap_remaining=10;server.amap_search_city=a.amap_search_city;server.amap_search_remaining=20;print('Map source:',jobs.source,flush=True);print(f'Local map preview: http://127.0.0.1:{a.port}/index.html',flush=True);print('Local grid preparation '+('available' if jobs.available() else 'unavailable: check PBF, Osmium and Node.js'),flush=True);server.serve_forever()
if __name__=='__main__':main()
