"""Actual U01/B169/B182/B183/shared receiving court; NOT_RUN locally."""
from dataclasses import asdict,replace
import json
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from B179_COMMON_STRUCTURAL_BRIDGE import Binding,Scope
from B180_COMMON_STRUCTURAL_INTERVENTIONS import Action
from B182_COMMON_TRAJECTORY_BRIDGE import Persistence,TrajectoryScope,assess as abduct
from B183_COMMON_TRAJECTORY_INTERVENTIONS import Intervention,Design,assess,verify
from B178_TEMPORAL_EXPERIMENT_RECEIVING import receive
from test_B169_TEMPORAL_MECHANISMS import fixture
from test_B178_TEMPORAL_EXPERIMENT_RECEIVING import frame


def test_actual_paired_dated_receiving():
    q,f,ad,_,rows=fixture();f=f.revoke(rows[1].id)
    names=('persistent','varying')
    packet=dict(reason='Persistence versus variation',rivals=[
        dict(name=n,account='Generated conjecture',variables=[dict(name='stock',meaning='hypothetical stock',domain=[1,2,3])],equations=[]) for n in names])
    pin=digest(asdict(q));bs=tuple(Binding(n,'p'+str(i),'stock',(canonical(i+1),),'qualified dated proposition') for n in names for i in range(3))
    ss=Scope(digest(packet),pin,bs,'independent correspondence');ps=(Persistence(names[0],('stock',),'qualified persistence'),Persistence(names[1],(),'qualified varying background'))
    s=TrajectoryScope(pin,ss,ps,'independent temporal interpretation');ad=(*ad,*bs,ss,*ps,s)
    a=abduct(q,f,packet,s,admitted=ad)
    actions=tuple(Action(n,'stock',canonical(2),'qualified local override') for n in names)
    i=Intervention('force middle',q.cuts[1].key,actions,'qualified intended intervention')
    d=Design(a.identity,(i,),'same natural path');ad=(*ad,*actions,i,d)
    plan=assess(a,f,d,admitted=ad);assert verify(plan,f,admitted=ad)==plan
    assert [json.loads(x)['baseline_compatible'] for x in plan.candidates]==[1,9]
    g,ga,rc=frame(plan,True,True,'received')
    result=receive(plan,f,rc,g,baseline_admitted=ad,admitted=ga)
    assert result.surviving==('varying',)
    assert result.grade.startswith('QUALIFIED_CONDITIONAL_COMMON_TRAJECTORY')
