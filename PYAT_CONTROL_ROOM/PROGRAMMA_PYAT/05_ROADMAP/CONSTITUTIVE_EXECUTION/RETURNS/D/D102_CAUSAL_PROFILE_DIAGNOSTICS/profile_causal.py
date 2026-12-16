"""D102: causal caller inspection and separate mkdir-attempt trace of D86 courts.
Trusted owner profiles only. No candidate source mutation or native authority.
"""
import argparse
from collections import deque
import hashlib
import json
import os
from pathlib import Path
import pstats
import subprocess
import sys
import threading
import time

from profile_workloads import WORKLOADS, source_cut


def file_label(name,root):
    # Lexical redaction: never inspect directory contents or record path args.
    if name=='~' or name.startswith('<'):return name
    p=Path(os.path.abspath(name))
    try:return str(p.relative_to(root))
    except ValueError:return p.name+'@'+hashlib.sha256(str(p).encode()).hexdigest()[:12]


def ident(key,root):return [file_label(key[0],root),key[1],key[2]]


def edge_counts(v):
    if isinstance(v,tuple) and len(v)==4:
        return dict(primitive_calls=v[0],calls=v[1],self_s=v[2],cumulative_s=v[3])
    return dict(calls=v) if type(v) is int else dict(unsupported=True)


def caller_graph(stats,root,focus,depth=6,edge_cap=4096):
    """Bounded reverse edge graph, not additive timing or stack samples."""
    if not 1<=depth<=12 or edge_cap<1:raise ValueError('positive bounded graph limits required')
    targets=sorted(k for k in stats if focus in k[2]);truncated=len(targets)>64;targets=targets[:64]
    q=deque((k,0) for k in targets);distance={k:0 for k in targets};edges=[];seen=set();frontier=set()
    while q:
        callee,d=q.popleft()
        callers=stats.get(callee,(0,0,0,0,{}))[4]
        if d>=depth:
            if callers:frontier.add(callee)
            continue
        for caller,v in sorted(callers.items(),key=lambda row:row[0]):
            key=(caller,callee)
            if key in seen:continue
            if len(edges)>=edge_cap:
                truncated=True;frontier.add(callee);break
            seen.add(key);edges.append(dict(caller=ident(caller,root),callee=ident(callee,root),
                callee_depth=d,**edge_counts(v)))
            if caller not in distance:
                distance[caller]=d+1;q.append((caller,d+1))
    return dict(focus=focus,matched=len(targets),targets=[dict(function=ident(k,root),
            primitive_calls=stats[k][0],calls=stats[k][1],self_s=stats[k][2],cumulative_s=stats[k][3]) for k in targets],
            edges=edges,frontier=[ident(k,root) for k in sorted(frontier)],truncated=truncated or bool(frontier),
            interpretation='aggregate direct caller edges only; do not sum across graph levels or infer exclusive path attribution')


