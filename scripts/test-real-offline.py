#!/usr/bin/env python3
"""Run the real-origin offline acceptance fixture on an isolated loopback port.
Requires Playwright Chromium. Synthetic map content only; no existing browser data is touched.
"""
import argparse, pathlib, socket, subprocess, sys, tempfile, time, urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group();g.add_argument('--require-vector',action='store_true');g.add_argument('--skip-vector',action='store_true');args=p.parse_args()
    with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    with tempfile.TemporaryFile(mode='w+b') as log:
        server=subprocess.Popen([sys.executable,'scripts/preview-grid.py','--port',str(port)],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
        try:
            end=time.monotonic()+30
            while time.monotonic()<end:
                if server.poll() is not None:raise RuntimeError('Preview server exited')
                try:
                    with urllib.request.urlopen(f'http://127.0.0.1:{port}/offline-area.html',timeout=2) as r:
                        if r.status==200:break
                except OSError:time.sleep(.25)
            else:raise RuntimeError('Preview server not responding')
            result=subprocess.run([sys.executable,'tests/rc27-device-browser.py','--port',str(port),*(['--require-vector'] if args.require_vector else ['--skip-vector'] if args.skip_vector else [])],cwd=ROOT,capture_output=True,text=True,timeout=270)
            print(result.stdout,end='');print(result.stderr,end='',file=sys.stderr)
            if result.returncode and 'ERR_BLOCKED_BY_ADMINISTRATOR' in result.stderr:
                print('BLOCKED: browser policy rejected localhost before loading the application; no real-origin result.',file=sys.stderr);return 2
            return result.returncode
        except (RuntimeError,subprocess.TimeoutExpired) as e:
            print('INCOMPLETE:',e,file=sys.stderr);return 1
        finally:
            server.terminate()
            try:server.wait(timeout=5)
            except subprocess.TimeoutExpired:server.kill();server.wait()
            log.seek(0)
            if server.returncode not in (-15,0):print(log.read().decode(errors='replace'),file=sys.stderr)
if __name__=='__main__':sys.exit(main())
