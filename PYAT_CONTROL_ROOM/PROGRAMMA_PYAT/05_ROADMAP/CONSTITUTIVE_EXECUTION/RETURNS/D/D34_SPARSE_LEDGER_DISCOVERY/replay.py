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
    name='test_D34_INCREMENTAL_LEDGER.py';(dst/name).write_bytes((here/name).read_bytes());(dst/'D34_BASELINE_C67.py').write_bytes(get(p['differential_preimage']))
    subprocess.run(['git','apply',str(here/'incremental_ledger.patch')],cwd=dst,check=True)
    for n,h in p['postimages'].items():assert hashlib.sha1(b'blob '+str(len((dst/n).read_bytes())).encode()+b'\0'+(dst/n).read_bytes()).hexdigest()==h
    run(dst,[name,'test_C67_MATERIAL_DISCOVERY.py','test_C68_CONSTITUTIVE_INQUIRY.py','test_C69_CONTROL_CONSTITUTION.py','test_C70_CONSTITUTIVE_RECIPIENT.py','test_C71_CONSTITUTIVE_REVISION.py','test_C72_HISTORICAL_FORMATION.py','test_C73_RELATIONAL_POSITIONS.py','test_C74_INTERPENETRATION.py'])