def hash_file(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def analyze(root,manifest,source_ref,profile,out,focus,depth,edge_cap):
    root=root.resolve();out=out.resolve()
    if out.is_relative_to(root):raise ValueError('output must be outside candidate')
    pins=source_cut(root,manifest);sha=hash_file(profile)
    stats=pstats.Stats(str(profile)).stats
    result=dict(source_ref_label=source_ref,manifest_blob=manifest,pins=len(pins),profile_sha256=sha,
                provenance='caller-supplied trusted profile; manifest verifies current candidate, not origin of prior profile',
                graphs=[caller_graph(stats,root,f,depth,edge_cap) for f in focus])
    source_cut(root,manifest)
    if hash_file(profile)!=sha:raise ValueError('profile changed while reading')
    with out.open('x') as f:json.dump(result,f,indent=2);f.write('\n')
    return result


class MkdirTrace:
    """Measure original Python os.mkdir calls without examining their arguments."""
    def __init__(self,root,depth=8,cap=4096):
        self.root=root;self.depth=depth;self.cap=cap;self.lock=threading.Lock()
        self.totals={};self.stacks={};self.overflow={};self.dropped=0

    @staticmethod
    def add(target,outcome,elapsed):
        row=target.setdefault(outcome,dict(calls=0,syscall_ns=0))
        row['calls']+=1;row['syscall_ns']+=elapsed

    def record(self,frame,outcome,elapsed):
        stack=[]
        while frame is not None and len(stack)<self.depth:
            c=frame.f_code;stack.append((file_label(c.co_filename,self.root),frame.f_lineno,c.co_name));frame=frame.f_back
        key=tuple(stack)
        with self.lock:
            self.add(self.totals,outcome,elapsed)
            if key not in self.stacks and len(self.stacks)>=self.cap:self.add(self.overflow,outcome,elapsed)
            else:self.add(self.stacks.setdefault(key,{}),outcome,elapsed)

    def wrap(self,original):
        def traced(*args,**kwargs):
            start=time.perf_counter_ns();outcome='RETURNED'
            try:return original(*args,**kwargs)
            except FileExistsError:
                outcome='EEXIST';raise
            except BaseException:
                outcome='OTHER_ERROR';raise
            finally:
                elapsed=time.perf_counter_ns()-start
                try:self.record(sys._getframe(1),outcome,elapsed)
                except Exception:
                    # Diagnostic failure must not replace the original result.
                    with self.lock:self.dropped+=1
        return traced

    def report(self):
        with self.lock:
            stacks=[dict(stack=k,outcomes=v) for k,v in self.stacks.items()]
            stacks.sort(key=lambda x:(-sum(v['syscall_ns'] for v in x['outcomes'].values()),x['stack']))
            return dict(totals=self.totals,stacks=stacks,overflow=self.overflow,dropped=self.dropped,
                depth=self.depth,cap=self.cap,scope='Python os.mkdir attempts during pytest; RETURNED is successful call, EEXIST may be file or directory; no path arguments, no native/subprocess syscall coverage; trace overhead not plain timing')


def trace_worker(reports,trace,tests):
    import pytest
    class Capture:
        def __init__(self):self.rows=[]
        def pytest_runtest_logreport(self,report):self.rows.append(dict(nodeid=report.nodeid,phase=report.when,outcome=report.outcome,duration_s=report.duration))
    c=Capture();t=MkdirTrace(Path.cwd());original=os.mkdir
    os.mkdir=t.wrap(original)
    try:return int(pytest.main(['-q','-p','no:cacheprovider',*tests],plugins=[c]))
    finally:
        os.mkdir=original
        reports.write_text(json.dumps(c.rows,indent=2)+'\n')
        trace.write_text(json.dumps(t.report(),indent=2)+'\n')


def test_paths(pins,workloads,tests):
    selected=tuple(t for w in workloads for t in WORKLOADS[w])+tuple(tests)
    if not selected:raise ValueError('choose a workload or exact pinned test')
    for t in selected:
        path=t.split('::',1)[0]
        if t.startswith('-') or path not in pins or not Path(path).name.startswith('test_') or not path.endswith('.py'):
            raise ValueError('not an exact pinned test: '+t)
    return selected


def trace_run(root,manifest,source_ref,out,workloads,tests,timeout):
    root=root.resolve();out=out.resolve()
    if out.is_relative_to(root):raise ValueError('output must be outside candidate')
    pins=source_cut(root,manifest);selected=test_paths(pins,workloads,tests)
    out.mkdir(parents=True,exist_ok=False)
    reports=out/'phases.json';trace=out/'mkdir.json';log=out/'trace.log'
    env=os.environ.copy();env['PYTHONDONTWRITEBYTECODE']='1';env['PYTEST_DISABLE_PLUGIN_AUTOLOAD']='1'
    for k in ('PYTHONPATH','PYTEST_ADDOPTS','PYTEST_PLUGINS'):env.pop(k,None)
    env['PYTHONPATH']=str(root)
    start=time.perf_counter();rc=None;timed_out=False
    with log.open('wb') as f:
        try:rc=subprocess.run([sys.executable,str(Path(__file__).resolve()),'--trace-worker',str(reports),str(trace),*selected],
                              cwd=root,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=timeout).returncode
        except subprocess.TimeoutExpired:timed_out=True
    result=dict(source_ref_label=source_ref,manifest_blob=manifest,pins=len(pins),tests=selected,python=sys.version,
                returncode=rc,timeout=timed_out,trace_wall_s=time.perf_counter()-start,
                phases=reports.name if reports.exists() else None,trace=trace.name if trace.exists() else None,log=log.name,
                scope='separate instrumented source run, not plain benchmark or native installed evidence')
    try:source_cut(root,manifest);result['postcheck']='PASS'
    except (OSError,ValueError,KeyError) as e:result['postcheck']='FAIL';result['postcheck_error']=type(e).__name__+': '+str(e)
    (out/'receipt.json').write_text(json.dumps(result,indent=2)+'\n')
    return 0 if rc==0 and not timed_out and result['postcheck']=='PASS' else 1


def main():
    if len(sys.argv)>1 and sys.argv[1]=='--trace-worker':return trace_worker(Path(sys.argv[2]),Path(sys.argv[3]),sys.argv[4:])
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='operation',required=True)
    a=sub.add_parser('callers');t=sub.add_parser('trace')
    for sp in (a,t):
        sp.add_argument('--candidate',type=Path,required=True);sp.add_argument('--manifest-blob',required=True)
        sp.add_argument('--source-ref',required=True);sp.add_argument('--out',type=Path,required=True)
    a.add_argument('--profile',type=Path,required=True);a.add_argument('--focus',action='append',required=True)
    a.add_argument('--depth',type=int,default=6);a.add_argument('--edge-cap',type=int,default=4096)
    t.add_argument('--workload',choices=tuple(WORKLOADS),action='append',default=[]);t.add_argument('--test',action='append',default=[])
    t.add_argument('--timeout',type=int,default=3600)
    x=p.parse_args()
    if x.operation=='callers':
        analyze(x.candidate,x.manifest_blob,x.source_ref,x.profile,x.out,x.focus,x.depth,x.edge_cap);return 0
    if x.timeout<1:p.error('positive timeout required')
    return trace_run(x.candidate,x.manifest_blob,x.source_ref,x.out,x.workload,x.test,x.timeout)

if __name__=='__main__':sys.exit(main())
