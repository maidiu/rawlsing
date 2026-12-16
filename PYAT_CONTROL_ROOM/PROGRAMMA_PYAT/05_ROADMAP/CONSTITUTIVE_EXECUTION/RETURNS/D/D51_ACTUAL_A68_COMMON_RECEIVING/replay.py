"""Replay exact Git blob inputs in a temporary tree; no protected writes."""
import sys,pathlib,json,hashlib,tempfile,subprocess,os
here=pathlib.Path(__file__).resolve().parent; repo=pathlib.Path(sys.argv[1]).resolve(); p=json.loads((here/'source_pins.json').read_text())
def get(h):
    b=subprocess.check_output(['git','-C',str(repo),'cat-file','blob',h]);assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==h;return b
with tempfile.TemporaryDirectory() as t, tempfile.TemporaryDirectory() as bt:
    dst=pathlib.Path(t); baseline=pathlib.Path(bt)
    for n,h in p['inputs'].items():
        f=dst/n; f.parent.mkdir(parents=True,exist_ok=True); f.write_bytes(get(h))
    for n,h in p.get('C81_baseline',{}).items(): (baseline/n).write_bytes(get(h))
    code='import C31_HORIZON_TEST_BRIDGE as h;h.install();'+('import C83_RATIONAL_TEST_BRIDGE as b;b.install();' if (dst/'C83_RATIONAL_TEST_BRIDGE.py').exists() else '')+'import pytest;raise SystemExit(pytest.main('+repr(['-q','-rs',*p['suite']])+'))'
    subprocess.run([sys.executable,'-c',code],cwd=dst,env={**os.environ,'PYTHONPATH':str(dst),'C81_BASELINE_DIR':str(baseline)},check=True,timeout=420)
    code="import C31_HORIZON_TEST_BRIDGE as h;h.install();import pytest;raise SystemExit(pytest.main("+repr(["-q",*p["separate_suite"]]) + "))"
    subprocess.run([sys.executable,"-c",code],cwd=dst,env={**os.environ,"PYTHONPATH":str(dst)},check=True,timeout=420)

