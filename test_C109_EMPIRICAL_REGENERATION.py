from dataclasses import dataclass, replace
from types import SimpleNamespace as N
from itertools import combinations
import pytest
from C109_EMPIRICAL_REGENERATION import EmpiricalHold, _addition, _audit, _cube_audit


@dataclass(frozen=True)
class Bound:
    basis: object
    source: str


def test_additive_evidence_preserves_multiplicity_frame_and_meaning():
    basis=N(frame=('common',2)); a=Bound(basis,'A'); b=Bound(basis,'AB')
    old=N(basis=basis,axes=('source meanings',),bounds=(a,a))
    new=N(basis=basis,axes=old.axes,bounds=(b,a,a))
    assert _addition(old,new)==(b,)
    for wrong in (N(**{**vars(new),'bounds':(a,b)}),old,N(**{**vars(new),'axes':('new meaning',)}),
                  N(**{**vars(new),'basis':N(frame=('different',2))}),N(**{**vars(new),'bounds':(a,a,Bound(basis,''))})):
        with pytest.raises(EmpiricalHold):_addition(old,wrong)


def fixture():
    scope=('world',); s=('work',); t=('care',)
    def out(schedule,unknown):return N(schedules=(schedule,),attained=('claim',),gross=(('stock',1,0),),burdens=(('worker',1),),controllers=(),unresolved=unknown)
    case=N(scope=scope,withdrawn=(),outcomes=(out(s,()),out(t,('care',))))
    def law(j):return N(focus_counts=((('0',),j),(('1',),3-j)),offer_counts=(),schedules=((s,) if j>0 else (), (t,) if j<3 else ()))
    return N(material=N(cases=(case,)),laws=tuple(law(j) for j in range(4)),views=((scope,('hypothetical',),('care',)),))


def test_every_nonempty_empirical_law_subset_conserves_exact_support():
    before=fixture()
    for n in range(1,5):
        for subset in combinations(before.laws,n):
            after=N(**{**vars(before),'laws':tuple(reversed(subset))})
            assert _audit(before,after)[:3]==(2,4,n)
    bad=N(**{**vars(before.laws[0]),'schedules':((('work',),),(('care',),))})
    for wrong in (N(**{**vars(before),'laws':(bad,)}), N(**{**vars(before),'laws':()}),N(**{**vars(before),'views':()})):
        with pytest.raises(EmpiricalHold):_audit(before,wrong)
    case=before.material.cases[0];out=case.outcomes[0];bad=N(**{**vars(out),'burdens':(('worker',2),)})
    altered=N(**{**vars(case),'outcomes':(bad,case.outcomes[1])})
    with pytest.raises(EmpiricalHold):_audit(before,N(**{**vars(before),'material':N(cases=(altered,))}))


def test_receipt_conditioned_cubes_contract_exactly_not_by_law_index():
    old=fixture();new=N(**{**vars(old),'laws':(old.laws[3],old.laws[1])})
    before=N(conditional=old,cubes=((0,(('care',True),)),(1,(('care',False),)),(3,())))
    after=N(conditional=new,cubes=((0,()),(1,(('care',False),))))
    _cube_audit(before,after)
    for cubes in ((),((0,()),),((0,()),(1,(('care',True),))),((0,()),(1,(('care',False),)),(1,()))):
        with pytest.raises(EmpiricalHold):_cube_audit(before,N(conditional=new,cubes=cubes))
    _cube_audit(N(conditional=old,cubes=((0,()),)),N(conditional=new,cubes=()))


def test_composed_additive_empirical_revision_and_receipt_readmission():
    from fractions import Fraction as F
    from C35_TARGET_FAMILY import capture
    from C94_SITUATED_REPRODUCTION import receive
    from C80_COMMON_COHORT_CONTRAST import Query, Comparison
    from C102_COHORT_DISTRIBUTION import Request as Distribution
    from C103_CONDITIONAL_COHORT import Request as Conditional
    from C104_JOINT_INQUIRY import Inquiry, Question, Receipt
    from C109_EMPIRICAL_REGENERATION import Plan, advance
    from test_C75_PARTICIPATION_BRIDGE import target
    from test_C100_INTERINSTITUTIONAL_PARTICIPATION import run
    old,_=target();new,_=target((F(0),));_,p,ad=run(old,True)
    pos=receive(p.intent.derivation.search.courses,admitted=ad,withdrawals=p.intent.withdrawals,warrant='material inquiry')
    qs=tuple(Query(k,('work-care',),1,w,'same cohort question') for k,w in (('base',()),('withdrawn',('company',))))
    comp=Comparison(p,qs,'one common law');base=Conditional(Distribution(comp,pos,'material support'),'fixed constitution')
    questions=tuple(Question(k,'empirical',axes,'independent offered count') for k,axes in zip(('A','B','AB'),p.intent.offers))
    inquiry=Inquiry(base,questions,'bounded inquiry')
    receipt=Receipt(inquiry,questions[0],((('0',),1),(('1',),1)),'independent count','exact marginal')
    snap=capture(new);plan=Plan(inquiry,snap,(receipt,),'independently warranted additive evidence')
    ad=(*ad,pos,*qs,comp,base.base,base,*questions,inquiry,receipt,snap,plan)
    stages=[]
    for _ in range(10):
        step=advance(old,new,plan,admitted=ad)
        if not step.pending:break
        assert step.state not in stages and all(x not in ad for x in step.pending)
        stages.append(step.state);ad=(*ad,*step.pending)
    assert step.state=='COMPLETE_BOUNDED_CORRELATED_INQUIRY'
    assert step.audit[1:3]==(2,1) and step.result.packages==((),)
    assert step.inquiry.base.base.position==pos
    assert step.carried==((receipt,replace(receipt,inquiry=step.inquiry)),)
    assert step.result.selected is None and step.result.probability is None
    with pytest.raises(EmpiricalHold):advance(old,new,plan,admitted=tuple(x for x in ad if x!=receipt))
