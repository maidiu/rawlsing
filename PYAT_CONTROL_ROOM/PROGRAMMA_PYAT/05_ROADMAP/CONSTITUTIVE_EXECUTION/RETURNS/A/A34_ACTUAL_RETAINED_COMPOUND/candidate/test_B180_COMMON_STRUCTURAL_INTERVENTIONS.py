from dataclasses import replace
import json,random
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from B179_COMMON_STRUCTURAL_BRIDGE import BridgeHold,Limits,_kernel as baseline_kernel
from B180_COMMON_STRUCTURAL_INTERVENTIONS import Action,Intervention,Design,_kernel,_baseline_matches
from test_B179_COMMON_STRUCTURAL_BRIDGE import fixture


def setup(p,s,ad,variable='x',value=0):
    actions=tuple(Action(r['name'],variable,canonical(value),'qualified intervention mapping') for r in p['rivals'])
    arm=Intervention('force',actions,'qualified alternative action');d=Design('predecessor',(arm,),'shared hypothetical exogenous world')
    return d,(*ad,*actions,arm,d)


def run(p,s,ad,d,labels):
    rows=_kernel(p,labels,s,'inquiry','predecessor',d,ad,Limits())
    assert _baseline_matches(baseline_kernel(p,labels,s,'inquiry',ad,Limits()),rows)
    return tuple(map(json.loads,rows))


def test_force_exogenous_variable_retains_natural_world_and_joint_effects():
    p,s,ad=fixture((0,1,2));d,ad=setup(p,s,ad,value=0)
    a,b=run(p,s,ad,d,{'origin':'UNRESOLVED','outcome':'SUPPORTED_ONLY'})
    assert a['baseline_compatible']==b['baseline_compatible']==1
    assert dict(a['paired_predictions'][0][1])=={'origin':True,'outcome':True}
    assert dict(b['paired_predictions'][0][1])=={'origin':True,'outcome':False}
    assert dict(b['paired_predictions'][0][3])=={'x':'2'}
    assert b['effects']==[['origin',[[False,True,1]]],['outcome',[[True,False,1]]]]


def test_endogenous_override_does_not_change_upstream_world():
    p,s,ad=fixture((0,1,2));d,ad=setup(p,s,ad,variable='y',value=1)
    a,b=run(p,s,ad,d,{'origin':'UNRESOLVED','outcome':'SUPPORTED_ONLY'})
    assert dict(a['paired_predictions'][0][1])=={'origin':True,'outcome':False}
    assert dict(b['paired_predictions'][0][1])=={'origin':False,'outcome':False}


def test_exact_admission_target_and_budget():
    p,s,ad=fixture((0,1,2));d,ad=setup(p,s,ad)
    labels={'origin':'CONFLICTED','outcome':'UNRESOLVED'}
    for x in (d,d.interventions[0],d.interventions[0].actions[0]):
        with pytest.raises(BridgeHold):run(p,s,tuple(y for y in ad if y!=x),d,labels)
    bad,extra=setup(p,s,ad,variable='@probe:origin',value='yes')
    with pytest.raises(BridgeHold):run(p,s,extra,bad,labels)
    bad,extra=setup(p,s,ad,value=True)
    with pytest.raises(BridgeHold,match='outside'):run(p,s,extra,bad,labels)
    with pytest.raises(BridgeHold,match='budget'):_kernel(p,labels,s,'inquiry','predecessor',d,ad,Limits(work=1))


def test_100_random_paired_multivalued_accounts():
    rng=random.Random(180);values=(0,1,True,None,'1');grades=('SUPPORTED_ONLY','COUNTERSUPPORTED_ONLY','CONFLICTED','UNRESOLVED')
    for _ in range(100):
        p,s,ad=fixture(values)
        for r in p['rivals']:
            for row in r['equations'][0]['table']:row[1]=rng.choice(values)
        s=replace(s,packet_pin=digest(p));ad=(*s.bindings,s)
        variable=rng.choice(('x','y'));value=rng.choice(values);d,ad=setup(p,s,ad,variable,value)
        labels={k:rng.choice(grades) for k in ('origin','outcome')};actual=run(p,s,ad,d,labels)
        for r,c in zip(p['rivals'],actual):
            table={canonical(x[0]):canonical(y) for x,y in r['equations'][0]['table']};expected={}
            for x,y in table.items():
                v=(('origin',x=='0'),('outcome',y=='0'))
                if any(labels[k] in grades[:2] and b!=(labels[k]==grades[0]) for k,b in v):continue
                ax=canonical(value) if variable=='x' else x;ay=table[ax] if variable=='x' else canonical(value)
                av=(('origin',ax=='0'),('outcome',ay=='0'));expected[v,av]=expected.get((v,av),0)+1
            assert c['baseline_compatible']==sum(expected.values())
            assert {(tuple(tuple(x) for x in v),tuple(tuple(x) for x in av)):n for v,av,n,w in c['paired_predictions']}==expected
