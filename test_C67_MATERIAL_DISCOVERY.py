from dataclasses import replace
from itertools import product
import random
import pytest
from C67_MATERIAL_DISCOVERY import (
    Resource, RecipeDomain, Ledger, Premise, Opportunity, Schedule, DiscoveryHold,
    discover, revise, field_family, _possible)


def setup():
    r = Resource('care-hours', 'hour', 'household')
    domains = (RecipeDomain('care', r.key, (0, 2), (0, 2), 'bounded local time-use'),
               RecipeDomain('work', r.key, (0, 2), (0, 2), 'bounded local time-use'))
    p = Premise('district', 'edition-1', 4, (r,), domains, 'hypothetical invariant recipe interval')
    row = Ledger('joint', p.regime, 1, r.key, (('care',1),('work',1)), 4, 2, 4,
                 (0,0),(0,0),'independent phase ledger','complete local occurrence census')
    return p, row, (r,*domains,p,row)


def test_derive_gross_relations_not_net_change():
    p, row, ad = setup()
    q = discover(p, (row,), admitted=ad)
    assert q.state == 'PLURAL_WITHIN_BOUNDS' and len(q.alternatives) == 9
    solo = replace(row,key='solo',tick=2,occurrences=(('care',1),),after_debit=2,closing=2)
    _, narrowed = revise(q,(solo,),admitted=(*ad,q,solo))
    assert narrowed.state == 'IDENTIFIED_WITHIN_BOUNDS'
    assert [(r.practice,r.uses,r.yields) for r in narrowed.alternatives[0]] == [('care',2,0),('work',0,2)]
    counter = replace(solo,key='counter',tick=3,after_debit=4,closing=6)
    _, rejected = revise(narrowed,(counter,),admitted=(*ad,q,solo,narrowed,counter))
    assert rejected.state == 'INCONSISTENT_WITHIN_BOUNDS' and not rejected.alternatives
    assert q.evidence == (row,)


def test_net_only_does_not_identify_gross_or_external_credit():
    p,row,ad = setup()
    net = replace(row, after_debit=None, external_credit=(0,1))
    q = discover(p,(net,),admitted=(*ad,net))
    assert len(q.alternatives)>9
    assert any(all(r.uses == r.yields == 0 for r in a) for a in q.alternatives)
    assert any(all(r.uses == r.yields == 2 for r in a) for a in q.alternatives)


def test_unknown_and_out_of_scope_fail_closed():
    p,row,ad = setup()
    q = discover(p,(row,),admitted=ad,alternative_budget=1)
    assert q.state == 'UNSEARCHED' and len(q.alternatives)==1
    assert discover(p,(row,),admitted=ad,budget=1).state=='UNSEARCHED'
    for bad in [replace(row,regime='another'),replace(row,tick=5),replace(row,coverage=''),
                replace(row,occurrences=(('care',1),('care',1)))]:
        with pytest.raises(DiscoveryHold): discover(p,(bad,),admitted=(*ad,bad))
    with pytest.raises(DiscoveryHold): discover(p,(row,),admitted=ad[:-1])
    with pytest.raises(DiscoveryHold): discover(p,(row,row),admitted=ad)
    with pytest.raises(DiscoveryHold): revise(q,(),admitted=(*ad,q))


def test_exact_ledger_interval_against_bruteforce():
    rng=random.Random(419)
    p,row,ad=setup()
    for _ in range(800):
        start,mid,end=[rng.choice([None,0,1,2,3,4]) for i in range(3)]
        ed,ec=[tuple(sorted(rng.sample(range(4),2))) for i in range(2)]
        row=replace(row,opening=start,after_debit=mid,closing=end,external_debit=ed,external_credit=ec)
        u,y=rng.randrange(5),rng.randrange(5)
        possible=False
        for a,b,c in product(range(14),range(ed[0],ed[1]+1),range(ec[0],ec[1]+1)):
            m=a-u-b; f=m+y+c
            if m>=0 and (start is None or a==start) and (mid is None or m==mid) and (end is None or f==end):
                possible=True
        assert _possible(row,u,u,y,y)==possible


def test_pruned_joint_search_equals_exhaustive():
    p,row,ad=setup(); rng=random.Random(425)
    for i in range(30):
        rows=tuple(replace(row,key=str(j),occurrences=(('care',rng.randrange(3)),('work',rng.randrange(3))),
                           opening=6,after_debit=rng.choice([None,1,3,5]),closing=rng.randrange(9),
                           external_debit=(0,1),external_credit=(0,1)) for j in range(2))
        expected=set()
        for u,v,y,z in product(range(3),repeat=4):
            if all(_possible(r,dict(r.occurrences)['care']*u+dict(r.occurrences)['work']*v,
                               dict(r.occurrences)['care']*u+dict(r.occurrences)['work']*v,
                               dict(r.occurrences)['care']*y+dict(r.occurrences)['work']*z,
                               dict(r.occurrences)['care']*y+dict(r.occurrences)['work']*z) for r in rows):
                expected.add((u,y,v,z))
        q=discover(p,rows,admitted=(*ad,*rows))
        assert {tuple(v for r in a for v in (r.uses,r.yields)) for a in q.alternatives}==expected


def test_incumbent_field_material_counterhistory():
    pytest.importorskip('z3'); pytest.importorskip('mastra.field')
    p,row,ad=setup()
    q=discover(p,(row,),admitted=ad)
    a=Opportunity('work-5','work',5,('worker','firm'),('firm',),'admitted opportunity')
    b=Opportunity('care-6','care',6,('worker','child'),(),'admitted household opportunity')
    schedule=Schedule(p,'prospective',(('care-hours',0),),(a,b),'one shared material account')
    pairs=field_family(q,schedule,admitted=(*ad,q,a,b,schedule))
    assert len(pairs)==9
    assert {f.options(('care-6',)).state for _,f in pairs}=={'FEASIBLE','BLOCKED_IN_MODEL'}
    assert any(f.options(('care-6',)).state=='FEASIBLE' and f.options(('care-6',),withdrawn=('firm',)).state=='BLOCKED_IN_MODEL' for _,f in pairs)
