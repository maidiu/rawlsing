"""Exact detached D24 actual retained institutional itinerary into future inquiry replay.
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
    patch=checked(subprocess.check_output(['git','cat-file','blob',pins['patch_blob']],cwd=root),pins['patch_blob'])
    subprocess.run(['git','apply','-p1','-'],cwd=dest,input=patch,check=True)
    fixture_patch=checked(subprocess.check_output(['git','cat-file','blob',pins['fixture_patch_blob']],cwd=root),pins['fixture_patch_blob'])
    subprocess.run(['git','apply','-p1','-'],cwd=dest,input=fixture_patch,check=True)
    itinerary_patch=checked((here/'itinerary_course.patch').read_bytes(),pins['itinerary_patch_blob'])
    subprocess.run(['git','apply','-p1','-'],cwd=dest,input=itinerary_patch,check=True)
    for name,h in pins['postimages'].items():checked((dest/name).read_bytes(),h)
    (dest/'test_d24_retained_itinerary_courses.py').write_bytes(checked((here/'test_d24_retained_itinerary_courses.py').read_bytes(),pins['test_blob']))
    cmd=[sys.executable,'-m','pytest','-q','-s','test_d24_retained_itinerary_courses.py'] if args.official_z3 else [sys.executable,'-c','import C31_HORIZON_TEST_BRIDGE as b;b.install();import pytest;raise SystemExit(pytest.main(["-q","-s","test_d24_retained_itinerary_courses.py"]))']
    subprocess.run(cmd,cwd=dest,check=True)
