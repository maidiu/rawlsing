"""Exercise actual C105.read through C103/C101R on the C113 controlled roots."""
from dataclasses import replace
import pytest
from C80_COMMON_COHORT_CONTRAST import Query
from C104_JOINT_INQUIRY import Inquiry, Question, Receipt
from C105_CORRELATED_ACCESS import Relation, RelationHold, read
from test_C113_CONDITIONAL_READ_INTEGRATION import fixture


def test_empirical_institutional_relation_and_receipt_replay(fixture):
    study,base,ad,f=fixture
    c=base.base.comparison
    either=Query('either',('care','second'),1,(),'independent disjunctive demand')
    c=replace(c,queries=(*c.queries,either));base=replace(base,base=replace(base.base,comparison=c))
    qs=(Question('AB','empirical',('A','B'),'joint observation'),
        Question('care','access',(f.scope,'care'),'dated grant question'),
        Question('second','access',(f.scope,'second'),'dated grant question'))
    inquiry=Inquiry(base,qs,'joint inquiry')
    ad=(*ad,either,c,base.base,base,*qs,inquiry)
    unbound=read(study,inquiry,admitted=ad)
    assert unbound.state=='COMPLETE_BOUNDED_CORRELATED_INQUIRY'
    assert unbound.packages==(('AB','care','second'),)
    assert {key:(lo,hi) for _,key,lo,hi in unbound.query_bounds}=={
        'care':(False,True),'second':(False,True),'either':(False,True),'withdraw':(False,False)}
    # This is an independently admitted controlled relation, not a discovered
    # historical fact. Tie each law to permission of its feasible provider.
    rows=tuple(((l.offer_counts[2],),(dict(l.focus_counts)[('1','1')]==1,dict(l.focus_counts)[('1','1')]==0))
               for l in unbound.conditional.laws)
    r=Relation(inquiry,'provider-law',(('A','B'),),((f.scope,'care'),(f.scope,'second')),rows,
               'controlled complete relation','independent finite relation premise')
    with pytest.raises(RelationHold):read(study,inquiry,admitted=ad,relations=(r,))
    ad=(*ad,r);out=read(study,inquiry,admitted=ad,relations=(r,))
    assert len(out.cubes)==2 and set(out.packages)=={('AB',),('care',),('second',)}
    assert {key:(lo,hi) for _,key,lo,hi in out.query_bounds}=={
        'care':(False,True),'second':(False,True),'either':(True,True),'withdraw':(False,False)}
    denial=Receipt(inquiry,qs[1],False,'controlled evidence','exact denied access')
    revised=read(study,inquiry,admitted=(*ad,denial),relations=(r,),receipts=(denial,))
    assert len(revised.cubes)==1 and revised.packages==((),)
    assert {key:(lo,hi) for _,key,lo,hi in revised.query_bounds}=={
        'care':(False,False),'second':(True,True),'either':(True,True),'withdraw':(False,False)}
    assert f.unknown=={'care','second'} and revised.selected is None and revised.probability is None
    bad=Receipt(inquiry,qs[2],False,'controlled conflicting evidence','exact denied access')
    contrad=read(study,inquiry,admitted=(*ad,denial,bad),relations=(r,),receipts=(denial,bad))
    assert contrad.state=='INCONSISTENT_JOINT_RELATIONS_OR_RECEIPTS' and not contrad.cubes
    with pytest.raises(RelationHold):read(study,inquiry,admitted=ad,relations=(r,),receipts=(denial,))
    assert read(study,inquiry,admitted=ad,relations=(r,),join_budget=1).state=='UNSEARCHED_RELATIONAL_JOIN'
    assert read(study,inquiry,admitted=ad,relations=(r,),conditional_limits={'schedule_budget':1}).state=='UNSEARCHED_CONDITIONAL_SUPPORT'
