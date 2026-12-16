"""Focused A95 verifier challenge and detached patch, no actual union-wheel claim.

The source and fragment pins bind the reproduced verifier.  The repair checks
actual archive membership before accepting a RECORD and scans only exclusive
package roots of the generated installed union, not unrelated dependencies.
"""
import argparse,base64,csv,hashlib,importlib.metadata as md,importlib.util,io,json,stat,zipfile
from pathlib import Path,PurePosixPath
from tempfile import TemporaryDirectory

CUT='d646e953468277b88354531dc8b78dc312c9aa66'
WHOLE='ec7e520108556c0f61aac1aa93916eb763b6f54d'
FRAGMENT='689f62188178642b849d89be234b6ebc50b66559'


def git_blob(data):return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def sha256(data):return hashlib.sha256(data).hexdigest()


def source(path,fragment=False):
    raw=path.read_bytes()
    if git_blob(raw)!=(FRAGMENT if fragment else WHOLE):raise ValueError('exact A95 source required')
    s=raw.decode()
    if not fragment:s=s[s.index('def verify_distribution('):s.index('def _copy_payload')]+s[s.index('def verify_wheel('):s.index('def self_test(')]
    if git_blob(s.encode())!=FRAGMENT:raise ValueError('exact A95 verifier functions required')
    return s


def _safe_path(name):
    return (type(name) is str and bool(name) and '\\' not in name and '\x00' not in name and ':' not in name
            and not name.startswith('/') and all(p not in ('','.','..') for p in name.split('/')))


def _metadata_prefix(lock):
    # Exact identity of the admitted scratch distribution, not arbitrary
    # metadata with matching basenames in multiple directories.
    name=lock['expected_distribution_name'].lower().replace('-','_')
    return name+'-'+lock['expected_version']+'.dist-info/'


def verify_archive_membership(lock,archive,names):
    """Bind the physical ZIP to the declared wheel inventory before reading it."""
    if len(names)!=len(set(names)) or any(not _safe_path(n) for n in names):raise ValueError('unsafe or duplicate wheel RECORD path')
    members=archive.infolist();actual=[];dirs=[];seen=set()
    for z in members:
        name=z.filename[:-1] if z.is_dir() else z.filename
        if not _safe_path(name) or name in seen:raise ValueError('unsafe or duplicate wheel archive member')
        seen.add(name)
        mode=stat.S_IFMT(z.external_attr>>16)
        if mode not in (0,stat.S_IFDIR if z.is_dir() else stat.S_IFREG):raise ValueError('nonregular wheel archive member')
        (dirs if z.is_dir() else actual).append(name)
    if set(actual)!=set(names):raise ValueError('wheel archive/RECORD membership mismatch')
    if any(not any(n.startswith(d+'/') for n in actual) for d in dirs):raise ValueError('unexpected wheel directory member')
    prefix=_metadata_prefix(lock)
    required={prefix+k for k in ('METADATA','WHEEL','top_level.txt','RECORD')}
    if {n for n in names if '.dist-info/' in n}!=required:raise ValueError('wheel metadata namespace mismatch')


def verify_owned_membership(lock,root,installed,expected_pyc):
    """Scan exclusive union package roots; unrelated shared site files not owned.

    A package with additional legitimate co-owners needs a combined lock, not
    silent acceptance of extras. Expected generated pyc paths are not claims
    about bytecode authenticity. Import origin remains a separate court.
    """
    if len(installed)!=len(set(installed)) or any(not _safe_path(n) for n in installed):raise ValueError('unsafe installed RECORD path')
    prefix=_metadata_prefix(lock)
    metadata={p for p in installed if '.dist-info/' in p}
    if any(not p.startswith(prefix) or '/' in p[len(prefix):] for p in metadata):raise ValueError('installed metadata namespace mismatch')
    roots={p.split('/')[0] for p in (*lock['python_files'],*lock['package_data_files']) if '/' in p}|{prefix[:-1]}
    allowed=set(installed)|set(expected_pyc)
    for name in sorted(roots):
        path=root/name
        if path.is_symlink() or not path.is_dir():raise ValueError('unsafe or absent owned root: '+name)
        for child in path.rglob('*'):
            rel=child.relative_to(root).as_posix()
            if child.is_symlink():raise ValueError('symlink in owned root: '+rel)
            if child.is_dir():continue
            if not child.is_file() or rel not in allowed:raise ValueError('unrecorded owned member: '+rel)
    # Check metadata files too, not only source-lock payloads.
    for rel in metadata:
        p=root/rel
        if p.is_symlink() or not p.is_file():raise ValueError('missing installed metadata: '+rel)


