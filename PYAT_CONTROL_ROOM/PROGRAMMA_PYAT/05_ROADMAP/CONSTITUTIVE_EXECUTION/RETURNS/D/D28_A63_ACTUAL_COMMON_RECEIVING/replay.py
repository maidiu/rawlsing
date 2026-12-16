"""Reconstruct exact selected cut from Git blob storage; no checkout changes.
Usage: python replay.py REPO A61|A62|A63 [--official-z3]
A61 inherited revocation checks intentionally red; A62/A63 test-only corrected.
Requires all exact referenced Git objects and pytest; official-z3 not run here.
"""
import argparse, hashlib, json, pathlib, os, subprocess, sys, tempfile
HERE=pathlib.Path(__file__).resolve().parent
p=argparse.ArgumentParser(); p.add_argument('repo'); p.add_argument('cut',choices=['A61','A62','A63']); p.add_argument('--official-z3',action='store_true'); args=p.parse_args()
repo=pathlib.Path(args.repo).resolve(); pins=json.loads((HERE/'source_pins.json').read_text()); names=dict(pins['A61'])
if args.cut!='A61':
    delta=pins['from_A61'][args.cut]; names.update(delta['changed']); [names.pop(k) for k in delta['removed']]
if args.official_z3: names.pop('z3.py')
def blob(data): return hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()
with tempfile.TemporaryDirectory(prefix='cei-d28-') as d:
    dst=pathlib.Path(d)
    for n,h in names.items():
        b=subprocess.check_output(['git','-C',str(repo),'cat-file','blob',h]); assert blob(b)==h,(n,h); (dst/n).parent.mkdir(parents=True,exist_ok=True); (dst/n).write_bytes(b)
    if args.cut!='A61':
        subprocess.run(['git','apply','--check',str(HERE/'receiving_tests.patch')],cwd=dst,check=True)
        subprocess.run(['git','apply',str(HERE/'receiving_tests.patch')],cwd=dst,check=True)
        for n,h in pins['test_postimages'].items(): assert blob((dst/n).read_bytes())==h,(n,h)
    suite=['test_d25_c62_retained_compact.py','test_A58_retained_itinerary_courses.py']
    if args.cut=='A63': suite+=['test_C64_REPLAYED_PROSPECTIVE_SUCCESSION.py','test_C56_NATIVE_WORLD_MATERIAL.py','test_C60_NATIVE_OBSERVED_SUCCESSION.py','test_d23_retained_quotient.py','test_continuing_reentry.py','test_actual_shared_read.py','test_actual_history_recipient.py','test_D27_I07_SCOPE_ECONOMY.py']
    opts=['-vv','-s','--durations=20']+suite
    cmd=[sys.executable,'-m','pytest',*opts] if args.official_z3 else [sys.executable,'-c','import C31_HORIZON_TEST_BRIDGE as b;b.install();import pytest;raise SystemExit(pytest.main('+repr(opts)+'))']
    print('verified',len(names),'input blobs;',args.cut,pins['code_heads'][args.cut],flush=True)
    result=subprocess.run(cmd,cwd=dst,env={**os.environ,'PYTHONPATH':str(dst),'PYTHONUNBUFFERED':'1'},capture_output=True,text=True,timeout=420)
    print(result.stdout,result.stderr,flush=True)
    if args.cut=='A61':
        if result.returncode!=1 or '2 failed' not in result.stdout or result.stdout.count('DID NOT RAISE')<2: raise RuntimeError('not exact expected red; inspect result')
    elif result.returncode: raise SystemExit(result.returncode)
