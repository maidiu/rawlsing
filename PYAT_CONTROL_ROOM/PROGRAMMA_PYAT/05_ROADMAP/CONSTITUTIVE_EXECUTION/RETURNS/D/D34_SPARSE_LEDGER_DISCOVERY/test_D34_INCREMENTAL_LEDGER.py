"""Differential against exact C67 predecessor; no new source or solver authority."""
from dataclasses import replace,asdict
from itertools import product
import random
from statistics import median
from time import perf_counter
import json
import pytest
import C67_MATERIAL_DISCOVERY as c
import D34_BASELINE_C67 as b


def translate(value, mod):
    if type(value) is c.Resource:return mod.Resource(**asdict(value))
    if type(value) is c.RecipeDomain:return mod.RecipeDomain(**asdict(value))
    if type(value) is c.Ledger:return mod.Ledger(**asdict(value))
    if type(value) is c.Premise:return mod.Premise(value.site,value.regime,value.as_of,tuple(translate(v,mod) for v in value.resources),tuple(translate(v,mod) for v in value.domains),value.warrant)
    raise AssertionError(type(value))


def make(seed, n_resources, n_practices, n_rows, *, stress=False):
    rng=random.Random(seed)
    rs=tuple(c.Resource(f'r{i}','hour',f'acct{i}') for i in range(n_resources))
    ds=tuple(c.RecipeDomain(f'p{j}',r.key,(0,1 if not stress else 2),(0,1 if not stress else 2),'qualified modeled range') for r in rs for j in range(n_practices))
    p=c.Premise('site','regime',n_rows,rs,ds,'generated finite model')
    rows=[]
    for i in range(n_rows):
        r=rs[i%len(rs)]; occ=tuple((f'p{j}',rng.randrange(3)) for j in rng.sample(range(n_practices),min(n_practices,rng.randrange(1,4))))
        # Wide unknown phase bounds preserve search for the stress case. Random
        # contradictory or partially observed rows exercise early pruning.
        phases=(10,None,None) if stress else tuple(rng.choice([None,0,1,2,3,6]) for _ in range(3))
        if all(v is None for v in phases):phases=(0,None,None)
        rows.append(c.Ledger(f'row{i}',p.regime,i,r.key,occ,*phases,(0,1),(0,1),'generated observation','complete occurrence census'))
    return p,tuple(rows),(*rs,*ds,p,*rows)


def compare(p,rows,ad,**limits):
    p0=translate(p,b);r0=tuple(translate(r,b) for r in rows)
    base=b.discover(p0,r0,admitted=(*p0.resources,*p0.domains,p0,*r0),**limits)
    got=c.discover(p,rows,admitted=ad,**limits)
    assert asdict(base)==asdict(got)
    return got


@pytest.mark.parametrize('seed',range(60))
def test_exact_differential(seed):
    p,rows,ad=make(seed,1+seed%2,1+seed%3,seed%7)
    for budget,alts in [(1,1),(5,2),(17,3),(3000,1000)]:
        compare(p,rows,ad,budget=budget,alternative_budget=alts)


def test_exact_visited_and_cutoff_with_sparse_large_ledger():
    p,rows,ad=make(32,12,2,240,stress=True)
    a=compare(p,rows,ad,budget=250,alternative_budget=100)
    assert a.state=='UNSEARCHED' and a.alternatives and a.visited<=250


def test_sparse_work_reduction(monkeypatch):
    p,rows,ad=make(17,16,2,320,stress=True)
    counts={}
    for mod in (b,c):
        old=mod._possible;cnt=[0]
        def counted(*a):cnt[0]+=1;return old(*a)
        monkeypatch.setattr(mod,'_possible',counted)
        pp=translate(p,mod);rr=tuple(translate(r,mod) for r in rows)
        out=mod.discover(pp,rr,admitted=(*pp.resources,*pp.domains,pp,*rr),budget=450,alternative_budget=200)
        counts[mod.__name__]=cnt[0]
        monkeypatch.setattr(mod,'_possible',old)
    assert counts[c.__name__]*4<counts[b.__name__],counts


def test_missing_authority_and_invalid_scope_still_refuse():
    p,rows,ad=make(1,2,2,4)
    with pytest.raises(c.DiscoveryHold):c.discover(p,rows,admitted=ad[:-1])
    bad=replace(rows[0],occurrences=(('p0',-1),))
    with pytest.raises(c.DiscoveryHold):c.discover(p,(bad,),admitted=(*ad,bad))


def measure():
    records=[]
    for nr,np,nrow,budget in [(4,2,80,800),(16,2,320,800),(40,2,800,800)]:
        p,rows,ad=make(42,nr,np,nrow,stress=True)
        results=[]
        for mod in (b,c):
            pp=translate(p,mod);rr=tuple(translate(r,mod) for r in rows); aa=(*pp.resources,*pp.domains,pp,*rr)
            times=[];counts=[];old=mod._possible
            for _ in range(3):
                count=[0]
                def counted(*args):count[0]+=1;return old(*args)
                mod._possible=counted
                try:
                    t=perf_counter();out=mod.discover(pp,rr,admitted=aa,budget=budget,alternative_budget=500);times.append(perf_counter()-t)
                finally:mod._possible=old
                counts.append(count[0])
            results.append(dict(implementation=mod.__name__,seconds=times,median=median(times),ledger_checks=counts,visited=out.visited,alternatives=len(out.alternatives),state=out.state))
            if mod is b:expected=asdict(out)
            else:assert asdict(out)==expected
        records.append(dict(resources=nr,practices=np,ledgers=nrow,budget=budget,results=results))
    print(json.dumps(records,indent=2))
if __name__=='__main__':measure()
