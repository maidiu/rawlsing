from dataclasses import replace
import json
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import Bundle,Source,Entity,EvidenceFabric,observe
from B155_OBSERVATION_SCIENCE import Inquiry,RelationalInquiry,Lens,Operand,Relation,RelationPair,ScienceHold
from B156_OBSERVATION_CONTINUATION import start
from B161_OBSERVATION_TRANSFER import *
from test_B156_OBSERVATION_CONTINUATION import wire
from test_B155_OBSERVATION_SCIENCE import fixture
from test_B157_OBSERVATION_RELATIONS import related


def test_literal_translation_across_heterogeneous_contexts(wire):
    old,f,ad,p,rows=fixture();r=start(old,f,lambda _:json.dumps(p),admitted=ad);frames=((f,ad),)
    s=Source('other registry','7','archive://new','new-pin','independent curator');site=Entity('worksite','forge')
    l=Lens(s,site,'authorized-body',(),'1910','','RULED','qualified register meaning');m=Lens(s,site,'inventory',(),'1910','crates','MEASURED','qualified quantity')
    a=Operand('body','Recognized authority',(l,),True,'qualified body');b=Operand('balance','Recorded inventory',(m,),True,'qualified balance')
    q=Inquiry('Does the transferred conjecture hold here?',(a,b),'independent inquiry')
    new_bundle=Bundle('other records',s,(observe(l.predicate,site,'assembly',s,'x',at=l.at,mode=l.mode),observe(m.predicate,site,2,s,'y',at=m.at,unit=m.unit,mode=m.mode)))
    g=EvidenceFabric.empty().admit(new_bundle)
    om=(OperandCorrespondence('control','body','qualified semantic alignment'),OperandCorrespondence('stock','balance','qualified semantic alignment'))
    lm=(LiteralCorrespondence('control','"guild"','"assembly"','qualified institutional analogue'),LiteralCorrespondence('stock','4','2','explicit quantity correspondence'))
    t=Transfer(r.identity,q,om,lm,(),'test of contextual translation, not equivalence of societies');new=(s,l,m,a,b,q,new_bundle,*om,*lm,t)
    c=compare((r,),frames,q,g,t,admitted=new)
    assert c.rival_changes==(('capacity','CONFLICTED','SUPPORTED_ONLY'),('lack','CONFLICTED','COUNTERSUPPORTED_ONLY'))
    assert c.concept_changes==(('capacity','CONFLICTED','SUPPORTED_ONLY'),)
    assert json.loads(c.proposal)['concepts'][0]['expr']==['and',['eq','body','assembly'],['eq','balance',2]]
    assert all(row[0]==new_bundle.id for atom in json.loads(c.assessment)['atoms'] for rows in atom[3:] for row in rows)
    assert verify(c,(r,),frames,g,admitted=new)==c
    for x in (*om,*lm,t,new_bundle):
        with pytest.raises(ScienceHold):compare((r,),frames,q,g,t,admitted=tuple(y for y in new if y!=x))
    empty=compare((r,),frames,q,EvidenceFabric.empty(),t,admitted=new)
    assert empty.rival_changes[0][-1]=='UNRESOLVED'
    with pytest.raises(ScienceHold):verify(c,(r,),frames,EvidenceFabric.empty(),admitted=new)


def test_reversed_relation_correct_operator_and_independent_pair(wire):
    old,f,ad,p,b,item=related();r=start(old,f,lambda _:json.dumps(p),admitted=ad);frames=((f,ad),)
    left,right=old.relations[0].pairs[0].left,old.relations[0].pairs[0].right
    a=Operand('earlier','Earlier balance',(left,),True,'qualified');b2=Operand('later2','Later balance',(right,),True,'qualified')
    pair=RelationPair(right,left,'independent reversed comparison');rel=Relation('reversed','later2','earlier',(pair,),'INTEGER_ORDER','qualified reverse direction')
    q=RelationalInquiry('Same relation, reversed coordinates',(a,b2),'qualified',(rel,))
    om=(OperandCorrespondence('stock','earlier','qualified'),OperandCorrespondence('later','later2','qualified'))
    rm=RelationCorrespondence('change','reversed',True,'qualified reverse orientation')
    t=Transfer(r.identity,q,om,(),(rm,),'qualified');new=(*ad,a,b2,pair,rel,q,*om,rm,t)
    c=compare((r,),frames,q,f,t,admitted=new)
    assert json.loads(c.proposal)['concepts'][0]['expr']==['rel','reversed','gt']
    assert c.rival_changes[0]==('increase','SUPPORTED_ONLY','SUPPORTED_ONLY')
    wrong=replace(rm,reversed=False);bad=replace(t,relations=(wrong,))
    with pytest.raises(ScienceHold,match='endpoints'):compare((r,),frames,q,f,bad,admitted=(*new,wrong,bad))
    for x in (pair,rm,t):
        with pytest.raises(ScienceHold):compare((r,),frames,q,f,t,admitted=tuple(y for y in new if y!=x))


def test_missing_and_unused_correspondences_refused(wire):
    q,f,ad,p,rows=fixture();r=start(q,f,lambda _:json.dumps(p),admitted=ad);frames=((f,ad),)
    om=tuple(OperandCorrespondence(a.name,a.name,'qualified') for a in q.operands)
    lm=(LiteralCorrespondence('control','"guild"','"guild"','qualified'),LiteralCorrespondence('stock','4','4','qualified'))
    for literals in (lm[:1],(*lm,LiteralCorrespondence('stock','5','5','not used'))):
        t=Transfer(r.identity,q,om,literals,(),'qualified')
        with pytest.raises(ScienceHold):compare((r,),frames,q,f,t,admitted=(*ad,*om,*literals,t))
