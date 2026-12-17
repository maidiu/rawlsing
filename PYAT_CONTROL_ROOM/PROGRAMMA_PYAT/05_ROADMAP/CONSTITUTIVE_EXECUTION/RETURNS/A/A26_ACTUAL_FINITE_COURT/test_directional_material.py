from fractions import Fraction as F
from itertools import combinations,product
from dataclasses import replace
import pytest
from C25_CONTRAST_PROFILE import Profile,Standard
from mastra.families import Basis,Bound,match,Held
from mastra.field import Activity,Field,Record
from mastra.participation import Participation,Correspondence,reach
from directional_material import couple

class Study:
    calls=0
    domains=dict.fromkeys(('G','Y','L'),(0,1))
    refs={k:'generated '+k for k in domains}
    meanings={k:'generated interpretation '+k for k in domains}
    basis=Basis('generated','period','raw','fixture',('four',4))
    def _roles(self,axes):
        assert axes and len(set(axes))==len(axes) and set(axes)<=self.domains.keys()
    def evidence(self):
        return self.basis,self.domains,tuple(Bound(self.basis,'pair',
            match(**dict(zip(k,v))),F(1,4),F(1,4))
            for k in combinations(self.domains,2) for v in product((0,1),repeat=2))


def setup():
    s=Study()
    f=Field('joint','edition',1,{},tuple(Activity(k,0,(k,),'generated') for k in 'ab'))
    r=Record(f.scope,0,(('a',True),),'independent generated attendance')
    m=Correspondence(s.basis,f.scope,tuple((k,s.refs[k],s.meanings[k]) for k in s.domains),
       tuple(Participation(k,k,match(G=1,Y=1,L=1),'explicit modeled link') for k in 'ab'),'fixture')
    p=Profile((('G',1),),1,((0,1,1),(1,1,1)),(),
       (Standard('balanced',((0,F(1,2)),(1,F(1,2)))),))
    return s,f,r,m,p


def test_joint_direction_and_history_not_cartesian():
    s,f,r,m,p=setup()
    root=reach(s,f,m,{},minimum=0,record=r,admitted=(r,))
    assert root.conclusion=='DEPENDS_ON_COHORT'
    result=couple(s,f,r,m,p,('G','Y','L'),admitted=(r,))
    assert (result.projected_laws,result.historical_prefixes,result.executed_reach)==(2,2,4)
    expected={((0,1,-1,0),1,'IMPOSSIBLE'),((0,1,-1,0),2,'IMPOSSIBLE'),
              ((0,-1,1,0),1,'ALL_COHORTS'),((0,-1,1,0),2,'IMPOSSIBLE')}
    actual={(c.profile,len(c.prefix.occurred),c.reach.conclusion) for c in result.cases}
    assert actual==expected
    assert s.calls==0
    print('joint direction x dated practice x reach:',sorted(actual))


def test_budget_no_partial_result_and_changed_margin():
    s,f,r,m,p=setup()
    for kw in ({'law_budget':1},{'test_budget':3}):
        with pytest.raises(Held,match='incomplete joint projection'):
            couple(s,f,r,m,p,('G','Y','L'),admitted=(r,),**kw)
    wrong=replace(p,counts=((0,2,1),(1,1,1)))
    with pytest.raises(Held,match='changed directional margin'):
        couple(s,f,r,m,wrong,('G','Y','L'),admitted=(r,))
    with pytest.raises(Held):
        couple(s,f,r,m,p,('G','Y','L'),admitted=())
