"""Generated-only D16 exact retained batching archive court. Run from a local repository object store.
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
with tempfile.TemporaryDirectory(prefix='cei-d16-') as d:
    dest=Path(d)
    for name,h in pins['blobs'].items():
        path=dest/name;path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(checked(subprocess.check_output(['git','cat-file','blob',h],cwd=root),h))
    patch=(dest/'owner_r16r17.patch').read_bytes()
    depth=patch.splitlines()[0].split()[2].count(b'/')
    subprocess.run(['git','apply','-p'+str(depth),'-'],cwd=dest,input=patch,check=True)
    for name,h in pins['r16r17_postimages'].items(): checked((dest/name).read_bytes(),h)
    path=dest/'mastra/recipient.py';original=path.read_bytes();anchor=b'@dataclass(frozen=True)\nclass Calibration:'
    assert original.count(anchor)==1
    path.write_bytes(checked(original.replace(anchor,(dest/'refine_many.py').read_bytes()+b'\n\n'+anchor),pins['recipient_postimage']))
    shutil.copyfile(dest/'mastra/inquiry.py',dest/'inquiry_original.py')
    subprocess.run(['patch','-p1','-i',str(here.parent/'D15_RETAINED_BATCH'/'retained_batch.patch')],cwd=dest,check=True)
    checked((dest/'mastra/inquiry.py').read_bytes(),pins['inquiry_postimage'])
    (dest/'test_actual_retained_compound.py').write_bytes(checked(subprocess.check_output(['git','cat-file','blob','90ab9d352eb9189668d88c3a457b29f457c36d8a'],cwd=root),'90ab9d352eb9189668d88c3a457b29f457c36d8a'))
    shutil.copyfile(here.parent/'D15_RETAINED_BATCH'/'test_retained_batch_economy.py',dest/'test_retained_batch_economy.py')
    if not args.official_z3:(dest/'z3.py').write_bytes(checked(subprocess.check_output(['git','cat-file','blob','a70bc3f12d9b675bd452c1f90b14413ebb28352f'],cwd=root),'a70bc3f12d9b675bd452c1f90b14413ebb28352f'))
    subprocess.run([sys.executable,'-m','pytest','-q','-s','mastra/test_cycle.py','mastra/test_field.py','test_actual_retained_compound.py','test_retained_batch_economy.py'],cwd=dest,check=True)
