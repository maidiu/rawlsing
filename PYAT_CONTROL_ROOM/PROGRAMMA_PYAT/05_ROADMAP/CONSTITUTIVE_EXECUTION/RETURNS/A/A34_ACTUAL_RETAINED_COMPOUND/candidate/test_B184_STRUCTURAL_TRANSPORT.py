from dataclasses import replace
import json,random
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from B179_COMMON_STRUCTURAL_BRIDGE import Binding,Scope,BridgeHold,Limits,_kernel
from B184_STRUCTURAL_TRANSPORT import ValueMap,VariableMap,ProbeMap,_translate,_target_scope,_changes
from test_B182_COMMON_TRAJECTORY_BRIDGE import fixture as trajectory_fixture

def fixture(values=(0,1,2)):
    p,cuts,by,s,ad=trajectory_fixture(values)
    return p,cuts,by,s.structural,ad


def maps(p,scope,values):
    vs=tuple(VariableMap(r['name'],v['name'],'new '+v['name'],'receiving concept',tuple(ValueMap(canonical(x),canonical(values[canonical(x)]),'qualified typed equivalence') for x in v['domain']),'qualified variable equivalence') for r in p['rivals'] for v in r['variables'])
    ps=tuple(ProbeMap(k,'new '+k,'qualified proposition correspondence') for k in sorted({b.probe for b in scope.bindings}))
    ad=(*vs,*ps,*(v for m in vs for v in m.values))
    return vs,ps,ad


def target(p,expected,ad):
    bs=tuple(Binding(n,k,v,vs,'qualified receiving correspondence') for n,k,v,vs in expected)
    s=Scope(digest(p),'target',bs,'qualified receiving scope');ad=(*ad,*bs,s)
    _target_scope(s,expected,p,ad);return s,ad


def test_total_mechanism_relabeling_and_independent_target_evidence():
    p,_,by,scope,old_ad=fixture();labels={k:'UNRESOLVED' for k in by};labels['first']='SUPPORTED_ONLY'
    old=_kernel(p,labels,scope,'inquiry',old_ad,Limits());vs,ps,ad=maps(p,scope,{'0':'low','1':'middle','2':'high'})
    q,expected,pm=_translate(p,scope,vs,ps,ad);s,ad=target(q,expected,ad)
    new=_kernel(q,{pm[k]:v for k,v in labels.items()},s,'target',ad,Limits())
    assert all(a==b and all(x==y for _,x,y in cells) for _,a,b,cells in _changes(old,new,pm))
    different={pm[k]:v for k,v in labels.items()};different[pm['last']]='SUPPORTED_ONLY'
    new=_kernel(q,different,s,'target',ad,Limits())
    assert all((a,b)==(1,0) for _,a,b,_ in _changes(old,new,pm))


def test_missing_or_lossy_correspondence_and_changed_receiving_binding():
    p,_,_,scope,_=fixture();vs,ps,ad=maps(p,scope,{'0':'low','1':'middle','2':'high'})
    for item in (vs[0],vs[0].values[0],ps[0]):
        with pytest.raises(BridgeHold):_translate(p,scope,vs,ps,tuple(x for x in ad if x!=item))
    v=vs[0];badval=replace(v.values[1],new=v.values[0].new);bad=replace(v,values=(v.values[0],badval,*v.values[2:]))
    with pytest.raises(BridgeHold,match='nonbijective'):_translate(p,scope,(bad,*vs[1:]),ps,(*ad,bad,badval))
    q,expected,pm=_translate(p,scope,vs,ps,ad);s,ad=target(q,expected,ad)
    b=replace(s.bindings[0],values_json=(canonical('high'),));changed=replace(s,bindings=(b,*s.bindings[1:]))
    if changed!=s:
        with pytest.raises(BridgeHold,match='interpretation changed'):_target_scope(changed,expected,q,(*ad,b,changed))
    with pytest.raises(BridgeHold):_target_scope(s,expected,q,tuple(x for x in ad if x!=s.bindings[0]))


def test_100_random_typed_mechanism_isomorphisms():
    rng=random.Random(184);values=(0,True,None);grades=('SUPPORTED_ONLY','COUNTERSUPPORTED_ONLY','UNRESOLVED','CONFLICTED')
    for _ in range(100):
        p,_,by,s,_=fixture(values)
        for r in p['rivals']:
            for row in r['equations'][0]['table']:row[1]=rng.choice(values)
        s=replace(s,packet_pin=digest(p));old_ad=(*s.bindings,s)
        labels={k:rng.choice(grades) for k in by};old=_kernel(p,labels,s,'inquiry',old_ad,Limits())
        dst=['different',17,{'type':'symbol'}];rng.shuffle(dst);vs,ps,ad=maps(p,s,{canonical(x):v for x,v in zip(values,dst)})
        q,expected,pm=_translate(p,s,vs,ps,ad);ss,ad=target(q,expected,ad)
        new=_kernel(q,{pm[k]:v for k,v in labels.items()},ss,'target',ad,Limits())
        assert all(a==b and all(x==y for _,x,y in cells) for _,a,b,cells in _changes(old,new,pm))
