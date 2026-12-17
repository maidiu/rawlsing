from dataclasses import replace
import json
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import Entity,Source,Bundle,EvidenceFabric,observe,canonical
from B155_OBSERVATION_SCIENCE import Lens,Operand,Inquiry,ScienceHold,read
from B156_OBSERVATION_CONTINUATION import start,Change,replay_chain
from B158_OBSERVATION_ACQUISITION import Cell,Outcome,Offer,Receipt,plan,receive
from test_B156_OBSERVATION_CONTINUATION import wire
from test_B157_OBSERVATION_RELATIONS import related


def empty_ground():
    s=Source('independent register','1','register://a','exact-pin','archive owner')
    a=Lens(s,Entity('institution','cooperative'),'charter',(),'1842','','RULED','independent charter coordinate')
    b=Lens(s,Entity('institution','cooperative'),'authorization',(),'1842','','RULED','independent authorization coordinate')
    operands=(Operand('charter','Recorded charter',(a,),True,'qualified charter'),Operand('authority','Recorded authorization',(b,),True,'qualified authorization'))
    q=Inquiry('Do both independent conditions hold?',operands,'bounded scope')
    p=dict(reason='Jointly necessary conditions',concepts=[dict(name='capacity',meaning='Both recorded conditions',expr=['and',['eq','charter',True],['eq','authority',True]])],rivals=[dict(name='yes',account='Both conditions',claims=[['concept','capacity']]),dict(name='no',account='Not both',claims=[['not',['concept','capacity']]])])
    offers=tuple(Offer(k,(l,),(Outcome('positive',(Cell(l,'ASSERTED','true'),)),Outcome('unavailable',None)),'independent access and bounded answer envelope') for k,l in (('charter-offer',a),('authority-offer',b)))
    f=EvidenceFabric.empty();ad=(s,a,b,*operands,q,*offers)
    return q,f,ad,p,offers


def returned(offer,value,locator='answer'):
    l=offer.lenses[0]
    return Bundle('independent receipt',l.source,(observe(l.predicate,l.subject,value,l.source,locator,context=l.context,at=l.at,unit=l.unit,mode=l.mode),))


def test_actual_u01_combined_conditional_packages_no_fabricated_evidence(wire):
    q,f,ad,p,offers=empty_ground();r=start(q,f,lambda _:json.dumps(p),admitted=ad)
    frames=((f,ad),);s=plan((r,),frames,offers)
    assert s.base==(('yes','UNRESOLVED'),('no','UNRESOLVED'))
    assert s.minimal_discriminating==(tuple(o.key for o in offers),)
    assert s.candidates[0][1]==(1,2,0)
    assert s.scenarios==8
    assert read(q,f,admitted=ad)['operands']=={'charter':(),'authority':()}
    assert f.history==() and s.grade.startswith('CONDITIONAL_ANSWER_ENVELOPE')
    assert '@hyp:' not in repr(s)
    with pytest.raises(ScienceHold,match='scenario budget'):plan((r,),frames,offers,scenario_cap=3)
    with pytest.raises(ScienceHold):plan((r,),frames,(replace(offers[0],warrant='different'),))


def test_actual_positive_acquisition_advances_same_theory_and_no_model(wire):
    q,f,ad,p,offers=empty_ground();calls=[]
    def model(x):calls.append(x);return json.dumps(p)
    r=start(q,f,model,admitted=ad);frames=((f,ad),);s=plan((r,),frames,offers)
    o=offers[0];b=returned(o,True);after=f.admit(b)
    change=Change(f.snapshot_digest,after.snapshot_digest,'ADMIT',None,b,'independent admission')
    receipt=Receipt(s.identity,r.identity,o,o.outcomes[0],f.snapshot_digest,after.snapshot_digest,b.id,'independent returned answer')
    new=(*ad,b,change,receipt)
    received=receive((r,),frames,s,receipt,after,change,admitted=new);r2=received.record
    assert received.grade=='RECEIVED_ACTUAL_ANSWER' and len(calls)==1 and r2.proposal==r.proposal
    assert replay_chain((r,r2),(*frames,(after,new)))==r2
    s2=plan((r,r2),(*frames,(after,new)),offers,attempted=received.attempted)
    assert tuple(x[0] for x in s2.candidates)==((offers[1].key,),)
    assert s2.minimal_discriminating==((offers[1].key,),)
    for missing in (receipt,change,b):
        with pytest.raises(ScienceHold):receive((r,),frames,s,receipt,after,change,admitted=tuple(x for x in new if x!=missing))


