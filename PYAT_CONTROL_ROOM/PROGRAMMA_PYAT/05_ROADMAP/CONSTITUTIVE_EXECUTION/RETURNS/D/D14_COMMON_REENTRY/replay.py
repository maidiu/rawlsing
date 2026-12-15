"""Generated-only D14 convergence archive court. Run from a local repository object store.
No production source, original authority or protected state is accessed.
Default: native C API test bridge. --official-z3: installed Python z3 binding.
"""
import argparse, json, subprocess, sys, tempfile, shutil
from hashlib import sha1
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--official-z3',action='store_true');args=p.parse_args()
here=Path(__file__).resolve().parent
root=subprocess.check_output(['git','rev-parse','--show-toplevel'],cwd=here,text=True).strip()
pins=json.loads((here/'source_pins.json').read_text())
def checked(b,h):
    assert sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==h,h
    return b
with tempfile.TemporaryDirectory(prefix='cei-d14-') as d:
    dest=Path(d)
    for name,h in pins['blobs'].items():
        path=dest/name;path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(checked(subprocess.check_output(['git','cat-file','blob',h],cwd=root),h))
    path=dest/'mastra/recipient.py';original=path.read_bytes();anchor=b'@dataclass(frozen=True)\nclass Calibration:'
    assert original.count(anchor)==1
    path.write_bytes(checked(original.replace(anchor,(dest/'refine_many.py').read_bytes()+b'\n\n'+anchor),pins['recipient_postimage']))
    shutil.copyfile(here/'test_actual_retained_compound.py',dest/'test_actual_retained_compound.py')
    if not args.official_z3:(dest/'z3.py').write_bytes(checked(subprocess.check_output(['git','cat-file','blob','a70bc3f12d9b675bd452c1f90b14413ebb28352f'],cwd=root),'a70bc3f12d9b675bd452c1f90b14413ebb28352f'))
    subprocess.run([sys.executable,'-m','pytest','-q','-s','test_actual_retained_compound.py'],cwd=dest,check=True)
