from fractions import Fraction as F
from itertools import combinations,product
from dataclasses import replace
import pytest
from C25_CONTRAST_PROFILE import Profile,Standard
from mastra.families import Basis,Bound,Event,match,Held
from mastra.field import Activity,Field,Record
from mastra.participation import Participation,Correspondence
from directional_material import couple
from symbolic_directional_material import symbolic_couple
from test_directional_material import setup


def signature(result):
    return {(c.scope,c.profile,c.reach.conclusion) for c in result.cases}


def test_symbolic_matches_complete_joint_projection():
    s,f,r,m,p=setup()
    complete=couple(s,f,r,m,p,('G','Y','L'),admitted=(r,))
    compact=symbolic_couple(s,f,r,m,p,('G','Y','L'),admitted=(r,))
    assert signature(complete)==signature(compact)
    assert compact.verified_witnesses==4 and s.calls==0
    with pytest.raises(Held,match='incomplete symbolic class search'):
        symbolic_couple(s,f,r,m,p,('G','Y','L'),admitted=(r,),profile_budget=1)
    wrong=replace(p,counts=((0,2,1),(1,1,1)))
    with pytest.raises(Held,match='changed directional margin'):
        symbolic_couple(s,f,r,m,wrong,('G','Y','L'),admitted=(r,))


class LargerStudy:
    calls=0
    domains=dict.fromkeys(('G','Y','L','Q'),(0,1))
    refs={k:'generated '+k for k in domains}
    meanings={k:'generated interpretation '+k for k in domains}
    basis=Basis('generated','period','raw','fixture',('four',4))
    def _roles(self,axes): assert axes and len(set(axes))==len(axes) and set(axes)<=self.domains.keys()
    def evidence(self):
        return self.basis,self.domains,tuple(Bound(self.basis,'pair',
            match(**dict(zip(k,v))),F(1,4),F(1,4))
            for k in combinations(('G','Y','L'),2) for v in product((0,1),repeat=2))+(Bound(self.basis,'Q margin',match(Q=1),F(1,2),F(1,2)),)


def test_symbolic_retains_mixed_feasibility_within_one_direction():
    s=LargerStudy()
    f=Field('jointQ','edition',1,{},tuple(Activity(k,0,(k,),'generated') for k in 'ab'))
    r=Record(f.scope,0,(('a',True),),'independent generated attendance')
    m=Correspondence(s.basis,f.scope,tuple((k,s.refs[k],s.meanings[k]) for k in s.domains),
       tuple(Participation(k,k,match(G=1,Y=1,L=1,Q=1),'explicit modeled link') for k in 'ab'),'fixture')
    p=Profile((('G',1),),1,((0,1,1),(1,1,1)),(),
       (Standard('balanced',((0,F(1,2)),(1,F(1,2)))),))
    with pytest.raises(Held,match='incomplete joint projection'):
        couple(s,f,r,m,p,('G','Y','L'),admitted=(r,),law_budget=2)
    complete=couple(s,f,r,m,p,('G','Y','L'),admitted=(r,))
    compact=symbolic_couple(s,f,r,m,p,('G','Y','L'),admitted=(r,))
    assert (complete.projected_laws,complete.executed_reach)==(12,24)
    assert signature(complete)==signature(compact)
    assert compact.verified_witnesses==5 and s.calls==0
    target={(c.profile,c.reach.conclusion) for c in compact.cases if len(c.prefix.occurred)==1}
    assert target=={((0,-1,1,0),'ALL_COHORTS'),((0,-1,1,0),'IMPOSSIBLE'),((0,1,-1,0),'IMPOSSIBLE')}
    print('exhaustive reach',complete.executed_reach,'symbolic witness reach',compact.verified_witnesses,'Hall schedules',compact.hall_schedules)
