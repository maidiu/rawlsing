"""Verify, patch and execute D27 against the exact common candidate checkout.
Run: python replay.py /path/to/A61/candidate ; writes only an isolated temp copy.
"""
import hashlib, json, os, pathlib, shutil, subprocess, sys, tempfile
HERE=pathlib.Path(__file__).resolve().parent
pins=json.loads((HERE/'source_pins.json').read_text())
source=pathlib.Path(sys.argv[1]).resolve()
def blob(p):
    b=p.read_bytes(); return hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
def verify(root, mapping):
    for n,h in mapping.items():
        actual=blob(root/n)
        if actual!=h: raise RuntimeError(f'{n}: expected {h}, got {actual}')
verify(source,pins['exact_inputs'])
with tempfile.TemporaryDirectory(prefix='cei-d27-') as d:
    dst=pathlib.Path(d)
    for n in pins['exact_inputs']:
        (dst/n).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source/n,dst/n)
    env=dict(os.environ,PYTHONPATH=str(dst))
    red=subprocess.run([sys.executable,'-m','pytest','-q',str(HERE/'court.py'),'-k','actual_resolver or material_integrity or scope_material_work'],env=env,cwd=dst,capture_output=True,text=True)
    print(red.stdout,red.stderr,flush=True)
    if red.returncode!=1 or 'assert 288 == 36' not in red.stdout or '1 failed, 2 passed' not in red.stdout:
        raise RuntimeError('expected exact baseline work-count failure; inspect baseline output')
    subprocess.run(['git','apply','--check',str(HERE/'scope_batch.patch')],cwd=dst,check=True)
    subprocess.run(['git','apply',str(HERE/'scope_batch.patch')],cwd=dst,check=True)
    verify(dst,pins['postimages'])
    subprocess.run([sys.executable,'-m','pytest','-q',str(HERE/'court.py')],cwd=dst,env=env,check=True)
    subprocess.run([sys.executable,str(HERE/'court.py')],cwd=dst,env=env,check=True)
