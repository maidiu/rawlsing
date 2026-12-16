"""Actual C67/C69 local law searches, C72 history and C86 prepare/receive on generated records."""
from dataclasses import dataclass, asdict, is_dataclass, replace
from hashlib import sha256
from json import dumps
from pathlib import Path
from itertools import product, combinations
from functools import lru_cache
from random import Random
from statistics import median
from time import perf_counter
from math import factorial
import gc
from records_more import material as m, gate as g, history as h, lineage as l

P=Path(__file__).parent
class DiscoveryHold(ValueError):pass
class _Bound(Exception):pass
def _nat(x):return type(x) is int and x>=0
KINDS=('resources','accounts','practices','gates','controllers')

def load(version):
    counts=dict(material_search=0,material_validation=0,gate_search=0,gate_validation=0)
    for module in (m,g,h,l):
        module.__dict__.update(DiscoveryHold=DiscoveryHold,_nat=_nat,product=product,combinations=combinations,lru_cache=lru_cache,replace=replace,asdict=asdict,is_dataclass=is_dataclass,sha256=sha256,dumps=dumps)
    exec((P/'post.py').read_text(),m.__dict__)
    exec((P/'material.py').read_text(),m.__dict__)
    exec((P/'gate.py').read_text(),g.__dict__)
    exec((P/'gate_replay.py').read_text(),g.__dict__)
    def counted(fn,key):
        def call(*a,**kw):counts[key]+=1;return fn(*a,**kw)
        return call
    m.discover=counted(m.discover,'material_search');m._validate=counted(m._validate,'material_validation')
    g.discover_gate=counted(g.discover_gate,'gate_search');g._gate_inputs=counted(g._gate_inputs,'gate_validation')
    h.__dict__.update(discover=m.discover,discover_gate=g.discover_gate)
    exec((P/'c72_helpers.py').read_text(),h.__dict__);exec((P/f'c72_{version}.py').read_text(),h.__dict__)
    l.__dict__.update(Epoch=h.Epoch,Lineage=h.Lineage,Continuity=h.Continuity,HistoryIntent=h.HistoryIntent,KINDS=KINDS,_Bound=_Bound,digest=m.digest,discover_history=h.discover_history,_vocabulary=h._vocabulary)
    exec((P/'c86_owner.py').read_text(),l.__dict__);exec((P/'c86_post.py').read_text(),l.__dict__)
    # Exact incumbent C86 candidate-dependency traversal.
    exec('def candidate_dependencies(p):\n    return tuple(dict.fromkeys(x for h in p.candidates for x in (h,*(y for c in h.continuities\n        for y in (c,*(g for kind in KINDS for g in getattr(c,kind)))))))\n',l.__dict__)
    exec((P/f'c86_receive_{version}.py').read_text(),l.__dict__)
    return counts


def fixture(n,seed=0,*,wide=False,contradict=False,changed=False):
    rng=Random(seed);es=[]
    for tick in (1,2):
        resources=tuple(m.Resource('r'+str(i),'unit','account') for i in range(n))
        domains=tuple(m.RecipeDomain('work',r.key,(0,4),(0,4),'domain') for r in resources)
        p=m.Premise('site','regime',tick,resources,domains,'warrant')
        # Every coefficient is independently constrained by gross debit and
        # credit, except one deliberately ambiguous resource on wide courts.
        ledgers=tuple(m.Ledger(f'l{tick}:{i}','regime',tick,r.key,(('work',1),),10,9,None if wide and i==0 else (11 if changed and tick==2 else 10),(0,0),(0,0),'receipt','complete') for i,r in enumerate(resources))
        actors=tuple('c'+str(i) for i in range(n));gp=g.GatePremise('site','regime','gate',tick,actors,'warrant')
        ds=tuple(g.Decision(f'd{tick}:{i}',gp,tick,tuple(a for a in actors if a!=x),False,'receipt','complete') for i,x in enumerate(actors))
        ds=(*ds,g.Decision(f'd{tick}:all',gp,tick,actors,True,'receipt','complete'))
        if contradict and tick==2:ds=(*ds,g.Decision(f'd{tick}:conflict',gp,tick,actors,False,'conflicting receipt','complete'))
        es.append(h.Epoch(tick,p,ledgers,(h.GateEvidence(gp,ds),),'warrant'))
    ov,nv=map(h._vocabulary,es);menus=[]
    for k in KINDS:
        links=tuple((a,b) for a,b in product(sorted(ov[k]),sorted(nv[k])) if seed==0 or a==b or rng.randrange(3))
        menus.append(l.Menu(k,links,(),(),1,1,False,'independent relation'))
    adj=l.Adjacent(1,2,tuple(menus),(),(),'independent adjacency')
    s=l.Search('site',tuple(es),(adj,),seed%2,'correspondence','product','search')
    ad=l.source_dependencies(s);p=l.prepare(s,admitted=ad);assert p.state=='COMPLETE_BOUNDED_LINEAGE_MENU'
    return p,(*ad,p,*l.candidate_dependencies(p))