def patch_source(s):
    """Minimal insertion points for the incumbent verifier; exact preimage only."""
    changes=(('        python = {p for p in names if PurePosixPath(p).suffix == ".py"}',
              '        verify_archive_membership(lock, archive, names)\n        python = {p for p in names if PurePosixPath(p).suffix == ".py"}'),
             ('    source_root = None if source_root is None else Path(source_root).resolve()',
              '    verify_owned_membership(lock, install_root, installed, expected_pyc)\n    source_root = None if source_root is None else Path(source_root).resolve()'))
    for before,after in changes:
        if s.count(before)!=1:raise ValueError('A95 insertion point changed')
        s=s.replace(before,after)
    return s


def load(path,fragment=False,patched=False):
    s=source(path,fragment);scope=dict(globals());exec(patch_source(s) if patched else s,scope);return scope


def fixture():
    p={'rawlsing_next/__init__.py':b'x = 1\n','rawlsing_next/data.json':b'{}\n','B_entry.py':b'x = 2\n'}
    row=lambda b:dict(bytes=len(b),sha256=sha256(b),git_blob=git_blob(b))
    lock=dict(expected_distribution_name='rawlsing-pyat-cei-candidate',expected_version='0.0.93',python_files={k:row(v) for k,v in p.items() if k.endswith('.py')},package_data_files={k:row(v) for k,v in p.items() if k.endswith('.json')},counts=dict(python_detached_exact=1,python_preserved_native_extra=1))
    prefix=_metadata_prefix(lock);p.update({prefix+'METADATA':b'Metadata-Version: 2.1\nName: rawlsing-pyat-cei-candidate\nVersion: 0.0.93\n',prefix+'WHEEL':b'Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n',prefix+'top_level.txt':b'rawlsing_next\nB_entry\n'})
    record=prefix+'RECORD';p[record]=(''.join(k+',sha256='+base64.urlsafe_b64encode(hashlib.sha256(v).digest()).decode().rstrip('=')+','+str(len(v))+'\n' for k,v in p.items())+record+',,\n').encode()
    return lock,p


def exercise(path,fragment=False):
    original=load(path,fragment);repaired=load(path,fragment,True);lock,p=fixture();results={}
    with TemporaryDirectory() as tmp:
        root=Path(tmp);wheel=root/'test.whl';site=root/'site';prefix=_metadata_prefix(lock)
        for key,b in p.items():
            t=site/key;t.parent.mkdir(parents=True,exist_ok=True);t.write_bytes(b)
        dist=md.Distribution.at(site/prefix)
        for mode in ('baseline','unrecorded_python','unrecorded_data','unrecorded_dist_metadata','duplicate_member','missing_metadata'):
            with zipfile.ZipFile(wheel,'w') as z:
                for key,b in p.items():
                    if mode=='missing_metadata' and key==prefix+'WHEEL':continue
                    z.writestr(key,b)
                if mode=='unrecorded_python':z.writestr('rawlsing_next/extra.py','x=3\n')
                if mode=='unrecorded_data':z.writestr('rawlsing_next/extra.json','{}')
                if mode=='unrecorded_dist_metadata':z.writestr(prefix+'extra.txt','extra')
                if mode=='duplicate_member':
                    import warnings
                    with warnings.catch_warnings():warnings.simplefilter('ignore');z.writestr('B_entry.py',p['B_entry.py'])
            for label,env in (('original',original),('repaired',repaired)):
                try:env['verify_wheel'](lock,wheel)
                except ValueError:status='REFUSED'
                else:status='ACCEPTED'
                results['wheel:'+mode+':'+label]=status
        for mode,rel in (('baseline',None),('unrecorded_python','rawlsing_next/extra.py'),('unrecorded_data','rawlsing_next/extra.json'),('unrecorded_dist_metadata',prefix+'extra.txt'),('unrelated_dependency','unrelated_dependency/module.py')):
            if rel:
                t=site/rel;t.parent.mkdir(parents=True,exist_ok=True);t.write_text('x=1')
            for label,env in (('original',original),('repaired',repaired)):
                try:env['verify_distribution'](lock,dist)
                except ValueError:status='REFUSED'
                else:status='ACCEPTED'
                results['installed:'+mode+':'+label]=status
            if rel:t.unlink()
    for name,status in results.items():
        expected='ACCEPTED' if name.endswith(':original') or ':baseline:' in name or ':unrelated_dependency:' in name else 'REFUSED'
        assert status==expected,(name,status,expected)
    return dict(cut=CUT,source=WHOLE,fragment=FRAGMENT,grade='EXACT_VERIFIER_FUNCTIONS_GENERATED_WHEEL_AND_INSTALLED_TREE_NOT_AUTHOR_WHEEL',results=results)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path',type=Path);p.add_argument('--fragment',action='store_true');a=p.parse_args();print(json.dumps(exercise(a.path,a.fragment),indent=2))
