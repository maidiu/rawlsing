"""Reconstruct A63 from exact Git blobs; D28 test correction and D29 owner patch.
Usage python replay.py REPO [--combined]. Official z3py is not used in --combined.
"""
import argparse, hashlib,json,os,pathlib,subprocess,sys,tempfile
HERE=pathlib.Path(__file__).resolve().parent; D28=HERE.parent/'D28_A63_ACTUAL_COMMON_RECEIVING'
p=argparse.ArgumentParser();p.add_argument('repo');p.add_argument('--combined',action='store_true');args=p.parse_args();repo=pathlib.Path(args.repo).resolve()
def blob(b): return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
pin= json.loads((HERE/'source_pins.json').read_text()); d28=(D28/'source_pins.json').read_bytes();assert blob(d28)==pin['D28_source_pins_blob'];d28=json.loads(d28);names=dict(d28['A61']);names.update(d28['from_A61']['A63']['changed']);[names.pop(k) for k in d28['from_A61']['A63']['removed']]
with tempfile.TemporaryDirectory(prefix='cei-d29-') as d:
    dst=pathlib.Path(d)
    for n,h in names.items():
        b=subprocess.check_output(['git','-C',str(repo),'cat-file','blob',h]);assert blob(b)==h,(n,h);(dst/n).parent.mkdir(parents=True,exist_ok=True);(dst/n).write_bytes(b)
    owner=dst/pin['owner']; original=dst/'d29_preimage.py';original.write_bytes(owner.read_bytes());assert blob(original.read_bytes())==pin['preimage']
    env={**os.environ,'PYTHONPATH':str(dst),'D29_PREIMAGE':str(original),'PYTHONUNBUFFERED':'1'}
    def run(opts,check=True): return subprocess.run([sys.executable,*opts],cwd=dst,env=env,check=check,capture_output=not check,text=True)
    red=run(['-m','pytest','-q','-s',str(HERE/'court.py')],False); print(red.stdout,red.stderr,flush=True); assert red.returncode==1 and '1 failed, 19 passed' in red.stdout and '56 -> 56' in red.stdout
    run([str(HERE/'court.py')]);subprocess.run(['git','apply','--check',str(HERE/'frozen_semantic.patch')],cwd=dst,check=True);subprocess.run(['git','apply',str(HERE/'frozen_semantic.patch')],cwd=dst,check=True);assert blob(owner.read_bytes())==pin['postimage']
    run(['-m','pytest','-q','-s',str(HERE/'court.py'),'test_D27_I07_SCOPE_ECONOMY.py','rawlsing_next/tests/test_pre553_source_relations.py']);run([str(HERE/'court.py')])
    if args.combined:
        subprocess.run(['git','apply',str(D28/'receiving_tests.patch')],cwd=dst,check=True)
        for n,h in d28['test_postimages'].items():assert blob((dst/n).read_bytes())==h
        opts=['-vv','-s','--durations=20','test_d25_c62_retained_compact.py','test_A58_retained_itinerary_courses.py','test_C64_REPLAYED_PROSPECTIVE_SUCCESSION.py','test_C56_NATIVE_WORLD_MATERIAL.py','test_C60_NATIVE_OBSERVED_SUCCESSION.py','test_d23_retained_quotient.py','test_continuing_reentry.py','test_actual_shared_read.py','test_actual_history_recipient.py','test_D27_I07_SCOPE_ECONOMY.py']
        run(['-c','import C31_HORIZON_TEST_BRIDGE as b;b.install();import pytest;raise SystemExit(pytest.main('+repr(opts)+'))'])
