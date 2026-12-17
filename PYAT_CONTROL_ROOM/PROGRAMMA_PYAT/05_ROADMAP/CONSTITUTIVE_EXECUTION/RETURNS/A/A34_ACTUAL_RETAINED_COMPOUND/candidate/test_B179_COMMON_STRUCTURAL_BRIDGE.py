import json,random
from dataclasses import replace
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from B179_COMMON_STRUCTURAL_BRIDGE import Binding,Scope,Limits,BridgeHold,_kernel,_wrap,_unwrap


def fixture(values=(0,1,True,None,{'class':'worker'},'"literal')):
    vs=list(values); raw=tuple(sorted(canonical(v) for v in vs))
    def model(name,outputs):
        return dict(name=name,account='distinct finite account',variables=[dict(name='x',meaning='latent',domain=vs),dict(name='y',meaning='outcome',domain=vs)],equations=[dict(target='y',parents=['x'],table=[[[v],w] for v,w in zip(vs,outputs)])])
    p=dict(reason='rivals',rivals=[model('same',vs),model('reverse',vs[::-1])]); bs=tuple(Binding(n,k,v,(canonical(value),),'qualified correspondence') for n in ('same','reverse') for k,v,value in (('origin','x',vs[0]),('outcome','y',vs[0])))
    s=Scope(digest(p),'inquiry',bs,'qualified scope');return p,s,(*bs,s)


def run(p,s,ad,labels=None,limits=Limits()):
    return tuple(map(json.loads,_kernel(p,labels or {'origin':'UNRESOLVED','outcome':'SUPPORTED_ONLY'},s,'inquiry',ad,limits)))


def test_reversible_typed_adapter():
    p,s,ad=fixture();a,b=run(p,s,ad)
    assert a['worlds']==b['worlds']==6 and a['compatible']==b['compatible']==1
    assert dict(a['joint_predictions'][0][0])=={'origin':True,'outcome':True}
    assert dict(b['joint_predictions'][0][0])=={'origin':False,'outcome':True}
    for x in (0,1,True,False,None,{'k':[1]},'"literal','1','v:1'):
        assert _unwrap(canonical(_wrap(canonical(x))))==canonical(x)


def test_exact_scope_and_conflict_unknown_never_force_boolean():
    p,s,ad=fixture();a,b=run(p,s,ad,{'origin':'CONFLICTED','outcome':'UNRESOLVED'})
    assert a['compatible']==b['compatible']==6
    for x in (s,s.bindings[0]):
        with pytest.raises(BridgeHold):run(p,s,tuple(y for y in ad if y!=x))
    bad=replace(s,packet_pin='wrong')
    with pytest.raises(BridgeHold):run(p,bad,(*ad,bad))
    for limit in (Limits(worlds=1),Limits(table_rows=1),Limits(work=1)):
        with pytest.raises(BridgeHold,match='budget'):run(p,s,ad,limits=limit)


def test_typed_duplicate_and_out_of_domain_mapping_rejected():
    p,s,ad=fixture();b=replace(s.bindings[0],values_json=('2',));bad=replace(s,bindings=(b,*s.bindings[1:]))
    with pytest.raises(BridgeHold):run(p,bad,(*ad,b,bad))
    p['rivals'][0]['equations'][0]['table'][0][1]='unbound';bad=replace(s,packet_pin=digest(p))
    with pytest.raises(BridgeHold):run(p,bad,(*ad,bad))


def test_100_random_multivalued_accounts_against_truth_table_oracle():
    rng=random.Random(179);values=(0,1,True,None,'1')
    for _ in range(100):
        p,s,ad=fixture(values)
        for r in p['rivals']:
            for row in r['equations'][0]['table']:row[1]=rng.choice(values)
        s=replace(s,packet_pin=digest(p));ad=(*s.bindings,s)
        grades=('SUPPORTED_ONLY','COUNTERSUPPORTED_ONLY','CONFLICTED','UNRESOLVED');labels={k:rng.choice(grades) for k in ('origin','outcome')}
        actual=run(p,s,ad,labels)
        for r,c in zip(p['rivals'],actual):
            expected={}
            for (x,),y in r['equations'][0]['table']:
                vector=(('origin',canonical(x)=='0'),('outcome',canonical(y)=='0'))
                if any(labels[k] in grades[:2] and v!=(labels[k]==grades[0]) for k,v in vector):continue
                expected[vector]=expected.get(vector,0)+1
            assert c['compatible']==sum(expected.values())
            assert {tuple(tuple(z) for z in v):n for v,n,w in c['joint_predictions']}==expected
