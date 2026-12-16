"""Reconstruct exact source subset from Git object storage; no production writes."""
import os,sys,subprocess,tempfile,pathlib,json,hashlib
here=pathlib.Path(__file__).resolve().parent; repo=pathlib.Path(sys.argv[1]).resolve()
def get(h):
    b=subprocess.check_output(['git','-C',str(repo),'cat-file','blob',h]);assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==h,h;return b
def run(dst,tests,env=None,expected=0):
    opts=['-q',*tests];e={**os.environ,'PYTHONPATH':str(dst),**(env or {})}
    r=subprocess.run([sys.executable,'-c','import C31_HORIZON_TEST_BRIDGE as b;b.install();import pytest;raise SystemExit(pytest.main('+repr(opts)+'))'],cwd=dst,env=e,timeout=240)
    assert r.returncode==expected,r.returncode
with tempfile.TemporaryDirectory(prefix='cei-replay-') as t:
    dst=pathlib.Path(t);p=json.loads((here/'source_pins.json').read_text());pins=p.get('inputs',p)
    for n,h in pins.items():
        f=dst/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(get(h))
    subprocess.run(['git','apply','-'],input=get(p['D41_patch_blob']),cwd=dst,check=True)
    for n,h in p['D41_postimages'].items():assert hashlib.sha1(b'blob '+str(len((dst/n).read_bytes())).encode()+b'\0'+(dst/n).read_bytes()).hexdigest()==h
    subprocess.run(['git','apply','-'],input=get(p['D42_patch_blob']),cwd=dst,check=True)
    for n,h in p['D42_postimages'].items():assert hashlib.sha1(b'blob '+str(len((dst/n).read_bytes())).encode()+b'\0'+(dst/n).read_bytes()).hexdigest()==h
    name='test_D43_ACTUAL_COHORT_CONTINUATION.py';(dst/name).write_bytes((here/name).read_bytes());run(dst,[name])
