"""Actual D31 A66 selected cut, no D28/D29 patches, exact Git object reconstruction.
Usage python replay.py REPO [--official-z3]. Official option not executed by D31.
"""
import argparse, hashlib,json,os,pathlib,subprocess,sys,tempfile
HERE=pathlib.Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('repo');p.add_argument('--official-z3',action='store_true');args=p.parse_args();repo=pathlib.Path(args.repo).resolve();pins=json.loads((HERE/'source_pins.json').read_text())
if args.official_z3:pins.pop('z3.py')
with tempfile.TemporaryDirectory(prefix='cei-d31-') as d:
    dst=pathlib.Path(d)
    for n,h in pins.items():
        b=subprocess.check_output(['git','-C',str(repo),'cat-file','blob',h]);assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==h,(n,h);(dst/n).parent.mkdir(parents=True,exist_ok=True);(dst/n).write_bytes(b)
    opts=['-vv','-s','--durations=10','test_A66_CONTEXT_REENTRY.py','test_A64_CONTEXT_INQUIRY.py','test_continuing_reentry.py','test_C70_NATIVE_RETAINED_CONSTITUTION.py']
    cmd=[sys.executable,'-m','pytest',*opts] if args.official_z3 else [sys.executable,'-c','import C31_HORIZON_TEST_BRIDGE as b;b.install();import pytest;raise SystemExit(pytest.main('+repr(opts)+'))']
    print('verified',len(pins),'exact inputs',flush=True);subprocess.run(cmd,cwd=dst,env={**os.environ,'PYTHONPATH':str(dst),'PYTHONUNBUFFERED':'1'},check=True,timeout=420)
