"""Actual typed relational action construction and separate paired-plan admission."""
from dataclasses import asdict,replace
import json
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from B179_COMMON_STRUCTURAL_BRIDGE import Binding,Scope,BridgeHold
from B180_COMMON_STRUCTURAL_INTERVENTIONS import Action
from B182_COMMON_TRAJECTORY_BRIDGE import Persistence,TrajectoryScope,assess as trajectory
from B203_RELATIONAL_ACTION_DESIGN import Intent,propose,verify,assess
from test_B199_RELATIONAL_TYPED_SCIENCE import setup
from test_B200_RELATIONAL_TIMELINE import fixture


def test_actual_relational_action_design_and_paired_prediction():
    r,f,ad,*_=setup(True);a=r.assessment
    acts=tuple(Action(n,'x','true','qualified native relation action') for n in ('composition','independent'))
    i=Intent('change relation','p0',True,acts,'qualified relation action intent');ad=(*ad,*acts,i)
    p=propose(a,f,(i,),admitted=ad,warrant='joint design');assert verify(p,a,f,admitted=ad)==p
    assert p.probe_images[0][3]==a.inquiry.probes[0].fact.id
    with pytest.raises(BridgeHold):assess(p,a,f,admitted=ad)
    new=(*ad,*p.design.interventions,p.design);result=assess(p,a,f,admitted=new)
    rows=tuple(map(json.loads,result.candidates));assert [x['baseline_compatible'] for x in rows]==[4,4]
    assert all(dict(av)['p0'] for row in rows for _,av,_,_ in row['paired_predictions'])
    assert {dict(av)['p2'] for _,av,_,_ in rows[0]['paired_predictions']}=={False,True}
    assert {dict(av)['p2'] for _,av,_,_ in rows[1]['paired_predictions']}=={False}
    assert not f.active


def test_wrong_or_unadmitted_native_correspondence_refused():
    r,f,ad,*_=setup(True);a=r.assessment;acts=tuple(Action(n,'x','true','qualified native action') for n in ('composition','independent'))
    i=Intent('change','p0',True,acts,'qualified intent');ad=(*ad,*acts,i)
    for bad in (replace(acts[0],variable='y'),replace(acts[0],value_json='false')):
        x=replace(i,actions=(bad,acts[1]))
        with pytest.raises(BridgeHold,match='does not realize'):propose(a,f,(x,),admitted=(*ad,bad,x),warrant='joint')
    with pytest.raises(BridgeHold):propose(a,f,(i,),admitted=tuple(x for x in ad if x!=acts[0]),warrant='joint')
    with pytest.raises(BridgeHold):propose(a,f,(replace(i,truth=False),),admitted=ad,warrant='joint')


def test_actual_dated_relational_actions_target_own_cut_only():
    q,f,ad,late=fixture();f=f.revoke(late[0].id).revoke(late[2].id);names=('persistent','varying')
    packet=dict(reason='Persistent versus varying',rivals=[dict(name=n,account='generated rival',variables=[dict(name=k,meaning='relation condition',domain=[False,True]) for k in ('x','y','z')],equations=[]) for n in names])
    pin=digest(asdict(q));bs=tuple(Binding(n,b.name,('x','y','z')[int(b.local[-1])],('true',),'qualified mapping') for n in names for b in q.bindings)
    ss=Scope(digest(packet),pin,bs,'qualified scope');ps=(Persistence('persistent',('x','y','z'),'qualified persistence'),Persistence('varying',(),'qualified variation'));ts=TrajectoryScope(pin,ss,ps,'qualified timeline');ad=(*ad,*bs,ss,*ps,ts)
    a=trajectory(q,f,packet,ts,admitted=ad)
    actions=tuple(Action(n,'z','false','qualified local relation action') for n in names)
    i=Intent('change late relation','late p2',False,actions,'qualified intent');ad=(*ad,*actions,i)
    p=propose(a,f,(i,),admitted=ad,warrant='qualified design');assert p.design.interventions[0].cut=='late'
    result=assess(p,a,f,admitted=(*ad,*p.design.interventions,p.design))
    for row in map(json.loads,result.candidates):
        for v,av,_,w in row['paired_predictions']:
            assert dict(v)['early p2']==dict(av)['early p2']==True and dict(av)['late p2']==False
    assert len(f.active)==3
