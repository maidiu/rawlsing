"""Generated-only D14 convergence archive court. Run from a local repository object store.
No production source, original authority or protected state is accessed.
Default: native C API test bridge. --official-z3: installed Python z3 binding.
"""
import argparse, json, subprocess, sys, tempfile, shutil
from hashlib import sha1
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--official-z3',action='store_true');p.add_argument('--policy',action='store_true');p.add_argument('--economy',action='store_true');p.add_argument('--court',choices=('compound','policy','economy'));p.add_argument('--owner-batch',choices=('a','b','c','d','formation1','formation2','referrals1','referrals2','referrals3'));p.add_argument('--peer-court',choices=('comparative','world','reentry'));p.add_argument('--peer-case',action='append',default=[],help='Run named member(s) of the selected peer court; default is the entire court');args=p.parse_args()
if args.peer_court and args.owner_batch:p.error('--peer-court and --owner-batch are mutually exclusive')
if args.owner_batch or args.peer_court:
    if args.court:p.error('--owner-batch/--peer-court and --court are mutually exclusive')
    args.policy=args.economy=True
if args.court=='policy' and not args.policy:p.error('--court policy requires --policy')
if args.court=='economy' and not args.economy:p.error('--court economy requires --economy')
here=Path(__file__).resolve().parent
root=subprocess.check_output(['git','rev-parse','--show-toplevel'],cwd=here,text=True).strip()
pins=json.loads((here/'source_pins.json').read_text())
if args.peer_case and (not args.peer_court or len(set(args.peer_case))!=len(args.peer_case) or not {case.split('::',1)[0] for case in args.peer_case}<=set(pins['peer_batches'][args.peer_court])):
    p.error('--peer-case requires distinct exact members of the selected --peer-court')
def checked(b,h):
    assert sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==h,h
    return b
with tempfile.TemporaryDirectory(prefix='cei-d14-') as d:
    dest=Path(d)
    selected={**pins['blobs'],**(pins['policy_blobs'] if args.policy else {}),**(pins['economy_blobs'] if args.economy else {}),**(pins['owner_blobs'] if args.owner_batch or args.peer_court else {}),**(pins['peer_blobs'][args.peer_court] if args.peer_court else {})}
    for name,h in selected.items():
        path=dest/name;path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(checked(subprocess.check_output(['git','cat-file','blob',h],cwd=root),h))
    path=dest/'mastra/recipient.py';original=path.read_bytes();anchor=b'@dataclass(frozen=True)\nclass Calibration:'
    assert original.count(anchor)==1
    path.write_bytes(checked(original.replace(anchor,(dest/'refine_many.py').read_bytes()+b'\n\n'+anchor),pins['recipient_postimage']))
    (dest/'test_actual_retained_compound.py').write_bytes(checked((here/'test_actual_retained_compound.py').read_bytes(),'90ab9d352eb9189668d88c3a457b29f457c36d8a'))
    if not args.official_z3:(dest/'z3.py').write_bytes(checked(subprocess.check_output(['git','cat-file','blob','a70bc3f12d9b675bd452c1f90b14413ebb28352f'],cwd=root),'a70bc3f12d9b675bd452c1f90b14413ebb28352f'))
    if args.owner_batch or args.peer_court:
        for name in ('owner_temporal.patch','owner_context.patch'):
            patch=(dest/name).read_bytes()
            depth=patch.splitlines()[0].split()[2].count(b'/')
            subprocess.run(['git','apply','-p'+str(depth),'-'],cwd=dest,input=patch,check=True)
        for name,h in pins['owner_postimages'].items():
            checked((dest/name).read_bytes(),h)
        if not args.official_z3:
            h=pins['owner_test_bridge']
            (dest/'z3.py').write_bytes(checked(subprocess.check_output(['git','cat-file','blob',h],cwd=root),h))
    if args.peer_court=='world':
        subprocess.run(['git','apply','-p1','-'],cwd=dest,input=(dest/'nonparent_structural_split.patch').read_bytes(),check=True)
        checked((dest/'rawlsing_next/sourcefree_world/nonparent.py').read_bytes(),pins['nonparent_postimage'])
    tests=['test_actual_retained_compound.py'] if args.court in (None,'compound') else []
    if args.policy and args.court in (None,'policy'):
        tests+=['test_actual_profile_policy.py','test_C31_HORIZON_PARTICIPATION.py',
                'test_C32_PARTITIONED_PARTICIPATION.py','test_C33_HORIZON_BLOCKS.py','test_C35_TARGET_FAMILY.py','test_C36_PROFILE_CONDITIONS.py','test_C37_ROBUST_POLICY.py','test_A38_native_target_family.py','rawlsing_next/tests/test_pre553_source_relations.py','test_C38_POLICY_INFORMATION.py','test_C40_NATIVE_TARGET_GUARD.py','test_D17_native_target_family.py']
    if args.economy and args.court in (None,'economy'):
        tests+=['test_retained_batch_economy.py','test_B31_actual_retained_transfer.py','test_B42_retained_owner_pin.py']
    if args.owner_batch:
        tests=pins['owner_batches'][args.owner_batch]
    if args.peer_court:
        tests=args.peer_case or pins['peer_batches'][args.peer_court]
    if args.policy and not args.official_z3:
        subprocess.run([sys.executable,'-c',
            'import C31_HORIZON_TEST_BRIDGE as b;b.install();import pytest;raise SystemExit(pytest.main('+repr(['-q','-s',*tests])+'))'],
            cwd=dest,check=True)
    else:
        subprocess.run([sys.executable,'-m','pytest','-q','-s',*tests],cwd=dest,check=True)
