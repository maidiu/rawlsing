"""Actual owner functions: distinguish forall law exists policy from its converse."""
from dataclasses import replace
from fractions import Fraction as F
import pytest
from mastra.field import Field,Activity
from mastra.families import Basis,Bound,Event,match,Held
from mastra.participation import Correspondence,Participation
from C32_PARTITIONED_PARTICIPATION import Pool,Partition,reach
from test_C30_JOINED_READER import Study
from test_C31_HORIZON_PARTICIPATION import fixture as historical_fixture,evaluate as historical_read
from test_C33_HORIZON_BLOCKS import fixture as blocks_fixture,evaluate as blocks_read


def static(*,both=False,known=None):
    class Unknown(Study):
        basis=Basis('workers','period','raw','workers',('one worker',1))
        def evidence(self):
            bounds=() if known is None else (Bound(self.basis,'exact known margin',match(A=1),known,known),)
            return self.basis,{'A':(0,1)},bounds
    class Other(Study):
        basis=Basis('carers','period','raw','carers',('one carer',1))
        def evidence(self):
            return self.basis,{'B':(0,1)},(Bound(self.basis,'measured',match(B=1),F(1),F(1)),)
    a,b=Unknown(),Other()
    f=Field('joint','one',1,{'hour':2},(
        Activity('a',1,('p',),'a',uses={'hour':1},excludes=('b',)),
        Activity('b',1,('p',),'b',uses={'hour':1}),
        Activity('care',1,('q',),'care',uses={'hour':1}),))
    def model(s,axis,links):
        return Correspondence(s.basis,f.scope,((axis,s.refs[axis],s.meanings[axis]),),links,'model')
    ev=Event(('A',),frozenset({(0,),(1,)})) if both else match(A=1)
    m=model(a,'A',(Participation('a','p',ev,'first'),Participation('b','p',match(A=0),'second')))
    n=model(b,'B',(Participation('care','q',match(B=1),'care'),))
    p=Partition(f.scope,(Pool('w',m),Pool('c',n)),'disjoint hypothetical cohorts','product laws')
    return {'w':a,'c':b},f,p,(p,m,n)


def static_read(s,f,p,ad,**kw):
    return reach(s,f,p,{'job':(('a',),('b',)),'care':(('care',),)},minimum=2,
                 admitted=ad,offers=(('w','A'),),**kw)


def test_every_law_can_staff_a_policy_but_no_one_policy_is_secure():
    s,f,p,ad=static()
    r=static_read(s,f,p,ad,robust_budget=8)
    assert r.conclusion=='ALL_COHORTS' and r.robust.conclusion=='NO_ONE_POLICY'
    assert len(r.robust.counterlaws)==2 and r.robust.policy is None
    assert {t.get(('w',(1,)),0) for t in r.robust.counterlaws}=={0,1}
    assert static_read(s,f,p,ad).robust is None
    with pytest.raises(Held,match='invalid block law budget'):
        static_read(s,f,p,ad,robust_budget=-1)


def test_policy_witness_is_universal_only_for_schedule_not_assignment():
    s,f,p,ad=static(both=True)
    r=static_read(s,f,p,ad,robust_budget=8)
    assert r.conclusion=='ALL_COHORTS' and r.robust.conclusion=='ONE_POLICY_ALL_COHORTS'
    assert set(r.robust.policy[1])=={'a','care'}
    # The same schedule can use either of two profiles, so its returned seed
    # assignment is just one example; not a selected individual or assignment.
    assert r.robust.policy[2]['p'] in (('w',(0,)),('w',(1,)))
    s,f,p,ad=static(known=F(0))
    r=static_read(s,f,p,ad,robust_budget=8)
    assert r.robust.conclusion=='ONE_POLICY_ALL_COHORTS' and set(r.robust.policy[1])=={'b','care'}


def test_historical_policy_and_independent_notice_still_control_robustness():
    s,a,p,g=historical_fixture(overlap=F(1,2))
    r=historical_read(s,a,p,g,robust_budget=8)
    assert r.robust.conclusion=='ONE_POLICY_ALL_COHORTS'
    instructions={i.key:i for i in r.robust.policy.instructions}
    assert instructions['a'].decide({0:'A'}) and instructions['b'].decide({0:'B'})
    s,a,p,g=historical_fixture(news=3,overlap=F(1,2))
    r=historical_read(s,a,p,g,robust_budget=8)
    assert r.robust.conclusion=='NO_ONE_POLICY' and r.material.guaranteed_same==0
    s,f,p,g=blocks_fixture(overlap=F(1,2))
    r=blocks_read(s,f,p,g,robust_budget=8)
    assert r.empirical.robust.conclusion=='ONE_POLICY_ALL_COHORTS'



def test_real_horizon_no_single_policy_under_unknown_law_even_without_regime_uncertainty():
    class Complement(Study):
        basis=Basis('one target','period','raw','one hypothetical member',('one member',1))
        def evidence(self):
            e=Event(('A','B'),frozenset({(0,1),(1,0)}))
            return self.basis,dict.fromkeys('AB',(0,1)),(Bound(self.basis,'exclusive profile',e,F(1),F(1)),)
    s,a,p,g=historical_fixture(news=None,study=Complement(),regime_switch=False)
    r=historical_read(s,a,p,g,robust_budget=8)
    assert r.material.guaranteed_same==1 and r.conclusion=='ALL_COHORTS'
    assert r.robust.conclusion=='NO_ONE_POLICY' and r.robust.policy is None
    assert {tuple(t) for t in r.robust.counterlaws}=={((0,1),),((1,0),)}