def run(version,p,ad,limits=None):
    counts=load(version)
    try:return l.receive(p,admitted=ad,history_limits=limits),counts
    except (DiscoveryHold,TypeError) as e:return ('held',type(e).__name__,str(e)),counts


def court():
    load('pre');comparisons=0;states=set()
    for seed in range(12):
        p,ad=fixture(2+seed%2,seed,wide=seed%4==0,contradict=seed%5==0,changed=seed%3==0)
        for limits in (None,{'material_limits':{'budget':1}},{'gate_limits':{'actor_budget':1}},{'state_budget':1},{'edge_budget':1},{'material_limits':{'alternative_budget':1}},{'gate_limits':{'node_budget':1}},{'gate_limits':{'bad':1}}):
            a,ac=run('pre',p,ad,limits);b,bc=run('post',p,ad,limits);assert a==b,(seed,limits,a,b)
            assert ac['material_validation']==bc['material_validation'] and ac['gate_validation']==bc['gate_validation'],(ac,bc)
            if not isinstance(a,tuple):states.add(a.state)
            comparisons+=1
    p,ad=fixture(3)
    a,ac=run('pre',p,list(ad));b,bc=run('post',p,list(ad));assert a==b and ac==bc
    # Each candidate is still independently admitted, every epoch ledger
    # and decision remains live, and a revoked source must refuse both paths.
    drops=(p,p.candidates[-1],p.candidates[-1].continuities[0],p.search.epochs[0].ledgers[0],p.search.epochs[1].gates[0].decisions[0])
    for drop in drops:
        sub=tuple(x for x in ad if x!=drop);a,_=run('pre',p,sub);b,_=run('post',p,sub);assert a==b and a[0]=='held';comparisons+=1
    print(comparisons,'full C86 receive/history/budget/refusal comparisons;',sorted(states),'mutable admission cold parity')
    # Direct cache witness: a successful hit revalidates exact current source;
    # distinct limits and unsearched branches never borrow an old result.
    counts=load('post');e=p.search.epochs[0];replay=h._material_replayer()
    x=replay(e.material,e.ledgers,admitted=ad);y=replay(e.material,e.ledgers,admitted=ad);assert x==y and x is not y and counts['material_search']==1 and counts['material_validation']==2
    for _ in range(2):assert replay(e.material,e.ledgers,admitted=ad,budget=1).state=='UNSEARCHED'
    assert counts['material_search']==3 and counts['material_validation']==4
    try:replay(e.material,e.ledgers,admitted=tuple(z for z in ad if z!=e.ledgers[0]))
    except DiscoveryHold:pass
    else:raise AssertionError('stale material authorization')
    print('live cache-hit validation/refusal, fresh result wrapper, different budget and held cold replay')


def bench():
    load('pre');p,ad=fixture(4);assert len(p.candidates)==factorial(4)**2
    expected,ac=run('pre',p,ad);new,bc=run('post',p,ad);assert expected==new and len(expected.formations)==576
    assert all(x.state=='COMPATIBLE_BOUNDED_FORMATIONS' for x in expected.formations)
    assert ac['material_validation']==bc['material_validation']==1152 and ac['gate_validation']==bc['gate_validation']==1152
    assert ac['material_search']==ac['gate_search']==1152 and bc['material_search']==bc['gate_search']==2
    times=[[],[]]
    for trial in range(4):
        for i in ((0,1) if trial%2==0 else (1,0)):
            load(('pre','post')[i]);gc.collect();start=perf_counter();out=l.receive(p,admitted=ad);times[i].append(perf_counter()-start);assert out==expected;del out
    print('full C86 receive with actual C67/C69/C72, 576 formations; local material/gate search and validation counts',ac,bc,'balanced four trials',*[round(median(t),6) for t in times],'raw',times)

if __name__=='__main__':court();bench()
