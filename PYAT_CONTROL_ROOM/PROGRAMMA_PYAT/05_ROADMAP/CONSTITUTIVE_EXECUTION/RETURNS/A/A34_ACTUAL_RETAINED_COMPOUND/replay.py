"""Generated-only D14 convergence archive court. Run from a local repository object store.
No production source, original authority or protected state is accessed.
Default: native C API test bridge. --official-z3: installed Python z3 binding.
"""
import argparse, json, subprocess, sys, tempfile, shutil
from hashlib import sha1
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--official-z3',action='store_true');p.add_argument('--policy',action='store_true');p.add_argument('--economy',action='store_true');p.add_argument('--court',choices=('compound','policy','economy'));p.add_argument('--owner-batch',choices=('a','b','c','d','formation1','formation2','referrals1','referrals2','referrals3'));p.add_argument('--peer-court',choices=('comparative','world','reentry'));p.add_argument('--peer-case',action='append',default=[],help='Run named member(s) of the selected peer court; default is the entire court');p.add_argument('--materialize',type=Path,help='Build exact unified detached source tree at a new path, without tests or test-only solver injection');args=p.parse_args()
if args.materialize:
    if args.peer_court or args.owner_batch or args.court or args.peer_case:
        p.error('--materialize cannot select a partial court')
    if args.materialize.exists() or args.materialize.is_symlink():
        p.error('--materialize requires a nonexistent destination')
    args.policy=args.economy=args.official_z3=True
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
    if sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!=h:
        raise RuntimeError('source blob identity mismatch: '+h)
    return b
with tempfile.TemporaryDirectory(prefix='cei-d14-') as d:
    dest=Path(d)
    selected={**pins['blobs'],**(pins['policy_blobs'] if args.policy else {}),**(pins['economy_blobs'] if args.economy else {}),**(pins['owner_blobs'] if args.owner_batch or args.peer_court or args.materialize else {})}
    if args.materialize:
        for scope in ('comparative','world','reentry'):
            for name,h in pins['peer_blobs'][scope].items():
                if name in selected and selected[name]!=h and pins['unified_peer_supersessions'].get(name)!=[selected[name],h]:
                    raise RuntimeError('unreconciled unified source collision: '+name)
                selected[name]=h
    elif args.peer_court:
        selected.update(pins['peer_blobs'][args.peer_court])
    for name,h in selected.items():
        relative=Path(name)
        if relative.is_absolute() or '..' in relative.parts or not relative.parts:
            raise RuntimeError('invalid source destination: '+name)
        path=dest/relative;path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(checked(subprocess.check_output(['git','cat-file','blob',h],cwd=root),h))
    path=dest/'mastra/recipient.py';original=path.read_bytes();anchor=b'@dataclass(frozen=True)\nclass Calibration:'
    if original.count(anchor)!=1: raise RuntimeError('recipient splice anchor mismatch')
    path.write_bytes(checked(original.replace(anchor,(dest/'refine_many.py').read_bytes()+b'\n\n'+anchor),pins['recipient_postimage']))
    (dest/'test_actual_retained_compound.py').write_bytes(checked((here/'test_actual_retained_compound.py').read_bytes(),'90ab9d352eb9189668d88c3a457b29f457c36d8a'))
    if not args.official_z3:(dest/'z3.py').write_bytes(checked(subprocess.check_output(['git','cat-file','blob','a70bc3f12d9b675bd452c1f90b14413ebb28352f'],cwd=root),'a70bc3f12d9b675bd452c1f90b14413ebb28352f'))
    if args.owner_batch or args.peer_court or args.materialize:
        for name in ('owner_temporal.patch','owner_context.patch'):
            patch=(dest/name).read_bytes()
            depth=patch.splitlines()[0].split()[2].count(b'/')
            subprocess.run(['git','apply','-p'+str(depth),'-'],cwd=dest,input=patch,check=True)
        for name,h in pins['owner_postimages'].items():
            checked((dest/name).read_bytes(),h)
        if not args.official_z3:
            h=pins['owner_test_bridge']
            (dest/'z3.py').write_bytes(checked(subprocess.check_output(['git','cat-file','blob',h],cwd=root),h))
    if args.peer_court=='world' or args.materialize:
        subprocess.run(['git','apply','-p1','-'],cwd=dest,input=(dest/'nonparent_structural_split.patch').read_bytes(),check=True)
        checked((dest/'rawlsing_next/sourcefree_world/nonparent.py').read_bytes(),pins['nonparent_postimage'])
    if args.peer_court in ('comparative','reentry','world') or args.materialize:
        subprocess.run(['git','apply','-p1','-'],cwd=dest,input=(dest/'continuing_reentry.patch').read_bytes(),check=True)
        checked((dest/'study_reentry.py').read_bytes(),pins['continuing_postimages']['study_reentry.py'])
    if args.peer_court=='world' or args.materialize:
        subprocess.run(['git','apply','-p1','-'],cwd=dest,input=(dest/'C56_D19_WORLD_BINDING.patch').read_bytes(),check=True)
        checked((dest/'independent_world_context.py').read_bytes(),pins['continuing_postimages']['independent_world_context.py'])
    if args.materialize:
        if (dest/'z3.py').exists():
            raise RuntimeError('test-only binding present in materialized tree')
        inventory={}
        for file in sorted(dest.rglob('*')):
            if file.is_file():
                data=file.read_bytes()
                inventory[str(file.relative_to(dest))]=sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
        (dest/'CEI_EFFECTIVE_SOURCE.json').write_text(json.dumps({'scope':'DETACHED_CANDIDATE_UNEXECUTED_AT_MATERIALIZATION','sources':pins['convergence_sources'],'files':inventory},indent=2)+'\n')
        shutil.copytree(dest,args.materialize)
        for name,h in inventory.items():
            checked((args.materialize/name).read_bytes(),h)
        print(json.dumps({'materialized':str(args.materialize),'files':len(inventory),'execution':'NOT_RUN','native_receiving':'NOT_ESTABLISHED'}))
        raise SystemExit(0)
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
