from dataclasses import replace
import json
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import Bundle,observe
from B155_OBSERVATION_SCIENCE import Lens,Operand,RelationPair,Relation,NominatedInquiry,ScienceHold
from B156_OBSERVATION_CONTINUATION import start,Change
from B158_OBSERVATION_ACQUISITION import Cell,Outcome,Offer,Receipt,plan,receive
from B159_OBSERVATION_DISCOVERY import catalogue,nominate,verify_nomination,open_question,verify_open,slot_id
from test_B156_OBSERVATION_CONTINUATION import wire
from test_B157_OBSERVATION_RELATIONS import related


def sample():
    q,f,ad,theory,b,item=related();left=q.relations[0].pairs[0].left;right=q.relations[0].pairs[0].right
    spec=dict(question='Did reproductive stock expand between dated accounts?',reason='Investigate material reproduction rather than conflate periods',
        operands=[dict(name='earlier',meaning='Earlier recorded stock',slots=[slot_id(left)],functional=True),dict(name='later',meaning='Later recorded stock',slots=[slot_id(right)],functional=True)],
        relations=[dict(name='growth',left='earlier',right='later',kind='INTEGER_ORDER',pairs=[[slot_id(left),slot_id(right)]])])
    packet=dict(reason='Competing changes',concepts=[dict(name='growth condition',meaning='Later stock exceeds earlier stock',expr=['rel','growth','lt'])],rivals=[dict(name='growth',account='Expansion of recorded stock',claims=[['concept','growth condition']]),dict(name='no growth',account='No expansion',claims=[['not',['concept','growth condition']]])])
    return q,f,ad,theory,left,right,spec,packet


def qualify(n,left,right,spec,ad):
    a,b=(Operand(x['name'],x['meaning'],(l,),x['functional'],'independent operative meaning') for x,l in zip(spec['operands'],(left,right)))
    pair=RelationPair(left,right,'independently qualified dated comparison')
    r=Relation('growth',a.name,b.name,(pair,),'INTEGER_ORDER','independently qualified comparative scale')
    q=NominatedInquiry(spec['question'],(a,b),'independent question reception',(r,),n.identity,n.predecessor,spec['reason'])
    return q,(*ad,left,right,a,b,pair,r,q)


def test_discover_new_scope_from_real_admitted_sources_no_prior_ontology(wire):
    old,f,ad,theory,left,right,spec,packet=sample()
    source_ad=tuple(x for x in ad if type(x).__name__ in ('Source','Bundle'))
    calls=[]
    def discover(raw):calls.append(json.loads(raw));return json.dumps(spec)
    n=nominate(f,discover,admitted=source_ad)
    assert n.predecessor is None and calls[0]['prior'] is None
    assert {slot_id(left),slot_id(right)}<=set(calls[0]['slots'])
    assert verify_nomination(n,f,admitted=source_ad)==spec
    q,new=qualify(n,left,right,spec,source_ad)
    def theory_model(raw):calls.append(json.loads(raw));return json.dumps(packet)
    root=open_question(n,q,f,theory_model,admitted=new)
    assert root.inquiry==q and calls[-1]['investigation']['nomination']==n.identity
    assert json.loads(root.assessment)['rivals'][0][1]=='SUPPORTED_ONLY'
    assert verify_open(n,root,f,admitted=new)==root
    for x in (q,q.operands[0],q.relations[0],q.relations[0].pairs[0]):
        with pytest.raises(ScienceHold):open_question(n,q,f,theory_model,admitted=tuple(y for y in new if y!=x))
    assert len(calls)==2


