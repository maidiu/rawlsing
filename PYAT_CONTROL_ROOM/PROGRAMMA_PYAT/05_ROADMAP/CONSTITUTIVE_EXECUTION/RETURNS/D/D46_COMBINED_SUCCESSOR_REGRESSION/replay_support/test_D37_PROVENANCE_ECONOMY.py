"""Actual material/control Field construction with exact provenance reuse."""
from dataclasses import replace
from statistics import median
from time import perf_counter
import json
import pytest
import C67_MATERIAL_DISCOVERY as m
import C69_CONTROL_CONSTITUTION as g
from test_C72_HISTORICAL_FORMATION import fixture
from C72_HISTORICAL_FORMATION import discover_history
from C73_RELATIONAL_POSITIONS import TerminalIntent,fields
from pathlib import Path
from types import FunctionType

# Exact old function code; globals bind incumbent owner classes. No second
# installed owner, and no cross-call reuse of authorization.
import D37_BASELINE_C67 as bm
import D37_BASELINE_C69 as bg

def baseline(fn,owner,extra=None):
    return FunctionType(fn.__code__,{**owner.__dict__,**(extra or {})},fn.__name__,fn.__defaults__,fn.__closure__)

def setup(resources=1,nops=6):
    h,ad=fixture();h=replace(h,epochs=(h.epochs[1],),max_changes=0);ad=(*ad,h)
    if resources>1:
        e=h.epochs[0];p=e.material
        # Independent additional account, same independently supplied domains.
        resource=replace(p.resources[0],key='other-hours',account='other account')
        domains=tuple(replace(d,resource=resource.key) for d in p.domains)
        p=replace(p,resources=(*p.resources,resource),domains=(*p.domains,*domains))
        row=replace(e.ledgers[0],key='other-ledger',resource=resource.key)
        e=replace(e,material=p,ledgers=(*e.ledgers,row));h=replace(h,epochs=(e,));ad=(*ad,resource,*domains,p,row,e,h)
    f=discover_history(h,admitted=ad);material,gs=f.discoveries[-1];p=material.premise
    ops=tuple(m.Opportunity(f'activity-{i}',('work','care')[i%2],6+i*2,('worker','firm'),(),'modeled occurrence') for i in range(nops))
    schedule=m.Schedule(p,'plural',tuple((r.key,0) for r in p.resources),ops,'independent stock and schedules')
    gates=tuple(g.GateBinding(gs[0],o.key,o.tick-1,'office','prospective gate') for o in ops[::2])
    co=g.Constitution(material,schedule,gates,'bounded product')
    t=TerminalIntent(f,co,'terminal carry');return co,(*ad,f,material,*gs,*ops,schedule,*gates,co,t),t

def signature(family):
    return (family.state,tuple((x.recipes,x.rules,x.field.scope,dict(x.field.initial),dict(x.field.rules),x.field.obligations) for x in family.cases))

def paired(co,ad,**limits):
    counts=[0,0];old_digest=m.digest
    def count(i):
        def d(x):counts[i]+=1;return old_digest(x)
        return d
    # Baseline function source is pinned, with owner globals (including live
    # validators); keyword defaults are restored explicitly.
    oldmat=baseline(bm.field_family,m,{'digest':count(0)});oldmat.__kwdefaults__=bm.field_family.__kwdefaults__
    oldcon=baseline(bg.compose,g,{'digest':count(0),'field_family':oldmat});oldcon.__kwdefaults__=bg.compose.__kwdefaults__
    t=perf_counter();old=oldcon(co,admitted=ad,**limits);a=perf_counter()-t
    md,gd=m.digest,g.digest;m.digest=g.digest=count(1)
    try:
        t=perf_counter();new=g.compose(co,admitted=ad,**limits);b=perf_counter()-t
    finally:m.digest,g.digest=md,gd
    assert signature(old)==signature(new)
    return old,new,counts,(a,b)

def test_all_exact_fields_and_origin_identities():
    co,ad,t=setup();old,new,counts,_=paired(co,ad)
    assert len(new.cases)==36 and counts[1]<counts[0]/5
    assert len({id(x.field.solver) for x in new.cases})==36
    for i in (0,10,35):assert old.cases[i].field.options(('activity-0',)).state==new.cases[i].field.options(('activity-0',)).state
    assert len(fields(t,admitted=ad))==36
    assert paired(co,ad,family_budget=1)[1].state=='UNSEARCHED'

def test_withdrawal_and_invalid_schedule():
    co,ad,_=setup();row=co.material.evidence[0]
    with pytest.raises(m.DiscoveryHold):g.compose(co,admitted=tuple(x for x in ad if x!=row))
    gate=co.gates[0].discovery.decisions[0]
    with pytest.raises(m.DiscoveryHold):g.compose(co,admitted=tuple(x for x in ad if x!=gate))
    invalid=replace(co.schedule,stocks=());q=replace(co,schedule=invalid)
    with pytest.raises(m.DiscoveryHold):g.compose(q,admitted=(*ad,invalid,q))

def measure():
    rows=[]
    for r,n in ((1,6),(2,8)):
        co,ad,_=setup(r,n);times=[[],[]];counts=[];cases=0
        for _ in range(3):
            old,new,c,tt=paired(co,ad);counts.append(c);cases=len(new.cases)
            for a,b in zip(times,tt):a.append(b)
        rows.append(dict(resources=r,opportunities=n,cases=cases,digest_counts=counts,seconds=times,medians=list(map(median,times))))
    print(json.dumps(rows,indent=2))
if __name__=='__main__':measure()
