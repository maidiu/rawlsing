from dataclasses import replace
from itertools import product
import pytest
from C67_MATERIAL_DISCOVERY import discover, Opportunity, Schedule, DiscoveryHold
from C68_CONSTITUTIVE_INQUIRY import Access, Demand, ConsequenceScope, questions, _phase_band, _disjoint
from test_C67_MATERIAL_DISCOVERY import setup


def fixture():
    p,row,ad=setup()
    solo=replace(row,key='solo',tick=2,occurrences=(('care',1),),after_debit=None,closing=None)
    q=discover(p,(row,solo),admitted=(*ad,solo))
    a=Opportunity('work-5','work',5,('worker','firm'),('firm',),'admitted opportunity')
    b=Opportunity('care-6','care',6,('worker','child'),(),'admitted household opportunity')
    s=Schedule(p,'prospective',(('care-hours',0),),(a,b),'shared account')
    d=Demand('care',('care-6',),((),('firm',)),'modeled household demand')
    scope=ConsequenceScope(s,(d,),'material reproduction and control inquiry')
    access=Access(solo,('after_debit','closing'),'separate warranted ledger access')
    return q,scope,access,(*ad,solo,q,a,b,s,d,scope,access)


def test_consequential_inquiry_derives_joint_measurement():
    pytest.importorskip('z3'); pytest.importorskip('mastra.field')
    q,s,a,ad=fixture()
    plan=questions(q,s,(a,),admitted=ad)
    assert plan.state=='SUFFICIENT_WINDOW_LOCAL_PACKAGES'
    assert plan.packages==((('solo','after_debit'),('solo','closing')),)
    assert len(plan.material.cases)==9 and len({c.signature for c in plan.material.cases})>=3
    for k in a.phases:
        one=replace(a,phases=(k,))
        held=questions(q,s,(one,),admitted=(*ad,one))
        assert held.state=='UNSEPARATED_BY_WINDOW_LOCAL_OFFERS'
        i,j=held.unresolved_pair
        assert held.material.cases[i].signature!=held.material.cases[j].signature
    assert questions(q,s,(a,),admitted=ad,pair_budget=1).state=='UNSEARCHED'
    with pytest.raises(DiscoveryHold): questions(q,s,(a,),admitted=ad[:-1])


def test_joint_band_support_matches_exhaustive_phase_projection():
    q,s,a,ad=fixture(); row=replace(a.ledger,external_debit=(0,1),external_credit=(0,2))
    def answers(recipes):
        u=sum(r.uses for r in recipes if r.practice=='care')
        y=sum(r.yields for r in recipes if r.practice=='care')
        return {(4-u-d,4-u-d+y+c) for d,c in product(range(2),range(3)) if 4-u-d>=0}
    for x,y in product(q.alternatives,repeat=2):
        for phases in (('after_debit',),('closing',),('after_debit','closing')):
            indices=tuple(('after_debit','closing').index(p) for p in phases)
            X={tuple(t[i] for i in indices) for t in answers(x)}
            Y={tuple(t[i] for i in indices) for t in answers(y)}
            assert _disjoint(_phase_band(row,x),_phase_band(row,y),row,phases)==X.isdisjoint(Y)
