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
    subprocess.run(['git','apply',str(here/'contrast_economy.patch')],cwd=dst,check=True)
    for n,h in p['postimages'].items():assert hashlib.sha1(b'blob '+str(len((dst/n).read_bytes())).encode()+b'\0'+(dst/n).read_bytes()).hexdigest()==h
    (dst/'D42_BASELINE_C80.py').write_bytes(get(p['differential_preimage']));name='test_D42_COMMON_COHORT_ECONOMY.py';(dst/name).write_bytes((here/name).read_bytes());run(dst,[name,'test_C80_COMMON_COHORT_CONTRAST.py'])
