"""Reuse one freshly verified family only inside C73, with cold foreign paths."""
from pathlib import Path
from statistics import median
from time import perf_counter
import gc
import test_D111 as d
from records_more import history as h,lineage as l,role as r,material as m
P=Path(__file__).parent

def load(version):
    fields,counts=d.load('D111')
    if version=='D113':
        for name in ('c93_owner_D113.py','c93_post_D113.py','c93_receive_D113.py'):
            exec((P/name).read_text(),r.__dict__)
        original=r._prepare
        def counted(*a,**kw):counts['opportunity']+=1;return original(*a,**kw)
        r._prepare=counted
        ns=fields.__globals__;exec((P/'c73_post_D113.py').read_text(),ns);fields=ns['fields']
    return fields,counts

def run(version,p,ad,seed=2,width=4,windows=3,**kw):
    return d.d110.prior.run('post',p,ad,seed,width,windows,loaded=load(version),**kw)

def equivalent(a,b,ac,bc):
    assert a==b
    assert all(ac[k]==bc[k] for k in ('opportunity','compose','terminal'))
    assert ac['family']-bc['family'] in (0,1)
    if len(a)==4 and not (type(a[-1]) is tuple and a[-1] and a[-1][0]=='held'):
        assert ac['family']==bc['family']+1,(ac,bc)
    if ac['family']==bc['family']:
        assert ac==bc
    else:
        # Every independent formation retained; one fewer complete family replay.
        assert ac['material_search']-bc['material_search']==2
        assert ac['gate_search']-bc['gate_search']==2
        assert ac['material_validation']-bc['material_validation']==2*len(a[0].formations)
        assert ac['gate_validation']-bc['gate_validation']==2*len(a[0].formations)

def court():
    load('D111');n=0
    for seed in range(10):
        p,ad=d.d110.d.fixture(2+seed%2,seed,wide=seed%3==0)
        for budgets in (None,{'node_budget':1},{'opportunity_budget':1},{'collision_budget':1}):
            a,ac=run('D111',p,ad,seed,2+seed%3,2,budgets=budgets);b,bc=run('D113',p,ad,seed,2+seed%3,2,budgets=budgets);equivalent(a,b,ac,bc);n+=1
    p,ad=d.d110.d.fixture(3)
    for drop in ('formation','ledger','access','binding'):
        a,ac=run('D111',p,ad,drop=drop);b,bc=run('D113',p,ad,drop=drop);assert a==b and a[-1][0]=='held';equivalent(a,b,ac,bc);n+=1
    print(n,'complete composed output/budget/revocation comparisons; one fewer family replay on qualified complete paths',flush=True)
    # Verify foreign or mutable admission falls back to the original replay.
    fields,c=load('D113');f=l.receive(p,admitted=ad);s=d.d110.prior.source(f,2,3,2);ad=(*ad,*r._source_dependencies(s));q=r.prepare(s,admitted=ad);ad=(*ad,*r.dependencies(q));root=r.receive(q,admitted=ad,warrant='independent');ad=(*ad,root)
    for carrier in (list(ad),(*ad,object())):
        before=c['family'];assert r._verify_with_family(root,admitted=carrier) is None;assert c['family']==before+1
        before=c['family'];out=fields(root,admitted=carrier);assert c['family']==before+2 and out
    before=c['family'];assert r._verify_with_family(root,admitted=ad)==f;assert c['family']==before+1
    print('cold mutable/foreign carrier and exact fresh replay controls',flush=True)

def bench(n,trials):
    load('D111');p,ad=d.d110.d.fixture(n);expected=None;times=[[],[]];counts=[]
    for trial in range(trials):
        for i in ((0,1) if trial%2==0 else (1,0)):
            loaded=load(('D111','D113')[i]);gc.collect();start=perf_counter();out,c=d.d110.prior.run('post',p,ad,2,4,3,loaded=loaded);times[i].append(perf_counter()-start)
            if expected is None:expected=out
            assert out==expected;counts.append(c);del out
    equivalent(expected,expected,counts[0],counts[1])
    print('composed',len(p.candidates),'lineages',len(expected[1].assignments),'assignments; balanced',trials,'trials',*[round(median(v),6) for v in times], 'raw',times,'counters',counts[:2],flush=True)

if __name__=='__main__':court();bench(3,4)
