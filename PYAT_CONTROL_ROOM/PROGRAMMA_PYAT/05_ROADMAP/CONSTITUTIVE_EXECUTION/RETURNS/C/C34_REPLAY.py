"""One hash-bound C26–38 replay, plus the existing A31 native overlay route.

Default: exact git objects, bounded owner excerpts + test-only libz3 bridge.
--local-dir: same bounded replay from separately materialized exact bytes.
--owner: extend incumbent A31 runner, no alternative native stack.
No fetching, branch writes, source restart or production/actor execution.
"""
import argparse
from hashlib import sha1
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

C_SUPPORT={
    'C26_INTERPENETRATION.py':'e43cec82fc9bb589537dbaad40e1a685ca823875',
    'C27_JOINED_HISTORY.py':'0caeb318bc73dd00d8f796b6f5cc993204068e68',
    'C28_JOINED_PARTICIPATION.py':'b5fb44a842937b19629a5421da3249e2b4192b21',
    'C29_HYPOTHESIS_IDENTITY.py':'85cf30d2b2fc87644516d19f36b806f44f289d98',
    'C30_JOINED_READER.py':'5d619cb49fe59eb2b9b70b4b7b4924a7bf9ef31f',
    'test_C30_JOINED_READER.py':'3c475e4f35f9030269ffb681f4e51d32ce257b3c',
    'C31_HORIZON_PARTICIPATION.py':'610697a9a4e7045084e7a45f0dc7e9d58464e451',
    'test_C31_HORIZON_PARTICIPATION.py':'05391db90362a775ae0217e0fdbce3b564ce1d5c',
    'C32_PARTITIONED_PARTICIPATION.py':'080ae603c77aca3a193f8237ba049b19f2c797ab',
    'test_C32_PARTITIONED_PARTICIPATION.py':'4fbed67563e55b9792a16ac557bc5d250066e7dc',
    'C33_BLOCK_LAW.py':'525a8aeda76f415a8ef757cfbe042cd31b616b1b',
    'C33_HORIZON_BLOCKS.py':'781fa4395df6260145dd8c550c2ab610751b10db',
    'test_C33_HORIZON_BLOCKS.py':'9bcfa15384f9f2b01c3f9fab5d40630dba534017',
    'C35_TARGET_FAMILY.py':'fb440af6e56b1ac0b654b11b727f6c5dd12b6173',
    'test_C35_TARGET_FAMILY.py':'27c904fe19e11c73c133a0d4b2cd1d8dbdc09e44',
    'C36_PROFILE_CONDITIONS.py':'d3cfbfe27be187ed299d36c5ff1aabf98cc95a8f',
    'test_C36_PROFILE_CONDITIONS.py':'dd3f9a32e0d7aa02495cf77daef64cd51432bb33',
    'test_C37_ROBUST_POLICY.py':'48d097b823a8922a7906fcda46ab945d91e7f120',
    'test_C38_POLICY_INFORMATION.py':'4f8b6289b8070badde2b2661ba45a14bdd3507c2',
}
TESTS=['C26_INTERPENETRATION.py','C27_JOINED_HISTORY.py','C29_HYPOTHESIS_IDENTITY.py',
       'test_C30_JOINED_READER.py','test_C31_HORIZON_PARTICIPATION.py',
       'test_C32_PARTITIONED_PARTICIPATION.py','test_C33_HORIZON_BLOCKS.py',
       'test_C35_TARGET_FAMILY.py','test_C36_PROFILE_CONDITIONS.py','test_C37_ROBUST_POLICY.py',
       'test_C38_POLICY_INFORMATION.py']
EXCERPTS={
    'mastra/field.py':'1a213a8e7d26eb60669dfeab2e152aea051a1ac8',
    'mastra/families.py':'6564ff8f6a6912bd768e9c0110028f24c7b1fb18',
    'mastra/participation.py':'92dbefea512db8a86b5891029e76eba23ec728bf',
    'mastra/predict.py':'785fe7dfc132013c76f096bc4d4845a75e82885f',
    'mastra/horizon.py':'7c9ababc4bbf6cf61030261c089ba6e76cb6f13f',
    'exposure.py':'6fc4f275eeca94f46c053c06f82d72778b27d87c',
    'z3.py':'d81314d73a9728804bc9584af0521f2ace1c56cb',
    'horizon_bridge.py':'96cea4594929814e56bf4d2a1e7dc72f1aef4538',
}
A31_RUN='9892ad5a35cf0bceee5299d25aee997cf3b71815'
A30_PARTICIPATION='1ff99ccb62b2b2922579bf7ff7482fd52ed8ff4d'


def checked(data,oid):
    if isinstance(data,str): data=data.encode()
    got=sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
    if got!=oid: raise RuntimeError(f'blob mismatch: expected {oid}, actual {got}')
    return data


def blob(root,oid):
    return checked(subprocess.check_output(['git','cat-file','blob',oid],cwd=root),oid)


