from dataclasses import replace,dataclass
from itertools import product
import json,random
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from B179_COMMON_STRUCTURAL_BRIDGE import Binding,Scope,Limits,BridgeHold
from B182_COMMON_TRAJECTORY_BRIDGE import Persistence,TrajectoryScope,_kernel


@dataclass(frozen=True)
class Cut:
    key:str


def fixture(values=(0,1,2)):
    names=('persistent','varying');cuts=tuple(Cut('t'+str(i)) for i in range(3));by={'first':0,'middle':1,'last':2}
    packet=dict(reason='Repeated structural accounts',rivals=[dict(name=n,account='Hypothetical repeated mechanism',variables=[dict(name='x',meaning='background',domain=list(values)),dict(name='y',meaning='manifestation',domain=list(values))],equations=[dict(target='y',parents=['x'],table=[[[x],x] for x in values])]) for n in names])
    bs=tuple(Binding(n,k,'y',(canonical(v),),'qualified dated correspondence') for n in names for k,v in zip(by,(values[0],values[1],values[2])))
    s=Scope(digest(packet),'inquiry',bs,'qualified account scope')
    ps=(Persistence(names[0],('x',),'qualified persistence'),Persistence(names[1],(),'qualified variation'))
    scope=TrajectoryScope('inquiry',s,ps,'qualified trajectory scope')
    return packet,cuts,by,scope,(*bs,s,*ps,scope)


def run(p,cuts,by,s,ad,labels,limits=Limits()):
    return tuple(map(json.loads,_kernel(p,labels,by,cuts,s,'inquiry',ad,limits)))


def test_persistent_background_constrains_distant_observations():
    p,cuts,by,s,ad=fixture();a,b=run(p,cuts,by,s,ad,{'first':'SUPPORTED_ONLY','middle':'UNRESOLVED','last':'SUPPORTED_ONLY'})
    assert (a['histories'],a['compatible'])==(3,0)
    assert (b['histories'],b['compatible'])==(27,3)
    assert sum(v[1] for v in b['joint_predictions'])==3
    assert {dict(v)['middle'] for v,_,_ in b['joint_predictions']}=={True,False}
    for v,n,w in b['joint_predictions']:
        assert dict(w[0][1])['x']=='0' and dict(w[2][1])['x']=='2'


def test_typed_values_and_conflict_do_not_become_facts():
    p,cuts,by,s,ad=fixture((1,True,None));a,b=run(p,cuts,by,s,ad,{'first':'SUPPORTED_ONLY','middle':'CONFLICTED','last':'UNRESOLVED'})
    assert a['compatible']==1 and b['compatible']==9
    assert dict(a['joint_predictions'][0][0])=={'first':True,'middle':False,'last':False}
    assert all(dict(w[0][1])['x']=='1' for _,_,w in b['joint_predictions'])


def test_exact_persistence_and_envelope_bounds():
    p,cuts,by,s,ad=fixture();labels={k:'UNRESOLVED' for k in by}
    for item in (s,s.structural,s.persistence[0],s.structural.bindings[0]):
        with pytest.raises(BridgeHold):run(p,cuts,by,s,tuple(x for x in ad if x!=item),labels)
    wrong=replace(s.persistence[0],variables=('y',));bad=replace(s,persistence=(wrong,s.persistence[1]))
    with pytest.raises(BridgeHold,match='exogenous'):run(p,cuts,by,bad,(*ad,wrong,bad),labels)
    with pytest.raises(BridgeHold,match='envelope'):run(p,cuts,by,s,ad,labels,Limits(worlds=20))
    with pytest.raises(BridgeHold):run(p,cuts,{**by,'middle':99},s,ad,labels)


def test_100_random_repeated_typed_accounts_against_independent_paths():
    rng=random.Random(182);values=(0,True,None);grades=('SUPPORTED_ONLY','COUNTERSUPPORTED_ONLY','UNRESOLVED','CONFLICTED')
    for _ in range(100):
        p,cuts,by,s,ad=fixture(values)
        for r in p['rivals']:
            for row in r['equations'][0]['table']:row[1]=rng.choice(values)
        ss=replace(s.structural,packet_pin=digest(p));s=replace(s,structural=ss);ad=(*ss.bindings,ss,*s.persistence,s)
        labels={k:rng.choice(grades) for k in by};rows=run(p,cuts,by,s,ad,labels)
        for r,c,persistent in zip(p['rivals'],rows,(True,False)):
            table={canonical(x[0]):canonical(y) for x,y in r['equations'][0]['table']};expected={}
            for seq in product(table,repeat=3):
                if persistent and len(set(seq))!=1:continue
                vector=tuple(sorted((k,table[seq[i]]==canonical(values[i])) for k,i in by.items()))
                if any(labels[k] in grades[:2] and b!=(labels[k]==grades[0]) for k,b in vector):continue
                expected[vector]=expected.get(vector,0)+1
            assert c['compatible']==sum(expected.values())
            assert {tuple(tuple(x) for x in v):n for v,n,w in c['joint_predictions']}==expected
