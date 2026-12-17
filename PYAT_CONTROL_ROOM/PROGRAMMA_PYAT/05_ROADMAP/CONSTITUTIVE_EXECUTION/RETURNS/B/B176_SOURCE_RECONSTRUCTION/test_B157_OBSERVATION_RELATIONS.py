from dataclasses import replace
import json
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import Bundle,Source,observe
from B155_OBSERVATION_SCIENCE import (Lens,Operand,RelationalInquiry,RelationPair,Relation,ScienceHold,assess)
from B156_OBSERVATION_CONTINUATION import start,advance,Change,replay_chain
from test_B155_OBSERVATION_SCIENCE import fixture
from test_B156_OBSERVATION_CONTINUATION import wire


def related():
    q,f,ad,p,rows=fixture();old=q.operands[1];l=old.lenses[0]
    source=Source('separate ledger','4','ledger://later','pin4','independent custodian')
    later=replace(l,source=source,at='1843',warrant='separately qualified later balance')
    other=replace(later,at='1844',warrant='distinct, unpaired period')
    operand=Operand('later','Recorded later stock alternatives',(later,other),True,'qualified separate stock amounts')
    pair=RelationPair(l,later,'independent time and material quantity correspondence')
    rel=Relation('change','stock','later',(pair,),'INTEGER_ORDER','gross balances in the same independently aligned scale')
    q=RelationalInquiry('Did the recorded stock increase?',(*q.operands,operand),'qualified comparative inquiry',(rel,))
    def item(lens,value,locator,status='ASSERTED'):
        return observe(lens.predicate,lens.subject,value,lens.source,locator,context={'season':'winter'},at=lens.at,unit=lens.unit,mode=lens.mode,status=status)
    b=Bundle('later',source,(item(later,6,'p4'),item(other,1,'p5')))
    f=f.admit(b);ad=(*ad,source,later,other,operand,pair,rel,q,b)
    p=dict(reason='Expansion versus contraction',concepts=[dict(name='expansion',meaning='Later paired recorded stock exceeds earlier stock',expr=['rel','change','lt'])],rivals=[dict(name='increase',account='Expansion',claims=[['concept','expansion']]),dict(name='no-increase',account='Not expansion',claims=[['not',['concept','expansion']]])])
    return q,f,ad,p,b,item


def test_pair_qualification_not_operand_cartesian_pooling():
    q,f,ad,p,b,item=related();r=assess(q,f,p,admitted=ad)
    assert r['rivals'][0][1]=='SUPPORTED_ONLY'
    n,op,status,yes,no,pos,neg=r['relation_assessment'][0]
    assert (n,op,status,yes,no)==('change','lt','SUPPORTED_ONLY',1,0)
    assert pos[2][0]==b.id and neg is None
    assert r['relation_pair_visits']==1
    assert r['relation_grade'].startswith('PAIRED_ASSERTION_ALTERNATIVES')


def test_conflicting_pairs_missing_and_denial_remain_distinct():
    q,f,ad,p,b,item=related();l=q.relations[0].pairs[0].right
    other=Bundle('conflict',l.source,(item(l,2,'p6'),))
    r=assess(q,f.admit(other),p,admitted=(*ad,other))
    assert r['rivals'][0][1]=='CONFLICTED' and r['relation_assessment'][0][3:5]==(1,1)
    denied=Bundle('denial',l.source,(item(l,2,'p7','DENIED'),))
    missing=f.revoke(b.id).admit(denied)
    assert assess(q,missing,p,admitted=(*ad,denied))['rivals'][0][1]=='UNRESOLVED'
    with pytest.raises(ScienceHold,match='unsearched'):assess(q,f.admit(other),p,admitted=(*ad,other),pair_cap=1)


def test_explicit_pair_and_relation_admission_and_scale_required():
    q,f,ad,p,b,item=related();r=q.relations[0];pair=r.pairs[0]
    for x in (q,r,pair):
        with pytest.raises(ScienceHold):assess(q,f,p,admitted=tuple(y for y in ad if y!=x))
    invalid=replace(pair,right=replace(pair.right,unit='minutes'));r2=replace(r,pairs=(invalid,));q2=replace(q,relations=(r2,))
    with pytest.raises(ScienceHold):assess(q2,f,p,admitted=(*ad,invalid,r2,q2))
    p['concepts'][0]['expr']=['rel','invented','lt']
    with pytest.raises(ScienceHold):assess(q,f,p,admitted=ad)


def test_numeric_grammar_not_boolean_or_categorical_coercion():
    q,f,ad,p,b,item=related();l=q.relations[0].pairs[0].right
    bad=Bundle('bad type',l.source,(item(l,True,'p8'),))
    with pytest.raises(ScienceHold,match='noninteger'):assess(q,f.admit(bad),p,admitted=(*ad,bad))
    r=replace(q.relations[0],kind='CANONICAL_EQUALITY');q2=replace(q,relations=(r,))
    with pytest.raises(ScienceHold):assess(q2,f,p,admitted=(*ad,r,q2))
    p['concepts'][0]['expr']=['rel','change','ne']
    assert assess(q2,f,p,admitted=(*ad,r,q2))['rivals'][0][1]=='SUPPORTED_ONLY'


def test_continuing_model_relation_revision_on_independent_evidence(wire):
    q,f,ad,p,b,item=related();calls=[]
    def model(raw):calls.append(json.loads(raw));return json.dumps(p)
    root=start(q,f,model,admitted=ad)
    assert calls[0]['grammar']['relation'][0]=='rel' and 'change' in calls[0]['relations']
    l=q.relations[0].pairs[0].right;other=Bundle('later correction',l.source,(item(l,2,'p6'),))
    after=f.supersede(b.id,other);change=Change(f.snapshot_digest,after.snapshot_digest,'SUPERSEDE',b.id,other,'qualified source correction')
    new=(*ad,other,change);r=advance((root,),((f,ad),),after,change,admitted=new)
    assert len(calls)==1 and r.proposal==root.proposal
    assert json.loads(r.assessment)['rivals'][0][1]=='COUNTERSUPPORTED_ONLY'
    assert replay_chain((root,r),((f,ad),(after,new)))==r