def test_prospective_unobserved_coordinate_drives_actual_acquisition(wire):
    old,f,ad,theory,left,right,spec,packet=sample();missing=replace(right,at='1845',warrant='independently offered archival coordinate')
    spec['operands'][1]['slots']=[slot_id(missing)];spec['relations'][0]['pairs'][0][1]=slot_id(missing)
    ad=(*ad,missing)
    n=nominate(f,lambda _:json.dumps(spec),admitted=ad,prospective=(missing,))
    assert json.loads(n.prompt)['slots'][slot_id(missing)]['examples']==[]
    q,ad=qualify(n,left,missing,spec,ad)
    root=open_question(n,q,f,lambda _:json.dumps(packet),admitted=ad)
    assert json.loads(root.assessment)['rivals'][0][1]=='UNRESOLVED'
    o=Offer('later account',(missing,),(Outcome('higher',(Cell(missing,'ASSERTED','8'),)),Outcome('unavailable',None)),'independent offer')
    ad=(*ad,o);frames=((f,ad),);p=plan((root,),frames,(o,));assert p.minimal_discriminating==((o.key,),)
    bundle=Bundle('independent returned account',missing.source,(observe(missing.predicate,missing.subject,8,missing.source,'new-record',context=missing.context,at=missing.at,unit=missing.unit,mode=missing.mode),))
    after=f.admit(bundle);change=Change(root.snapshot,after.snapshot_digest,'ADMIT',None,bundle,'independent admission')
    receipt=Receipt(p.identity,root.identity,o,o.outcomes[0],root.snapshot,after.snapshot_digest,bundle.id,'independently received answer')
    r=receive((root,),frames,p,receipt,after,change,admitted=(*ad,bundle,change,receipt)).record
    assert r.proposal==root.proposal and json.loads(r.assessment)['rivals'][0][1]=='SUPPORTED_ONLY'


def test_predecessor_and_exact_independent_scope_conserved(wire):
    old,f,ad,theory,left,right,spec,packet=sample()
    prior=start(old,f,lambda _:json.dumps(theory),admitted=ad);history=(prior,);frames=((f,ad),)
    n=nominate(f,lambda _:json.dumps(spec),admitted=ad,history=history,frames=frames)
    assert json.loads(n.prompt)['prior']['identity']==prior.identity
    q,new=qualify(n,left,right,spec,ad)
    root=open_question(n,q,f,lambda _:json.dumps(packet),admitted=new,history=history,frames=frames)
    assert root.inquiry.predecessor==prior.identity
    with pytest.raises(ScienceHold):verify_open(n,root,f,admitted=new)
    bad=replace(q,motivation='different explanation');new=(*new,bad)
    with pytest.raises(ScienceHold,match='differs'):open_question(n,bad,f,lambda _:json.dumps(packet),admitted=new,history=history,frames=frames)
    altered=f.revoke(f.active[0])
    with pytest.raises(ScienceHold,match='predecessor'):verify_nomination(n,altered,admitted=new,history=history,frames=frames)


def test_unbound_coordinates_and_unadmitted_prospective_refused(wire):
    old,f,ad,theory,left,right,spec,packet=sample();bad=replace(right,at='unobserved')
    with pytest.raises(ScienceHold):nominate(f,lambda _:json.dumps(spec),admitted=ad,prospective=(bad,))
    spec['operands'][1]['slots']=['invented']
    with pytest.raises(ScienceHold,match='unbound'):nominate(f,lambda _:json.dumps(spec),admitted=ad)
    with pytest.raises(ScienceHold,match='slot budget'):catalogue(f,admitted=ad,slot_cap=1)
    with pytest.raises(ScienceHold):catalogue(f,admitted=ad,row_cap=1)


def test_decline_and_changed_fabric_callback(wire):
    old,f,ad,theory,left,right,spec,packet=sample()
    n=nominate(f,lambda _:json.dumps({'decline':'No useful new question'}),admitted=ad)
    assert verify_nomination(n,f,admitted=ad)=={'decline':'No useful new question'}
    q,new=qualify(n,left,right,spec,ad)
    with pytest.raises(ScienceHold,match='declined'):open_question(n,q,f,lambda _:json.dumps(packet),admitted=new)
    def mutate(raw):f.active=f.active[:-1];return json.dumps(spec)
    with pytest.raises(ScienceHold,match='changed during'):nominate(f,mutate,admitted=ad)