def test_unavailable_is_not_negative_and_alias_not_retried(wire):
    q,f,ad,p,offers=empty_ground();r=start(q,f,lambda _:json.dumps(p),admitted=ad);s=plan((r,),((f,ad),),offers)
    o=offers[0];receipt=Receipt(s.identity,r.identity,o,o.outcomes[1],r.snapshot,r.snapshot,None,'independent unavailable answer')
    new=(*ad,receipt);result=receive((r,),((f,ad),),s,receipt,f,None,admitted=new)
    assert result.record==r and result.grade=='UNAVAILABLE_NO_NEW_EVIDENCE' and f.history==()
    alias=replace(o,key='renamed',warrant='separate name for same coordinate')
    s2=plan((r,),((f,(*new,alias)),),(alias,offers[1]),attempted=result.attempted)
    assert tuple(x[0] for x in s2.candidates)==((offers[1].key,),)
    with pytest.raises(ScienceHold):receive((r,),((f,ad),),s,receipt,f,None,admitted=ad)


def test_unanticipated_actual_answer_is_not_rejected_as_failed_prediction(wire):
    q,f,ad,p,offers=empty_ground();r=start(q,f,lambda _:json.dumps(p),admitted=ad);s=plan((r,),((f,ad),),offers)
    o=offers[0];b=returned(o,False);after=f.admit(b)
    change=Change(r.snapshot,after.snapshot_digest,'ADMIT',None,b,'independently admitted surprise')
    surprise=Outcome('UNANTICIPATED',(Cell(o.lenses[0],'ASSERTED','false'),))
    receipt=Receipt(s.identity,r.identity,o,surprise,r.snapshot,after.snapshot_digest,b.id,'independently observed surprise')
    new=(*ad,b,change,receipt);result=receive((r,),((f,ad),),s,receipt,after,change,admitted=new)
    assert result.grade=='UNANTICIPATED_ACTUAL_ANSWER'
    assert json.loads(result.record.assessment)['rivals'][0][1]=='COUNTERSUPPORTED_ONLY'
    wrong=replace(receipt,outcome=o.outcomes[0])
    with pytest.raises(ScienceHold,match='does not match'):receive((r,),((f,ad),),s,wrong,after,change,admitted=(*new,wrong))
    with pytest.raises(ScienceHold):receive((r,),((f,ad),),replace(s,identity='bad'),receipt,after,change,admitted=new)


def test_relation_specific_offer_preserves_pairing_and_exposes_conflict(wire):
    q,f,ad,p,b,item=related();r=start(q,f,lambda _:json.dumps(p),admitted=ad)
    l=q.relations[0].pairs[0].right
    o=Offer('later archive',(l,),(Outcome('contrary',(Cell(l,'ASSERTED','2'),)),Outcome('unavailable',None)),'qualified alternative evidence')
    s=plan((r,),((f,(*ad,o)),),(o,));c=s.candidates[0]
    assert c[1]==(0,0,2)
    assert c[2][0][1]==(('increase','CONFLICTED'),('no-increase','CONFLICTED'))
    assert s.minimal_discriminating==()
    invalid=replace(o,outcomes=(Outcome('bad',(Cell(l,'ASSERTED','true'),)),o.outcomes[1]))
    with pytest.raises(ScienceHold,match='noninteger'):plan((r,),((f,(*ad,invalid)),),(invalid,))


def test_overlapping_and_unavailable_menus_not_fake_joint_support(wire):
    q,f,ad,p,offers=empty_ground();r=start(q,f,lambda _:json.dumps(p),admitted=ad)
    a,b=offers;both=Offer('combined',a.lenses+b.lenses,(Outcome('both',a.outcomes[0].cells+b.outcomes[0].cells),Outcome('unavailable',None)),'independent combined offer')
    s=plan((r,),((f,(*ad,both)),),(*offers,both))
    assert set(s.minimal_discriminating)=={('combined',),(a.key,b.key)}
    assert all(not ('combined' in keys and len(keys)>1) for keys,_,_ in s.candidates)
    no_unavailable=replace(a,outcomes=(a.outcomes[0],Outcome('other',(Cell(a.lenses[0],'ASSERTED','false'),))))
    with pytest.raises(ScienceHold,match='unavailable'):plan((r,),((f,(*ad,no_unavailable)),),(no_unavailable,))