def participation_excerpt(s):
    head=s[:s.index('\n\ndef ',s.index('def reach')+5)].rstrip()+'\n'
    a=s.index('@dataclass(frozen=True)\nclass LinkChallenge:')
    b=s.index('@dataclass(frozen=True)\nclass Obstruction:')
    return head+'\n\n'+s[a:b].rstrip()+'\n'


def git_excerpts(root):
    def full(oid): return blob(root,oid).decode()
    f=full('95b351e88815fedfa3ff86cdfe4591ed52927c32')
    a=f.index('def separating_sets')
    family=f[:f.index('def identify')]+f[a:f.index('\n\n@dataclass',a)].rstrip()+'\n'
    orig=participation_excerpt(full('4e5012bfebdec745de650ffc80022f3cdafb25a7'))
    overlay=participation_excerpt(full(A30_PARTICIPATION))
    if orig!=overlay: raise RuntimeError('owner overlay changed tested participation slice')
    s=full('f7489407f9b752f86db6671df0eec46d91e221bc')
    a=s.index('def monotone_boundary('); b=s.index('\n\n@dataclass',a)
    predict='from mastra.families import Held\n\n'+s[a:b].rstrip()+'\n'
    s=full('869ff9296d22eda2d5fa939532cf6562ba6b5d8d')
    a=s.index('def _certify('); b=s.index('@dataclass(frozen=True)\nclass Prospects:')
    e=s.index('@dataclass(frozen=True)\nclass DatedInquiry:')
    horizon=s[:a]+s[b:e].rstrip()+'\n'
    overrides={'mastra/families.py':family,'mastra/participation.py':overlay,
               'mastra/predict.py':predict,'mastra/horizon.py':horizon}
    return {name:checked(overrides[name],oid) if name in overrides else blob(root,oid)
            for name,oid in EXCERPTS.items()}


def alternate(root,local_dir=None):
    if local_dir is None:
        data=git_excerpts(root)
        data.update((n,blob(root,h)) for n,h in C_SUPPORT.items())
    else:
        local_dir=Path(local_dir)
        data={n:checked((local_dir/'owner_court'/n).read_bytes(),h) for n,h in EXCERPTS.items()}
        data.update((n,checked((local_dir/n).read_bytes(),h)) for n,h in C_SUPPORT.items())
    with TemporaryDirectory(prefix='cei-c34-finite-') as tmp:
        p=Path(tmp)
        (p/'mastra').mkdir(); (p/'mastra/__init__.py').touch()
        for n,b in data.items(): (p/n).write_bytes(b)
        env=dict(os.environ,PYTHONPATH=tmp,PYTHONDONTWRITEBYTECODE='1')
        print('BOUNDED_EXCERPTS_ONLY exact owner/bridge/support blobs',len(data),flush=True)
        return subprocess.call([sys.executable,'-c',
            'import horizon_bridge; horizon_bridge.install(); import pytest,sys; raise SystemExit(pytest.main(sys.argv[1:]))',
            '-q','-p','no:cacheprovider',*TESTS],cwd=p,env=env)


def owner(root,targets):
    # Exact existing A31 replay owns the worktree, overlays, checks and cleanup.
    # This merely extends its support manifest and explicit test selection.
    with TemporaryDirectory(prefix='cei-c34-owner-') as tmp:
        path=Path(tmp)/'a31_run.py'; path.write_bytes(blob(root,A31_RUN))
        spec=importlib.util.spec_from_file_location('cei_a31_run',path)
        mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        if mod.OVERLAYS['mastra/participation.py'][1]!=A30_PARTICIPATION:
            raise RuntimeError('wrong incumbent overlay')
        for name,oid in C_SUPPORT.items():
            if name in mod.SUPPORT and mod.SUPPORT[name]!=oid:
                raise RuntimeError('conflicting incumbent support '+name)
            mod.SUPPORT[name]=oid
        mod.EXPLICIT=list(dict.fromkeys((*mod.EXPLICIT,*TESTS)))
        oldcwd=Path.cwd(); oldargv=sys.argv
        try:
            os.chdir(root); sys.argv=[str(path),*targets]
            return mod.main()
        finally:
            os.chdir(oldcwd); sys.argv=oldargv


def main():
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group(); g.add_argument('--local-dir',type=Path); g.add_argument('--owner',action='store_true')
    p.add_argument('targets',nargs='*')
    a=p.parse_args()
    if a.local_dir:
        if a.targets: p.error('bounded replay uses the fixed tested suite')
        return alternate(None,a.local_dir)
    root=Path(subprocess.check_output(['git','rev-parse','--show-toplevel'],text=True).strip())
    if a.owner: return owner(root,a.targets)
    if a.targets: p.error('bounded replay uses the fixed tested suite')
    return alternate(root)


if __name__=='__main__': raise SystemExit(main())
