from dataclasses import replace
from types import SimpleNamespace as S
import json
import pytest
from B167_DISCOVERY_STRUCTURAL_BRIDGE import Discovery,Binding,Selection,_bounded,_context,_select


def fixture():
    subject=('district','d3');ctx=(('region','"north"'),);at='2020'
    law=S(id='law',target='stock',conditions=(('authority','"guild"'),),values=(('4',2),),scope='scope')
    question=S(id='question',kind='TEST_LAW',evidence=('law',),predicate='stock',subject=S(kind='district',key='d3'),at=at,context=ctx)
    record=S(laws=(law,),questions=(question,),entity_kind='district',scope='scope',at=at,context_filter=ctx)
    bs=(Binding('authority','"guild"','control','authority condition','control observed','qualified meaning'),
        Binding('stock','4','stock reading','stock condition','stock observed','qualified meaning'))
    sel=Selection('law','question','4',at,ctx,bs,'qualified structural inquiry')
    q=S(operands=tuple(S(name=b.operand,lenses=(S(subject=question.subject,predicate=b.predicate,at=at,context=ctx),)) for b in bs))
    return record,sel,q,(*bs,sel)


def test_exact_nomination_binds_conditions_target_and_subject_without_observation_claim():
    record,sel,q,ad=fixture()
    law,question=_select(record,sel,q,ad,ValueError)
    assert law.target=='stock' and question.kind=='TEST_LAW'
    assert sel.target_value_json=='4'


def test_no_wrong_law_question_or_fabricated_target_value():
    record,sel,q,ad=fixture()
    for bad in (replace(sel,law='wrong'),replace(sel,question='wrong'),replace(sel,target_value_json='5')):
        with pytest.raises(ValueError):_select(record,bad,q,(*ad,bad),ValueError)
    record.questions[0].kind='RESOLVE_CONFLICT'
    with pytest.raises(ValueError,match='unrelated'):_select(record,sel,q,ad,ValueError)


def test_no_broad_context_time_or_subject_pooling():
    record,sel,q,ad=fixture();lens=q.operands[0].lenses[0]
    for k,v in (('at','2021'),('context',()),('subject',S(kind='district',key='different')),('predicate','other')):
        before=getattr(lens,k);setattr(lens,k,v)
        with pytest.raises(ValueError,match='mixed'):_select(record,sel,q,ad,ValueError)
        setattr(lens,k,before)
    bad=replace(sel,context=())
    with pytest.raises(ValueError,match='context'):_select(record,bad,q,(*ad,bad),ValueError)


def test_independent_binding_and_exact_census_required():
    record,sel,q,ad=fixture()
    for x in ad:
        with pytest.raises(ValueError):_select(record,sel,q,tuple(y for y in ad if y!=x),ValueError)
    bad=replace(sel,bindings=sel.bindings[:1])
    with pytest.raises(ValueError,match='census'):_select(record,bad,q,(*ad,bad),ValueError)


def test_budget_upper_bound_and_canonical_scope():
    d=Discovery('district',None,(),3,2,128,64,1000,100000)
    _bounded(d,set(range(20)),set(range(5)),ValueError)
    with pytest.raises(ValueError,match='budget'):_bounded(d,set(range(100)),set(range(40)),ValueError)
    canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'))
    assert _context((('a','1'),('b','"x"')),canonical,ValueError)=={'a':1,'b':'x'}
    for bad in ((('b','1'),('a','2')),(('a','1'),('a','2')),(('a',' 1'),)):
        with pytest.raises(ValueError):_context(bad,canonical,ValueError)
