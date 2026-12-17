from dataclasses import replace
from itertools import product
import json,random
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from B179_COMMON_STRUCTURAL_BRIDGE import Limits,BridgeHold
from B180_COMMON_STRUCTURAL_INTERVENTIONS import Action
from B182_COMMON_TRAJECTORY_BRIDGE import _kernel as baseline
from B183_COMMON_TRAJECTORY_INTERVENTIONS import Intervention,Design,_kernel,_baseline_matches
from test_B182_COMMON_TRAJECTORY_BRIDGE import fixture


def design(p,ad,cut='t1',variable='x',value=0):
    actions=tuple(Action(r['name'],variable,canonical(value),'qualified dated action') for r in p['rivals'])
    i=Intervention('force',cut,actions,'qualified intended intervention');d=Design('parent',(i,),'same natural path')
    return d,(*ad,*actions,i,d)


def run(p,cuts,by,s,ad,labels,d,limits=Limits()):
    a=_kernel(p,labels,by,cuts,s,'inquiry','parent',d,ad,limits)
    assert _baseline_matches(baseline(p,labels,by,cuts,s,'inquiry',ad,limits),a)
    return tuple(map(json.loads,a))


def test_persistent_natural_background_not_overwritten_by_local_action():
    p,cuts,by,s,ad=fixture();d,ad=design(p,ad,value=1)
    a,b=run(p,cuts,by,s,ad,{'first':'SUPPORTED_ONLY','middle':'UNRESOLVED','last':'UNRESOLVED'},d)
    assert a['baseline_compatible']==1 and b['baseline_compatible']==9
    v,av,n,w=a['paired_predictions'][0]
    assert dict(v)=={'first':True,'middle':False,'last':False}
    assert dict(av)=={'first':True,'middle':True,'last':False}
    assert all(dict(x)['x']=='0' for _,x in w)


def test_endogenous_intervention_only_at_declared_cut():
    p,cuts,by,s,ad=fixture();d,ad=design(p,ad,cut='t2',variable='y',value=2)
    a,b=run(p,cuts,by,s,ad,{'first':'SUPPORTED_ONLY','middle':'UNRESOLVED','last':'UNRESOLVED'},d)
    assert all(dict(av)['last'] for _,av,_,_ in a['paired_predictions']+b['paired_predictions'])
    assert all(dict(v)['middle']==dict(av)['middle'] for v,av,_,_ in a['paired_predictions']+b['paired_predictions'])


def test_unadmitted_actions_bad_time_and_budget():
    p,cuts,by,s,ad=fixture();d,ad=design(p,ad);labels={k:'UNRESOLVED' for k in by}
    for x in (d,d.interventions[0],d.interventions[0].actions[0]):
        with pytest.raises(BridgeHold):run(p,cuts,by,s,tuple(y for y in ad if y!=x),labels,d)
    for cut,var,val in [('wrong','x',0),('t1','@probe:first',0),('t1','x',True)]:
        bad,extra=design(p,ad,cut,var,val)
        with pytest.raises(BridgeHold):run(p,cuts,by,s,extra,labels,bad)
    with pytest.raises(BridgeHold):run(p,cuts,by,s,ad,labels,d,Limits(work=1))


def test_100_random_paired_typed_trajectories():
    rng=random.Random(183);values=(0,True,None);grades=('SUPPORTED_ONLY','COUNTERSUPPORTED_ONLY','UNRESOLVED','CONFLICTED')
    for _ in range(100):
        p,cuts,by,s,ad=fixture(values)
        for r in p['rivals']:
            for row in r['equations'][0]['table']:row[1]=rng.choice(values)
        ss=replace(s.structural,packet_pin=digest(p));s=replace(s,structural=ss);ad=(*ss.bindings,ss,*s.persistence,s)
        i=rng.randrange(3);var=rng.choice(('x','y'));val=rng.choice(values);d,ad=design(p,ad,'t'+str(i),var,val)
        labels={k:rng.choice(grades) for k in by};rows=run(p,cuts,by,s,ad,labels,d)
        for r,c,persistent in zip(p['rivals'],rows,(True,False)):
            table={canonical(x[0]):canonical(y) for x,y in r['equations'][0]['table']};expected={}
            for seq in product(table,repeat=3):
                if persistent and len(set(seq))!=1:continue
                natural=[table[x] for x in seq];alternative=natural[:];alternative[i]=table[canonical(val)] if var=='x' else canonical(val)
                v=tuple(sorted((k,natural[j]==canonical(values[j])) for k,j in by.items()));av=tuple(sorted((k,alternative[j]==canonical(values[j])) for k,j in by.items()))
                if any(labels[k] in grades[:2] and b!=(labels[k]==grades[0]) for k,b in v):continue
                expected[v,av]=expected.get((v,av),0)+1
            assert c['baseline_compatible']==sum(expected.values())
            assert {(tuple(tuple(x) for x in v),tuple(tuple(x) for x in av)):n for v,av,n,w in c['paired_predictions']}==expected
