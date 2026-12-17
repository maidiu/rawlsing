"""Exact terminal law indexing, all history multiplicity and live refusal."""
from dataclasses import replace
from statistics import median
from time import perf_counter
from types import FunctionType
import json
import pytest
import C73_RELATIONAL_POSITIONS as c
import D39_BASELINE_C73 as b
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from test_D37_PROVENANCE_ECONOMY import setup

old=FunctionType(b.fields.__code__,c.__dict__,b.fields.__name__,b.fields.__defaults__,b.fields.__closure__);old.__kwdefaults__=b.fields.__kwdefaults__

def sig(rows):return tuple((x.recipes,x.rules,x.field.scope,dict(x.field.initial),dict(x.field.rules),x.field.obligations,hist) for x,hist in rows)

def test_actual_plural_history_and_exact_outputs():
    _,ad,t=setup();a=old(t,admitted=ad);z=c.fields(t,admitted=ad);assert len(a)==len(z)==36 and sig(a)==sig(z)
    for i in (0,10,35):assert a[i][0].field.options(('activity-0',)).state==z[i][0].field.options(('activity-0',)).state
    for f in (old,c.fields):
        with pytest.raises(DiscoveryHold,match='incomplete terminal constitution'):f(t,admitted=ad,constitution_limits={'family_budget':1})
        row=t.formation.intent.epochs[0].ledgers[0]
        with pytest.raises(DiscoveryHold):f(t,admitted=tuple(x for x in ad if x!=row))

def test_unprojected_gate_history_multiplicity():
    from C72_HISTORICAL_FORMATION import discover_history,GateEvidence
    from C69_CONTROL_CONSTITUTION import Constitution
    co,ad,t=setup();h=t.formation.intent;e=h.epochs[0];ge=e.gates[0]
    p=replace(ge.premise,gate='other-gate');ds=tuple(replace(d,premise=p,key='other:'+d.key) for d in ge.decisions)
    ge2=GateEvidence(p,ds);e=replace(e,gates=(*e.gates,ge2));h=replace(h,epochs=(e,));ad=(*ad,p,*ds,ge2,e,h)
    f=discover_history(h,admitted=ad);new=replace(t,formation=f);ad=(*ad,f,new)
    a=old(new,admitted=ad);z=c.fields(new,admitted=ad)
    assert sig(a)==sig(z) and len(z)==36 and {len(hs) for _,hs in z}=={4}

def measure():
    _,ad,t=setup(2,4);rows=[];expected=None
    for name,fn in [('old',old),('new',c.fields)]:
        times=[];calls=[]
        for _ in range(3):
            count=[0]
            def counted(*a,**kw):count[0]+=1;return dict(*a,**kw)
            f=FunctionType(fn.__code__,{**c.__dict__,'dict':counted},fn.__name__,fn.__defaults__,fn.__closure__);f.__kwdefaults__=fn.__kwdefaults__
            start=perf_counter();out=f(t,admitted=ad);times.append(perf_counter()-start);calls.append(count[0]);s=sig(out)
            if expected is None:expected=s
            else:assert s==expected
        rows.append(dict(version=name,seconds=times,median=median(times),dict_calls=calls,cases=len(out)))
    print(json.dumps(rows,indent=2))
if __name__=='__main__':measure()
