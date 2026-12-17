from dataclasses import replace
import json
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import Bundle,observe
from B155_OBSERVATION_SCIENCE import ScienceHold
from B156_OBSERVATION_CONTINUATION import Change
from B158_OBSERVATION_ACQUISITION import Cell,Outcome,Offer,Receipt
from B171_TEMPORAL_CONTINUATION import start,replay
from B172_TEMPORAL_ACQUISITION import plan,receive
from test_B169_TEMPORAL_MECHANISMS import fixture
from test_B156_OBSERVATION_CONTINUATION import wire


def setup():
    q,f,ad,_,rows=fixture();f=f.revoke(rows[1].id)
    def model(name,op):
        return dict(name=name,account='Distinct joint temporal predictions',parameters=[],drivers=[],states=[dict(name='latent',meaning='Hypothetical persistent condition',domain=[False,True],initial=[False,True])],updates={'latent':['state','latent']},outputs={'p0':['const',True],'p1':['state','latent'],'p2':['state','latent'] if op=='same' else ['not',['state','latent']]})
    p=dict(reason='Stable versus reversed manifestation',rivals=[model('same','same'),model('switch','switch')])
    ls=tuple(a.lenses[0] for a in q.structural.inquiry.operands)
    offers=tuple(Offer('archive '+str(i),(ls[i],),(Outcome('yes',(Cell(ls[i],'ASSERTED',str(i+1)),)),Outcome('no',(Cell(ls[i],'ASSERTED','1'),)),Outcome('unavailable',None)),'independently qualified dated archive') for i in (1,2))
    return q,f,(*ad,*offers),p,offers


def answer(offer,value):
    l=offer.lenses[0]
    return Bundle('received archive',l.source,(observe(l.predicate,l.subject,value,l.source,'returned '+offer.key,at=l.at,unit=l.unit,mode=l.mode),))


def test_joint_temporal_discrimination_not_individual_marginals(wire):
    q,f,ad,p,offers=setup();r=start(q,f,lambda _:json.dumps(p),admitted=ad)
    planned=plan((r,),((f,ad),),offers)
    assert planned.base==(('same',2),('switch',2))
    assert planned.minimal_discriminating==(tuple(o.key for o in offers),)
    assert planned.scenarios==15
    assert '@hyp:' not in repr(planned)
    assert len(f.active)==1 and len(f.history)==2
    assert all(x[1][0]==0 for x in planned.candidates if len(x[0])==1)
    with pytest.raises(ScienceHold,match='scenario budget'):plan((r,),((f,ad),),offers,scenario_cap=1)


def test_actual_unanticipated_temporal_answer_and_attempt_conservation(wire):
    q,f,ad,p,offers=setup();calls=[]
    def model(raw):calls.append(raw);return json.dumps(p)
    a=start(q,f,model,admitted=ad);history=(a,);frames=((f,ad),);pl=plan(history,frames,offers)
    o=offers[0];b=answer(o,2);g=f.admit(b);c=Change(a.snapshot,g.snapshot_digest,'ADMIT',None,b,'independent answer')
    rc=Receipt(pl.identity,a.identity,o,o.outcomes[0],a.snapshot,g.snapshot_digest,b.id,'independent answer receipt')
    new=(*ad,b,c,rc);got=receive(history,frames,pl,rc,g,c,admitted=new);x=got.record
    assert x.proposal==a.proposal and len(calls)==1
    history=(*history,x);frames=(*frames,(g,new));pl2=plan(history,frames,offers,attempted=got.attempted)
    assert pl2.minimal_discriminating==((offers[1].key,),)
    assert all(offers[0].key not in z[0] for z in pl2.candidates)
    o=offers[1];b2=answer(o,0);h=g.admit(b2);c2=Change(x.snapshot,h.snapshot_digest,'ADMIT',None,b2,'independent unexpected answer')
    outcome=Outcome('UNANTICIPATED',(Cell(o.lenses[0],'ASSERTED','0'),))
    rc2=Receipt(pl2.identity,x.identity,o,outcome,x.snapshot,h.snapshot_digest,b2.id,'independent unexpected receipt')
    newer=(*new,b2,c2,rc2);received=receive(history,frames,pl2,rc2,h,c2,admitted=newer);y=received.record
    assert received.grade=='UNANTICIPATED_ACTUAL_ANSWER' and len(calls)==1 and y.proposal==a.proposal
    assert [json.loads(c)['compatible'] for c in y.assessment.candidates]==[0,1]
    assert replay((*history,y),(*frames,(h,newer)))==y
    for missing in (rc2,c2,b2):
        with pytest.raises(ScienceHold):receive(history,frames,pl2,rc2,h,c2,admitted=tuple(v for v in newer if v!=missing))


def test_unavailable_and_same_scope_alias_no_new_evidence(wire):
    q,f,ad,p,offers=setup();a=start(q,f,lambda _:json.dumps(p),admitted=ad);history=(a,);frames=((f,ad),)
    pl=plan(history,frames,offers);o=offers[0];r=Receipt(pl.identity,a.identity,o,o.outcomes[-1],a.snapshot,a.snapshot,None,'independently unavailable')
    new=(*ad,r);got=receive(history,frames,pl,r,f,None,admitted=new)
    assert got.record==a and got.grade=='UNAVAILABLE_NO_NEW_EVIDENCE'
    alias=replace(o,key='same renamed');new=(*new,alias)
    next_plan=plan(history,((f,new),),(alias,offers[1]),attempted=got.attempted)
    assert all(alias.key not in x[0] for x in next_plan.candidates)
    with pytest.raises(ScienceHold):receive(history,frames,pl,r,f,None,admitted=ad)


def test_conflict_can_reopen_model_and_no_hypothetical_source_minted(wire):
    q,f,ad,p,offers=setup();o=offers[0];b=answer(o,2);f=f.admit(b);ad=(*ad,b)
    o2=offers[1];b2=answer(o2,3);f=f.admit(b2);ad=(*ad,b2)
    r=start(q,f,lambda _:json.dumps(p),admitted=ad);pl=plan((r,),((f,ad),),offers)
    assert pl.base==(('same',1),('switch',0))
    scenario=next(v for names,_,vs in pl.candidates if names==(o2.key,) for v in vs if v[0]==('no',))
    assert dict(scenario[1])['p2']=='CONFLICTED' and scenario[2]==(('same',1),('switch',1)) and scenario[3][2]==1
    assert len(f.active)==3
    with pytest.raises(ScienceHold,match='vector budget'):plan((r,),((f,ad),),offers,check_cap=1)
