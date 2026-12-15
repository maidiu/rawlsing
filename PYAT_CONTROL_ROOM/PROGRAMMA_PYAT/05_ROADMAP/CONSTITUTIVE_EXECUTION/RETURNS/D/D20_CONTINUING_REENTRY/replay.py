"""Exact detached CEI reentry candidate: reconstruct common owner subset from Git.
Default uses inherited alternate native libz3 test bridge, not official z3py.
"""
from pathlib import Path
from hashlib import sha1
import argparse,json,subprocess,sys,tempfile
p=argparse.ArgumentParser();p.add_argument('--official-z3',action='store_true');args=p.parse_args()
here=Path(__file__).resolve().parent
root=subprocess.check_output(['git','rev-parse','--show-toplevel'],cwd=here,text=True).strip()
pins=json.loads((here/'source_pins.json').read_text())
def checked(b,h):
    assert sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==h,h
    return b
with tempfile.TemporaryDirectory(prefix='cei-continuing-reentry-') as d:
    dest=Path(d)
    for path,h in pins['input_blobs'].items():
        if path=='z3.py' and args.official_z3:continue
        out=dest/path;out.parent.mkdir(parents=True,exist_ok=True)
        out.write_bytes(checked(subprocess.check_output(['git','cat-file','blob',h],cwd=root),h))
    path=dest/'mastra/recipient.py';original=path.read_bytes();anchor=b'@dataclass(frozen=True)\nclass Calibration:'
    assert original.count(anchor)==1
    path.write_bytes(original.replace(anchor,(dest/'refine_many.py').read_bytes()+b'\n\n'+anchor))
    for name in ('owner_temporal.patch','owner_context.patch'):
        patch=(dest/name).read_bytes();depth=patch.splitlines()[0].split()[2].count(b'/')
        subprocess.run(['git','apply','-p'+str(depth),'-'],cwd=dest,input=patch,check=True)
    patch=checked((here/'continuing_reentry.patch').read_bytes(),pins['patch_blob'])
    subprocess.run(['git','apply','-p1','-'],cwd=dest,input=patch,check=True)
    for name,h in pins['postimages'].items():checked((dest/name).read_bytes(),h)
    (dest/'test_continuing_reentry.py').write_bytes(checked((here/'test_continuing_reentry.py').read_bytes(),pins['test_blob']))
    subprocess.run([sys.executable,'-m','pytest','-q','-s','test_continuing_reentry.py','test_semantic_reentry.py','test_study_reentry.py'],cwd=dest,check=True)
