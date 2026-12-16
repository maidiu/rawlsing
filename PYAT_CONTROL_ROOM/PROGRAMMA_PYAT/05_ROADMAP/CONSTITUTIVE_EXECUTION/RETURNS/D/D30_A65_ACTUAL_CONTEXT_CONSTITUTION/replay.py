"""Replay exact A65 subset from a local Git object store; alternate bridge default."""
import argparse,hashlib,json,pathlib,subprocess,sys,tempfile
p=argparse.ArgumentParser();p.add_argument('repo');p.add_argument('--official-z3',action='store_true');args=p.parse_args()
repo=pathlib.Path(args.repo).resolve();pins=json.loads(pathlib.Path(__file__).with_name('source_pins.json').read_text())
if args.official_z3:pins.pop('z3.py')
suite=['test_A64_CONTEXT_INQUIRY.py','test_B52_RELATION_DISCOVERY.py','test_B53_MARGIN_INQUIRY.py','test_B54_BLOCK_PREDICTION.py','test_B55_CONCEPT_FRACTURES.py','test_C67_MATERIAL_DISCOVERY.py','test_C68_CONSTITUTIVE_INQUIRY.py','test_C69_CONTROL_CONSTITUTION.py','test_C70_CONSTITUTIVE_RECIPIENT.py','test_C70_NATIVE_RETAINED_CONSTITUTION.py','test_continuing_reentry.py']
with tempfile.TemporaryDirectory(prefix='cei-d30-') as t:
    dst=pathlib.Path(t)
    for n,h in pins.items():
        b=subprocess.check_output(['git','-C',str(repo),'cat-file','blob',h]);assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==h,n
        f=dst/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
    opts=['-vv','-s','--durations=20',*suite]
    cmd=[sys.executable,'-m','pytest',*opts] if args.official_z3 else [sys.executable,'-c','import C31_HORIZON_TEST_BRIDGE as b;b.install();import pytest;raise SystemExit(pytest.main('+repr(opts)+'))']
    subprocess.run(cmd,cwd=dst,check=True,timeout=420)
