"""C122/C123 advance exact excerpt; controlled lifecycle/compilation, actual Boolean solver court."""
from ctypes import CDLL,c_void_p,c_char_p
from dataclasses import dataclass
from itertools import product
from types import SimpleNamespace as N,ModuleType
from random import Random
from time import perf_counter
from statistics import median
from pathlib import Path
import sys

class Held(Exception):pass
m=ModuleType('mastra.families');m.Held=Held;sys.modules[m.__name__]=m
class Hold(Exception):pass

def require(ok,message):
    if not ok:raise Hold(message)
def integer(x):return type(x) is int and x>=0
def key(x):return x

trace=[]
def decode(packet):return ('decoded',packet)
def lifecycle(parent,field,packet):
    trace.append(('lifecycle',parent.origins,parent.history,field,packet))
    return ('life',packet),('roster',packet),None,None,None,None,None
m=ModuleType('C120_FORMATION_LIFECYCLE');m.lifecycle=lifecycle;sys.modules[m.__name__]=m
def compile_field(parent,field,p,*,admitted):
    require(p in admitted,'unadmitted');return p.field,('claims',p.packet),('relations',p.packet),('lineage',p.packet)
def _episode(f,chosen,*args):
    trace.append(('episode',chosen,args))
    return chosen


def load(name):
    ns=dict(dataclass=dataclass,product=product,require=require,integer=integer,key=key,compile_field=compile_field,_episode=_episode,decode=decode)
    exec(Path(__file__).with_name(name+'.py').read_text(),ns);return ns
old=load('pre');new=load('post')

class Choice:
    def __init__(self,k):self.k=k
    def __eq__(self,b):return self.k,b
class Field:
    def __init__(self,n,models,*,partial_hold=False,leaf_hold=None):
        self.rules=tuple(range(n));self.choices={k:Choice(k) for k in self.rules};self.models=tuple(models);self.checks=0
        self.partial_hold=partial_hold;self.leaf_hold=leaf_hold
    def _sat(self,*pairs):
        self.checks+=1
        if self.partial_hold and len(pairs)<len(self.rules):raise Held('partial unresolved')
        bits=tuple(b for _,b in pairs)
        if len(pairs)==len(self.rules) and bits==self.leaf_hold:raise Held('leaf unresolved')
        return any(all(v[k]==b for k,b in pairs) for v in self.models)


def run(ns,fields,budget):
    parent=N(origins=('historical-origin',),history=('prior-event',),assumption_ids=('prior-hypothesis',));proposals=tuple(N(packet=str(i),field=f) for i,f in enumerate(fields));ad=(parent,*proposals)
    trace.clear()
    a=ns['advance'](parent,'parent-field',proposals,admitted=ad,schedule_budget=budget)
    for i in range(0,len(trace),2):
        typ,origins,history,field,packet=trace[i];assert typ=='lifecycle' and origins==parent.origins and history==parent.history and field=='parent-field'
        typ,chosen,args=trace[i+1];assert typ=='episode' and args==(parent.origins,parent.history,parent.assumption_ids+(packet[1],),('claims',packet[1]),('relations',packet[1]),('lineage',packet[1]),('roster',packet),('life',packet))
    return a.state,tuple((chosen,fields.index(f)) for chosen,f in a.episodes),a.visited,a.held,a.selected,a.probability,tuple(trace)


