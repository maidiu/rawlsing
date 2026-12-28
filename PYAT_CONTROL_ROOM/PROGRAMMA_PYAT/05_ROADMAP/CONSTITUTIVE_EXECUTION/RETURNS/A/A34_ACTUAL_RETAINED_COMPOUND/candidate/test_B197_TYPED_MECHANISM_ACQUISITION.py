"""Actual A121/U01/B158/B179/B194 acquisition with controlled model callback."""
from dataclasses import replace
import json
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import Bundle,observe,canonical
from B155_OBSERVATION_SCIENCE import ScienceHold
from B156_OBSERVATION_CONTINUATION import Change
from B158_OBSERVATION_ACQUISITION import Cell,Outcome,Offer,Receipt
from B193_TYPED_MECHANISM_ORIGINATION import nominate
from B194_TYPED_MECHANISM_CONTINUATION import start,advance,replay
from B197_TYPED_MECHANISM_ACQUISITION import plan,receive
from test_B189_ACTUAL_ABSTRACTION import fixture
from test_B193_TYPED_MECHANISM_ORIGINATION import packet


def setup(empty=True):
    a,f,ad,*_=fixture(False);calls=[]
    if empty:f=f.revoke(f.history[0].id)
    def model(raw):calls.append(raw);return canonical(packet(a))
    offers=tuple(Offer('archive '+o.name,(l,),(Outcome('low',(Cell(l,'ASSERTED','0'),)),Outcome('high',(Cell(l,'ASSERTED','3'),)),Outcome('unavailable',None)),'qualified archival offer') for o in a.inquiry.inquiry.operands for l in o.lenses)
    ad=(*ad,*offers);c=nominate(a.inquiry,f,model,admitted=ad);r=start(c,f,a.scope,admitted=ad)
    return r,f,ad,offers,calls


def answer(r,f,ad,p,o,value,outcome):
    l=o.lenses[0];b=Bundle('returned archive',l.source,(observe(l.predicate,l.subject,value,l.source,'received '+o.key,at=l.at,unit=l.unit,mode=l.mode),))
    g=f.admit(b);ch=Change(r.snapshot,g.snapshot_digest,'ADMIT',None,b,'independent answer');rc=Receipt(p.identity,r.identity,o,outcome,r.snapshot,g.snapshot_digest,b.id,'independent actual receipt')
    return g,ch,rc,(*ad,b,ch,rc)


def counts(r):return tuple(json.loads(x)['compatible'] for x in r.assessment.candidates)


def test_joint_discrimination_and_unavailable_guarantee():
    r,f,ad,offers,calls=setup();p=plan((r,),((f,ad),),offers)
    assert p.base==(('same',4),('reverse',4)) and p.scenarios==15
    assert p.minimal_discriminating==((offers[0].key,offers[1].key),)
    names,summary,effects=p.candidates[0];assert summary==(1,1,0,False,False)
    assert all(x[1][0]==0 for x in p.candidates if len(x[0])==1)
    assert len(f.active)==0 and len(f.history)==1 and len(calls)==1 and '@hyp:' not in repr(p)
    with pytest.raises(ScienceHold,match='scenario budget'):plan((r,),((f,ad),),offers,scenario_cap=1)
    with pytest.raises(ScienceHold,match='work budget'):plan((r,),((f,ad),),offers,work_cap=1)


def test_actual_unanticipated_answer_and_attempt_history():
    r,f,ad,offers,calls=setup();h=(r,);frames=((f,ad),);p=plan(h,frames,offers)
    o=offers[0];g,ch,rc,new=answer(r,f,ad,p,o,0,o.outcomes[0]);out=receive(h,frames,p,rc,g,ch,admitted=new);s=out.record
    assert counts(s)==(2,2) and len(calls)==1 and s.assessment.packet==r.assessment.packet
    h=(*h,s);frames=(*frames,(g,new));p2=plan(h,frames,offers,attempted=out.attempted)
    assert p2.minimal_discriminating==((offers[1].key,),)
    o=offers[1];unexpected=Outcome('UNANTICIPATED',(Cell(o.lenses[0],'ASSERTED','2'),));j,ch2,rc2,newer=answer(s,g,new,p2,o,2,unexpected)
    got=receive(h,frames,p2,rc2,j,ch2,admitted=newer);t=got.record
    assert got.grade=='UNANTICIPATED_ACTUAL_ANSWER' and counts(t)==(0,2) and len(calls)==1
    assert replay((*h,t),(*frames,(j,newer)))==t
    with pytest.raises(ScienceHold):receive(h,frames,p2,rc2,j,ch2,admitted=newer[:-1])
    # A retained attempt must have been qualified in the historical frame.
    badframes=((f,tuple(x for x in ad if x!=offers[0])),frames[1])
    with pytest.raises(ScienceHold):plan(h,badframes,offers,attempted=out.attempted)


def test_conflict_reopens_rival_and_unavailable_does_not_change_fabric():
    r,f,ad,offers,calls=setup(False);p=plan((r,),((f,ad),),offers)
    o=offers[1];g,ch,rc,new=answer(r,f,ad,p,o,3,o.outcomes[1]);s=receive((r,),((f,ad),),p,rc,g,ch,admitted=new).record
    assert counts(s)==(0,2)
    # An independently available contradictory reading of x can reopen same.
    p2=plan((r,s),((f,ad),(g,new)),offers)
    scenario=next(e for names,_,es in p2.candidates if names==(offers[0].key,) for e in es if e[0]==('high',))
    assert dict(scenario[1])['probe x']=='CONFLICTED' and scenario[2]==(('same',2),('reverse',2)) and scenario[3][2]==1
    u=offers[0];rr=Receipt(p2.identity,s.identity,u,u.outcomes[-1],s.snapshot,s.snapshot,None,'independent unavailability')
    newer=(*new,rr);out=receive((r,s),((f,ad),(g,new)),p2,rr,g,None,admitted=newer)
    assert out.record==s and out.grade=='UNAVAILABLE_NO_NEW_EVIDENCE'
    alias=replace(u,key='renamed archive');newer=(*newer,alias)
    p3=plan((r,s),((f,ad),(g,newer)),(alias,offers[1]),attempted=out.attempted)
    assert all(alias.key not in x[0] for x in p3.candidates)
    assert len(g.history)==2 and len(calls)==1
