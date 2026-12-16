"""Actual incumbent C74 cross-field normalization work, parity and refusal."""
from dataclasses import replace,asdict
from itertools import product
from time import perf_counter
from statistics import median
import json
import pytest
import C74_INTERPENETRATION as c
import D36_BASELINE_C74 as b
from C67_MATERIAL_DISCOVERY import Opportunity,Schedule,DiscoveryHold
from C69_CONTROL_CONSTITUTION import GateBinding,Constitution
from C72_HISTORICAL_FORMATION import discover_history
from C73_RELATIONAL_POSITIONS import TerminalIntent,fields
from test_C72_HISTORICAL_FORMATION import fixture

def setup(shared=False,plural=True):
    h,ad=fixture();h=replace(h,epochs=(h.epochs[int(plural)],),max_changes=0);ad=(*ad,h)
    f=discover_history(h,admitted=ad);m,gs=f.discoveries[-1];p=m.premise
    comps=[];ad=(*ad,f,m,*gs)
    for name,child in (('home-A','child'),('home-B','elder')):
        work=Opportunity('work-6','work',6,('worker','firm'),(),'production')
        care=Opportunity('care-7','care',7,('worker',child),(),'reproduction')
        optional=Opportunity('care-9','care',9,('worker',child),(),'later care')
        s=Schedule(p,name,(('care-hours',0),),(work,care,optional),'initial stock')
        g=GateBinding(gs[0],optional.key,8,'office','separate authorization')
        co=Constitution(m,s,(g,),'conditional constitution');t=TerminalIntent(f,co,'terminal law')
        im=c.IdentityMap(name,(('care-hours','common-hours' if shared else name+':hours'),),
             ((work.key,'common-work' if shared else name+':work'),(care.key,name+':care'),(optional.key,name+':later')),
             tuple((v,v) for v in ('worker','firm',child,'union','office')),(),'explicit modeled identity')
        comp=c.Component(t,im);comps.append(comp);ad=(*ad,work,care,optional,s,g,co,t,im,comp)
    j=c.JoinIntent('joint','shared',4,tuple(comps),None,'bounded product')
    return j,(*ad,j)

def translated(j,ad):
    cs=[];aa=list(ad)
    for co in j.components:
        im=b.IdentityMap(**asdict(co.identities));bc=b.Component(co.terminal,im);cs.append(bc);aa.extend((im,bc))
    q=b.JoinIntent(j.site,j.edition,j.as_of,tuple(cs),j.compatibility,j.warrant);return q,(*aa,q)

def signature(result):
    return (result.state,tuple((x.identity,x.origins,x.field.scope,dict(x.field.initial),dict(x.field.rules),x.field.obligations) for x in result.cases))

def subset(j,ad,n=6):
    scopes=[tuple(x.field.scope for x,_ in fields(co.terminal,admitted=ad)) for co in j.components]
    j=replace(j,compatibility=tuple(product(*(row[:n] for row in scopes))));return j,(*ad,j)

def compare(j,ad,**kw):
    q,aa=translated(j,ad);old=b.compose(q,admitted=aa,**kw);new=c.compose(j,admitted=ad,**kw)
    assert signature(old)==signature(new);return new

def test_actual_plural_compatibility_and_reuse(monkeypatch):
    j,ad=setup();j,ad=subset(j,ad,5);counts=[0,0]
    for i,mod in enumerate((b,c)):
        fn=mod._normalized
        def call(*args,_fn=fn,_i=i):counts[_i]+=1;return _fn(*args)
        monkeypatch.setattr(mod,'_normalized',call)
    result=compare(j,ad);assert len(result.cases)==25 and counts==[50,10]
    # Construct independent solvers for every pair (no alias or mutated state).
    assert len({id(x.field.solver) for x in result.cases})==25
    claims={'child':(('home-A:care',),),'elder':(('home-B:care',),)}
    q,aa=translated(j,ad);old=b.compose(q,admitted=aa)
    for i in (0,7,24):
        assert old.cases[i].field.capacity(claims)==result.cases[i].field.capacity(claims)
    assert counts==[100,10]
    compare(j,ad,budget=24);assert counts==[100,10]

def test_shared_stock_and_work_conflict():
    j,ad=setup(shared=True,plural=False);out=compare(j,ad);assert len(out.cases)==1
    f=out.cases[0].field;assert f.rules['common-work'].yields['common-hours']==2 and f.capacity({'child':(('home-A:care',),),'elder':(('home-B:care',),)})==(1,1)
    j,ad=setup(shared=True);j,ad=subset(j,ad,7)
    for mod,q,a in ((b,*translated(j,ad)),(c,j,ad)):
        with pytest.raises(DiscoveryHold,match='conflicting shared activity'):mod.compose(q,admitted=a)

def test_sparse_compatibility_unused_mapping_and_withdrawal():
    j,ad=setup();j,ad=subset(j,ad,3);compare(j,ad,budget=9)
    # Empty explicit relation never visits or normalizes any component choice.
    co=j.components[1];im=replace(co.identities,resources=());co=replace(co,identities=im)
    q=replace(j,components=(j.components[0],co),compatibility=());aa=(*ad,im,co,q)
    assert compare(q,aa).state=='NO_COMPATIBLE_JOINT_CONSTITUTION'
    q=replace(q,compatibility=j.compatibility)
    with pytest.raises(DiscoveryHold):c.compose(q,admitted=(*aa,q))
    ledger=j.components[0].terminal.formation.intent.epochs[0].ledgers[0]
    with pytest.raises(DiscoveryHold):c.compose(j,admitted=tuple(x for x in ad if x!=ledger))

def measure():
    j,ad=setup();j,ad=subset(j,ad,8);q,aa=translated(j,ad)
    modes=[('old',b,q,aa),('new',c,j,ad)];results={k:dict(version=k,seconds=[],normalized=[],cases=0) for k,*_ in modes}
    expected=signature(b.compose(q,admitted=aa));assert signature(c.compose(j,admitted=ad))==expected
    for trial in range(4):
        for name,mod,x,a in (modes if trial%2==0 else modes[::-1]):
            orig=mod._normalized;count=[0]
            def call(*args):count[0]+=1;return orig(*args)
            mod._normalized=call
            try:
                t=perf_counter();out=mod.compose(x,admitted=a);elapsed=perf_counter()-t
            finally:mod._normalized=orig
            assert signature(out)==expected
            row=results[name];row['seconds'].append(elapsed);row['normalized'].append(count[0]);row['cases']=len(out.cases)
    for row in results.values():row['median']=median(row['seconds'])
    print(json.dumps(list(results.values()),indent=2))
if __name__=='__main__':measure()
