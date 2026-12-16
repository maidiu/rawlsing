"""CEI-D86: offline profiler of the existing pinned candidate courts.
No production import or execution in the parent; no new runtime or source rights.
"""
import argparse
import cProfile
import hashlib
import json
import os
from pathlib import Path
import platform
import pstats
import subprocess
import sys
import time

WORKLOADS = {
    'science': ('test_B124_ACTUAL_METHODS_PRODUCT.py',),
    'joint_revision': ('test_C110_ACTUAL_RETAINED_COURT.py',),
    'continuation': ('test_continuing_reentry.py', 'test_B122_CONTINUING_INQUIRY_CHAIN.py'),
    'recipient': ('test_actual_history_recipient.py', 'test_D66_ACTUAL_ACCESS_REVISION_RECIPIENT.py'),
    'compound': ('test_actual_retained_compound.py', 'test_actual_shared_read.py'),
}


def blob(data):
    return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()


def source_cut(root, expected):
    manifest = root/'CEI_EFFECTIVE_SOURCE.json'
    data = manifest.read_bytes()
    if blob(data) != expected:
        raise ValueError('manifest blob mismatch')
    pins = json.loads(data)['files']
    if not pins: raise ValueError('empty manifest')
    for name, sha in pins.items():
        rel = Path(name); f = root/rel
        if rel.is_absolute() or '..' in rel.parts or f.is_symlink() or not f.resolve().is_relative_to(root):
            raise ValueError('unsafe source path: '+name)
        if blob(f.read_bytes()) != sha: raise ValueError('source blob mismatch: '+name)
    extra = sorted(str(f.relative_to(root)) for f in root.rglob('*') if f.is_file() and
                   (f.suffix == '.py' or f.name in ('pyproject.toml','setup.cfg','setup.py')) and
                   str(f.relative_to(root)) not in pins)
    if extra: raise ValueError('unpinned source: '+repr(extra))
    return pins


def summarize(path, root, limit):
    stats = pstats.Stats(str(path)).stats
    def ident(key):
        name, line, fn = key
        try: name = str(Path(name).resolve().relative_to(root))
        except ValueError: name = str(name)
        return [name,line,fn]
    def record(key, vals):
        cc,nc,tt,ct,callers = vals
        edges = []
        for caller, value in callers.items():
            # cProfile supplies (primitive, total, exclusive, inclusive) counts.
            if isinstance(value, tuple) and len(value)==4:
                edges.append({'caller':ident(caller),'calls':value[1],'self_s':value[2],'cumulative_s':value[3]})
        edges.sort(key=lambda e:(-e['cumulative_s'],e['caller']))
        return {'function':ident(key),'primitive_calls':cc,'calls':nc,'self_s':tt,
                'cumulative_s':ct,'callers':edges[:8]}
    rows = [record(k,v) for k,v in stats.items()]
    owned = [r for r in rows if not Path(r['function'][0]).is_absolute() and
             (root/r['function'][0]).is_file()]
    def top(rows, metric):return sorted(rows,key=lambda r:(-r[metric],r['function']))[:limit]
    return {'functions':len(rows),'total_calls':sum(r['calls'] for r in rows),
            'top_self':top(rows,'self_s'),'top_cumulative':top(rows,'cumulative_s'),
            'candidate_self':top(owned,'self_s'),'candidate_cumulative':top(owned,'cumulative_s'),
            'candidate_calls':top(owned,'calls')}


def worker(profile, reports, tests):
    import pytest
    class Capture:
        def __init__(self): self.rows=[]
        def pytest_runtest_logreport(self, report):
            self.rows.append({'nodeid':report.nodeid,'phase':report.when,'outcome':report.outcome,
                              'duration_s':report.duration})
    capture=Capture(); profiler=cProfile.Profile() if profile else None
    if profiler: profiler.enable()
    try: return int(pytest.main(['-q','-p','no:cacheprovider',*tests],plugins=[capture]))
    finally:
        if profiler:
            profiler.disable();profiler.dump_stats(str(profile))
        reports.write_text(json.dumps(capture.rows,indent=2)+'\n')


def run(root, out, manifest, source_ref, names, repeats, mode, timeout, limit):
    root=root.resolve();out=out.resolve()
    if out.is_relative_to(root): raise ValueError('output must be outside candidate')
    pins=source_cut(root,manifest)
    for name in names:
        for test in WORKLOADS[name]:
            if test not in pins:raise ValueError('workload not pinned: '+test)
    out.mkdir(parents=True,exist_ok=False)
    receipt={'manifest_blob':manifest,'source_ref_label':source_ref,'pins':len(pins),
             'python':sys.version,'executable':sys.executable,'platform':platform.platform(),
             'mode':mode,'runs':[],'scope':'source court subprocesses; no installed or native claim'}
    def save():
        tmp=out/'receipt.tmp';tmp.write_text(json.dumps(receipt,indent=2)+'\n');tmp.replace(out/'receipt.json')
    save()
    env=os.environ.copy();env['PYTHONDONTWRITEBYTECODE']='1';env['PYTEST_DISABLE_PLUGIN_AUTOLOAD']='1'
    # Use candidate root for source imports; remove caller's Python path overrides.
    env.pop('PYTHONPATH',None);env.pop('PYTEST_ADDOPTS',None);env.pop('PYTEST_PLUGINS',None)
    env['PYTHONPATH']=str(root)
    for name in names:
        for i in range(repeats):
            for kind in (('plain','profile') if mode=='both' else (mode,)):
                tag=f'{name}-{i+1}-{kind}';log=out/(tag+'.log');reports=out/(tag+'.reports.json');profile=out/(tag+'.pstats')
                source_cut(root,manifest)
                cmd=[sys.executable,str(Path(__file__).resolve()),'--worker',str(reports),
                     str(profile) if kind=='profile' else '-',*WORKLOADS[name]]
                start=time.perf_counter();rc=None;timed_out=False
                with log.open('wb') as f:
                    try:rc=subprocess.run(cmd,cwd=root,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=timeout).returncode
                    except subprocess.TimeoutExpired:timed_out=True
                row={'workload':name,'repeat':i+1,'mode':kind,'tests':list(WORKLOADS[name]),
                     'wall_s':time.perf_counter()-start,'returncode':rc,'timeout':timed_out,'log':log.name,
                     'reports':reports.name if reports.exists() else None}
                if reports.exists():row['phases']=json.loads(reports.read_text())
                if profile.exists():
                    row['profile']=profile.name;row['statistics']=summarize(profile,root,limit)
                receipt['runs'].append(row);save()
                source_cut(root,manifest)
                if timed_out or rc!=0:return 1
    return 0


def main():
    if len(sys.argv)>1 and sys.argv[1]=='--worker':
        return worker(None if sys.argv[3]=='-' else Path(sys.argv[3]),Path(sys.argv[2]),sys.argv[4:])
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--candidate',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--manifest-blob',required=True);p.add_argument('--source-ref',required=True)
    p.add_argument('--workload',choices=tuple(WORKLOADS),action='append',required=True)
    p.add_argument('--repeat',type=int,default=1);p.add_argument('--mode',choices=('plain','profile','both'),default='both')
    p.add_argument('--timeout',type=int,default=3600);p.add_argument('--top',type=int,default=30)
    args=p.parse_args()
    if min(args.repeat,args.timeout,args.top)<1:p.error('positive repeat, timeout and top required')
    return run(args.candidate,args.out,args.manifest_blob,args.source_ref,args.workload,args.repeat,args.mode,args.timeout,args.top)

if __name__=='__main__':sys.exit(main())
