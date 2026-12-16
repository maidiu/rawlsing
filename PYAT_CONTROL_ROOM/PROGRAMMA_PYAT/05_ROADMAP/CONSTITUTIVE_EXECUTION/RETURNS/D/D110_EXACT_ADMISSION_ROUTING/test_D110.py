"""Exact class-routed admission membership and composed historical workload."""
from dataclasses import dataclass, asdict, is_dataclass, replace
from hashlib import sha256
from json import dumps
from pathlib import Path
from random import Random
from statistics import median
from time import perf_counter
import gc
import test_D109 as prior
import test_D107 as d
from records_more import material as m, gate as g, history as h, lineage as l, terminal as t, role as r
P=Path(__file__).parent


def member_court():
    d.load('post');contains=m._admission_contains;rng=Random(110);n=0
    pools=(tuple(m.Resource(str(i),'unit','account') for i in range(80)),tuple(m.Recipe('work',str(i),0,1) for i in range(80)),tuple(g.GateRule(((str(i),),)) for i in range(80)),tuple(r.Access(str(i),None,'receipt','warrant') for i in range(80)))
    all_rows=tuple(x for group in pools for x in group)+(None,True,1,'x',(),('x',),[1])
    for seed in range(150):
        ad=tuple(rng.choices(all_rows,k=64+seed%120));check=contains(ad)
        for x in rng.choices(all_rows,k=50):
            assert check(x)==(x in ad);n+=1
        for group in pools:
            x=replace(group[seed%80]);assert check(x)==(x in ad);n+=1
    # Foreign cross-class equality and refusal must execute in original
    # order, including before a matching native record. Same-class foreign
    # descendants also remain in incumbent equality traversal.
    calls=[]
    class Foreign:
        def __init__(self,name,answer=False,fail=False):self.name=name;self.answer=answer;self.fail=fail
        def __eq__(self,other):
            calls.append(self.name)
            if self.fail:raise RuntimeError(self.name)
            return self.answer
    target=m.Resource('target','unit','account')
    for prefix in ((Foreign('false'),Foreign('yes',True)),(Foreign('false'),Foreign('bad',fail=True)),(Foreign('false'),),()):
        ad=(*pools[1],*prefix,target,Foreign('later',fail=True));out=[]
        for fn in (lambda x:x in ad,contains(ad)):
            calls.clear()
            try:value=('ok',fn(target))
            except RuntimeError as e:value=('error',str(e))
            out.append((value,tuple(calls)))
        assert out[0]==out[1],out
    # Unknown metaclass with unhashable class object must never be indexed.
    class Meta(type):__hash__=None
    class Strange(metaclass=Meta):pass
    x=Strange();ad=(*pools[0],x);assert contains(ad)(x)==(x in ad)
    # A mutable same-class field can change equality; the index does not
    # cache any prior result or hash and sees current same-class values.
    x=m.Resource(['a'],'unit','account');ad=(*pools[1],x);check=contains(ad);assert check(m.Resource(['a'],'unit','account'));x.key.append('b');assert not check(m.Resource(['a'],'unit','account')) and check(m.Resource(['a','b'],'unit','account'))
    for ad in (list(pools[0]),tuple(pools[0][:4])):assert contains(ad)(pools[0][0])
    print(n,'exact heterogeneous membership comparisons; foreign order/true/refusal, unhashable metaclass, mutable same-class and cold carrier controls')


def load(version):
    fields,counts=prior.load('post')
    if version=='D105-108':return fields,counts
    # Re-execute exact D110 dependency splices in existing owner namespaces.
    # Keep the same counters on each public operation.
    def counted(fn,key):
        def call(*a,**kw):counts[key]+=1;return fn(*a,**kw)
        return call
    exec((P/'c86_post_D110.py').read_text(),l.__dict__);exec((P/'c86_receive_post_D110.py').read_text(),l.__dict__);l.receive=counted(l.receive,'family');r.receive_lineages=l.receive
    exec((P/'c93_post_D110.py').read_text(),r.__dict__);exec((P/'c93_receive_D110.py').read_text(),r.__dict__);r.prepare=counted(r.prepare,'opportunity')
    ns=fields.__globals__;exec((P/'c73_post_D110.py').read_text(),ns)
    return ns['fields'],counts


def run(version,p,ad,seed,width,windows,**kw):return prior.run('post',p,ad,seed,width,windows,loaded=load(version),**kw)


def court():
    prior.load('post');n=0
    for seed in range(10):
        p,ad=d.fixture(2+seed%2,seed,wide=seed%3==0)
        for budgets in (None,{'node_budget':1},{'opportunity_budget':1},{'collision_budget':1}):
            a,ac=run('D105-108',p,ad,seed,2+seed%3,2,budgets=budgets);b,bc=run('D110',p,ad,seed,2+seed%3,2,budgets=budgets);assert a==b and ac==bc;n+=1
    p,ad=d.fixture(3)
    for drop in ('formation','ledger','access','binding'):
        a,ac=run('D105-108',p,ad,1,3,2,drop=drop);b,bc=run('D110',p,ad,1,3,2,drop=drop);assert a==b and ac==bc and a[-1][0]=='held';n+=1
    print(n,'complete composed comparisons, all operation and validation counts unchanged')


def bench():
    for n,width,windows in ((2,3,2),(3,4,3)):
        prior.load('post');p,ad=d.fixture(n);a,ac=run('D105-108',p,ad,2,width,windows);b,bc=run('D110',p,ad,2,width,windows);assert a==b and ac==bc
        times=[[],[]]
        for trial in range(4):
            for i in ((0,1) if trial%2==0 else (1,0)):
                loaded=load(('D105-108','D110')[i]);gc.collect();start=perf_counter();out,c=prior.run('post',p,ad,2,width,windows,loaded=loaded);times[i].append(perf_counter()-start);assert out==a and c==ac;del out,c
        print('complete composed',len(p.candidates),'lineages',len(a[1].assignments),'assignments, balanced four trials',*[round(median(v),6) for v in times],'raw',times)

if __name__=='__main__':member_court();court();bench()
