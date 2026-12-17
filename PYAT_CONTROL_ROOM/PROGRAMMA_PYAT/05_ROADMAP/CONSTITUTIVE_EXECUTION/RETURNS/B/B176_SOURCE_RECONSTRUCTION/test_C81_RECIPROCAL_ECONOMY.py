"""Exact C80 preimage differential, D34–37 integrated in current C owners.
Set C81_BASELINE_DIR to the four exact immutable preimages, not a second
installed production owner. Their functions bind the current owner classes.
"""
from dataclasses import replace
from hashlib import sha1
from pathlib import Path
from types import FunctionType,ModuleType
from itertools import product
import os,random
import pytest
import C67_MATERIAL_DISCOVERY as m
import C69_CONTROL_CONSTITUTION as g
import C72_HISTORICAL_FORMATION as h
import C74_INTERPENETRATION as j
from test_C72_HISTORICAL_FORMATION import fixture
from test_C78_CONSTITUTIVE_HORIZON import joint
from test_C77_STABLE_FILINGS import stable


PINS={'C67_MATERIAL_DISCOVERY':'2a2749db8ceccc2c6f1f6d1db2c94169958d0a41',
      'C72_HISTORICAL_FORMATION':'fd93aad850ce85d6aacacc57e26f20c97b043883',
      'C74_INTERPENETRATION':'37a87da42389f682493a866c62605d8edccbc227',
      'C69_CONTROL_CONSTITUTION':'5e95e592912826d272d58762dc25f2eafbab30e1'}


def preimage(owner,name,extra=None):
    import sys
    base=Path(os.environ.get('C81_BASELINE_DIR',Path(__file__).with_name('_baseline_c81')))
    path=base/(owner.__name__+'.py')
    if not path.exists():pytest.skip('exact C80 preimage not materialized')
    raw=path.read_bytes();assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==PINS[owner.__name__]
    mod=ModuleType('_c81_preimage_'+owner.__name__);sys.modules[mod.__name__]=mod
    try:exec(compile(raw,str(path),'exec'),mod.__dict__)
    finally:sys.modules.pop(mod.__name__,None)
    f=getattr(mod,name);q=FunctionType(f.__code__,{**owner.__dict__,**(extra or {})},name,f.__defaults__,f.__closure__)
    q.__kwdefaults__=f.__kwdefaults__;return q


def ledger(seed):
    rng=random.Random(seed)
    rs=tuple(m.Resource('r'+str(k),'hour','account'+str(k)) for k in range(1+seed%3))
    ds=tuple(m.RecipeDomain(k,r.key,(0,1+seed%2),(0,1),'explicit finite domain') for r in rs for k in ('a','b'))
    p=m.Premise('site','regime',8,rs,ds,'independent scope');rows=[]
    for i in range(seed%9):
        phases=[rng.choice((None,0,1,2,3,5)) for _ in range(3)]
        if all(v is None for v in phases):phases[0]=0
        rows.append(m.Ledger(str(i),p.regime,i,rs[i%len(rs)].key,tuple((k,rng.randrange(3)) for k in ('a','b')),
                       *phases,(0,1),(0,2),'independent phase ledger','complete census'))
    return p,tuple(rows),(*rs,*ds,p,*rows)


def test_sparse_ledger_exact_receipt_and_cutoffs():
    old=preimage(m,'discover')
    for seed in range(80):
        p,rows,ad=ledger(seed)
        for budget,alternatives in ((1,1),(9,2),(53,7),(1000,100)):
            kw=dict(admitted=ad,budget=budget,alternative_budget=alternatives)
            assert old(p,rows,**kw)==m.discover(p,rows,**kw)


def test_indexed_history_exact_receipt_and_charged_budget():
    old=preimage(h,'discover_history');p,ad=fixture()
    for changes,limit in product(range(4),(1,35,36,37,72,73,2000)):
        q=replace(p,max_changes=changes);kw=dict(admitted=(*ad,q),edge_budget=limit)
        assert old(q,**kw)==h.discover_history(q,**kw)


def joined_signature(x):
    return x.state,tuple((c.identity,c.origins,c.field.scope,dict(c.field.initial),dict(c.field.rules),c.field.obligations) for c in x.cases)


def test_lazy_join_normalization_preserves_new_conjunction_and_stable_channels(monkeypatch):
    from C73_RELATIONAL_POSITIONS import fields
    p,ad=joint();rows=tuple(tuple(c.field.scope for c,_ in fields(t.terminal,admitted=ad)) for t in p.components)
    p=replace(p,compatibility=tuple(product(*rows)));ad=(*ad,p)
    counts=[0,0];fn=j._normalized
    def counted(i):
        def call(*args):counts[i]+=1;return fn(*args)
        return call
    old=preimage(j,'compose',{'_normalized':counted(0)})
    monkeypatch.setattr(j,'_normalized',counted(1))
    x=old(p,admitted=ad);y=j.compose(p,admitted=ad)
    assert joined_signature(x)==joined_signature(y)
    assert len(y.cases)==16 and counts==[32,8]
    assert len({id(c.field.solver) for c in y.cases})==16
    for a,b in zip(x.cases,y.cases):
        assert a.field.options(('home-A:care',)).state==b.field.options(('home-A:care',)).state
    assert j.compose(p,admitted=ad,budget=15).state=='UNSEARCHED' and counts==[32,8]


def control_signature(x):
    return x.state,tuple((c.recipes,c.rules,c.field.scope,dict(c.field.initial),dict(c.field.rules)) for c in x.cases)


def test_provenance_cache_preserves_exact_stable_filing_scope(monkeypatch):
    p,ad=stable(True);counts=[0,0];original=m.digest
    def count(i):
        def d(v):counts[i]+=1;return original(v)
        return d
    oldmat=preimage(m,'field_family',{'digest':count(0)})
    old=preimage(g,'compose',{'digest':count(0),'field_family':oldmat})
    monkeypatch.setattr(m,'digest',count(1));monkeypatch.setattr(g,'digest',count(1))
    x=old(p,admitted=ad);y=g.compose(p,admitted=ad)
    assert control_signature(x)==control_signature(y) and counts[1]<counts[0]
    assert len({id(c.field.solver) for c in y.cases})==4
    for a,b in zip(x.cases,y.cases):
        assert a.field.options(('care-7',),withdrawn=('firm',)).state==b.field.options(('care-7',),withdrawn=('firm',)).state
    with pytest.raises(m.DiscoveryHold):g.compose(p,admitted=tuple(x for x in ad if x!=p.filings[0].filings[0]))
