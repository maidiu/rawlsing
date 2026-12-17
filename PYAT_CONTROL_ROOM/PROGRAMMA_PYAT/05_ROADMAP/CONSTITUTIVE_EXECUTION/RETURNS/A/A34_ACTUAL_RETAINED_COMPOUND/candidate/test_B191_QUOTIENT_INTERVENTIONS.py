"""Full U01/A120/B179/B180/B186 action abstraction integration."""
from dataclasses import replace
import json
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import canonical
from B180_COMMON_STRUCTURAL_INTERVENTIONS import Action,Intervention,Design,assess
from B186_MECHANISM_QUOTIENT import QuotientHold
from B191_QUOTIENT_INTERVENTIONS import audit,verify
from test_B189_ACTUAL_ABSTRACTION import fixture


def execute(retire,variable='x',value=2):
    a,f,ad,d,p,t,g,ga,ts=fixture(retire)
    acts=tuple(Action(n,variable,canonical(value),'qualified fine action') for n in ('same','reverse'))
    arm=Intervention('force',acts,'qualified action');design=Design(a.identity,(arm,),'same background');ad=(*ad,*acts,arm,design)
    plan=assess(a,f,design,admitted=ad)
    r=audit(plan,p,f,t,g,ts,source_admitted=ad,admitted=ga)
    return r,plan,p,f,g,ad,ga


def test_actual_action_commutation_and_retained_support():
    r,plan,p,f,g,ad,ga=execute(False)
    assert r.projected_actions==(('same','x','2','coarse x','"H"'),('reverse','x','2','coarse x','"H"'))
    assert all(x[1:7]==(4,2,1,2,2,()) for x in r.rows)
    assert all(cell[-1]==0 for row in r.rows for cell in row[-1])
    assert r.target.snapshot==g.snapshot_digest!=plan.predecessor.snapshot
    assert verify(r,plan,p,f,g,source_admitted=ad,admitted=ga)==r


def test_retired_constraint_preserves_exact_fine_pair_and_exposes_extra_support():
    r,plan,p,f,g,ad,ga=execute(True)
    assert all(x[1:7]==(4,2,2,4,1,(('probe x','SUPPORTED_ONLY'),)) for x in r.rows)
    assert all(sum(cell[-1] for cell in row[-1])==3 for row in r.rows)
    for row in r.rows:
        assert sum(cell[4] for cell in row[-1])==1
        assert all(dict(cell[1])['probe y']==(row[0]=='same') for cell in row[-1])
    assert verify(r,plan,p,f,g,source_admitted=ad,admitted=ga)==r


def test_endogenous_override_and_explicit_refusal():
    r,plan,p,f,g,ad,ga=execute(False,'y',3)
    assert all(dict(cell[1])['probe y'] for row in r.rows for cell in row[-1])
    assert all(dict(cell[0])['probe x']==dict(cell[1])['probe x'] for row in r.rows for cell in row[-1])
    with pytest.raises(QuotientHold,match='budget'):audit(plan,p,f,r.target.inquiry,g,r.target.scope,source_admitted=ad,admitted=ga,work_cap=1)
    with pytest.raises(ValueError):verify(r,plan,p,f,g,source_admitted=ad[:-1],admitted=ga)
    with pytest.raises(QuotientHold):verify(replace(r,rows=()),plan,p,f,g,source_admitted=ad,admitted=ga)