def court():
    rng=Random(91);cases=0
    for _ in range(160):
        n=rng.randrange(1,10);space=list(product((False,True),repeat=n));models=rng.sample(space,rng.randrange(min(30,len(space))+1))
        m2=rng.sample(space,rng.randrange(min(20,len(space))+1));a=Field(n,models);b=Field(n,m2)
        total=2*len(space)
        for cap in (1,len(space),total-1,total,total+1,rng.randrange(1,total+1)):
            expected=run(old,(a,b),cap);actual=run(new,(a,b),cap);assert expected==actual,(n,cap,expected,actual);cases+=1
            if cap>=total:
                assert actual[1]==tuple((tuple(k for k,v in enumerate(m) if v),i) for i,ms in enumerate((models,m2)) for m in sorted(ms))
    print(f'{cases} complete advance and exact logical budget comparisons; independent Boolean-world oracle; identical lifecycle/roster/history emission traces')
    models=[(False,)*7,(True,)*7]
    for partial in (False,True):
        for leaf in models:
            f=Field(7,models,partial_hold=partial,leaf_hold=leaf);g=Field(7,models)
            a=run(old,(f,g),256);b=run(new,(f,g),256);assert a==b and a[0]=='UNSEARCHED_OWNER_HOLD'
    f=Field(7,models,partial_hold=True);g=Field(7,models,partial_hold=True);assert run(old,(f,g),256)==run(new,(f,g),256)
    assert run(old,(None,g),128)==run(new,(None,g),128)
    print('four full-leaf holds, unresolved-prefix fallback and inactive trigger conservation')


class Native:
    lib=CDLL('libz3.so.4')
    lib.Z3_mk_config.restype=c_void_p;lib.Z3_mk_context.argtypes=[c_void_p];lib.Z3_mk_context.restype=c_void_p
    lib.Z3_del_config.argtypes=[c_void_p];lib.Z3_del_context.argtypes=[c_void_p]
    lib.Z3_eval_smtlib2_string.argtypes=[c_void_p,c_char_p];lib.Z3_eval_smtlib2_string.restype=c_char_p
    def __init__(self,n):
        self.rules=tuple(range(n));self.choices={k:Choice(k) for k in self.rules};self.checks=0
        cfg=self.lib.Z3_mk_config();self.ctx=self.lib.Z3_mk_context(cfg);self.lib.Z3_del_config(cfg)
        # Generated material-like exclusions: eleven independently denied
        # activities, two possible acts sharing one physical resource.
        decl=' '.join(f'(declare-const x{k} Bool)' for k in self.rules)
        restrictions=' '.join(f'(assert (not x{k}))' for k in self.rules[:-2])
        self.eval(decl+restrictions+f'(assert (not (and x{n-2} x{n-1})))')
    def eval(self,s):return self.lib.Z3_eval_smtlib2_string(self.ctx,s.encode()).decode().strip()
    def _sat(self,*pairs):
        self.checks+=1;constraints=' '.join(f'(assert {"x"+str(k) if b else "(not x"+str(k)+")"})' for k,b in pairs)
        ans=self.eval('(push) '+constraints+' (check-sat) (pop)')
        if ans=='unknown':raise Held('unknown')
        assert ans in ('sat','unsat'),ans
        return ans=='sat'
    def close(self):self.lib.Z3_del_context(self.ctx)


def bench():
    times=[[],[]];counts=[]
    for trial in range(3):
        for i,ns in enumerate((old,new)):
            fs=(Native(13),Native(13));t=perf_counter()
            try:out=run(ns,fs,16384);times[i].append(perf_counter()-t);count=sum(f.checks for f in fs)
            finally:
                for f in fs:f.close()
            if trial==0:counts.append(count)
            if i==0:expected=out
            else:assert out==expected
    assert out[0]=='COMPLETE_BOUNDED_MODELED_SUCCESSORS' and len(out[1])==6 and out[2]==16384
    print(f'actual libz3 Boolean solver: 2 alternatives, 16384 logical leaves, 6 schedules; checks {counts[0]} -> {counts[1]}; 3 trials median {median(times[0]):.6f} -> {median(times[1]):.6f}s')
    fs=(Native(13),Native(13))
    try:assert run(new,fs,16383)[0:3]==('UNSEARCHED_SCHEDULE_BUDGET',(),16383)
    finally:
        for f in fs:f.close()
    print('one-below total budget returns empty held result')

if __name__=='__main__':court();bench()
