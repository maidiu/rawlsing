from dataclasses import replace
from fractions import Fraction as F
import pytest
from mastra.families import match
from mastra.participation import Participation
from C35_TARGET_FAMILY import capture
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C73_RELATIONAL_POSITIONS import Claim
from C75_PARTICIPATION_BRIDGE import ParticipationIntent,prepare
from C80_COMMON_COHORT_CONTRAST import Query,Comparison,read
from test_C75_PARTICIPATION_BRIDGE import material,target


def problem(s,offers):
    j,ad=material();snap=capture(s)
    links=(Participation('common-work','worker',match(A='1'),'work profile'),
           Participation('home-A:care','worker',match(B='1'),'care profile'),
           Participation('home-B:care','worker',match(B='0'),'opposite care profile'))
    a=Claim('child','worker',(('home-A:care',),),'first care need')
    b=Claim('elder','worker',(('home-B:care',),),'second care need')
    i=ParticipationIntent(j,snap,(a,b),links,1,offers,((),),'one common bearer frame')
    ad=(*ad,snap,*links,a,b,i);p=prepare(s,i,admitted=ad)
    queries=(Query('child',('child',),1,(),'first course'),Query('elder',('elder',),1,(),'second course'),
             Query('joint',('child','elder'),2,(),'both claims'),Query('either',('child','elder'),1,(),'at least one'))
    c=Comparison(p,queries,'same common finite cohort law for every question')
    return c,(*ad,p,*(m for _,_,m in p.correspondence),*queries,c)


def test_paired_course_outcomes_are_not_independent_marginal_feasibilities():
    s,_=target();c,ad=problem(s,(('A',),('B',),('A','B')))
    r=read(s,c,admitted=ad)
    assert r.state=='COMPLETE_BOUNDED_COMMON_COHORT_SUPPORT'
    assert {w.outcomes for w in r.witnesses}=={(True,False,False,True),(False,True,False,True)}
    assert len(r.witnesses)==2 and r.material_checks==8
    assert r.contrasts[0].patterns==((False,True),(True,False))
    assert r.contrasts[0].grade=='DIRECTION_DEPENDS_ON_COHORT'
    assert r.packages==((('A','B'),),)
    q,qa=problem(s,(('A',),('B',)));u=read(s,q,admitted=qa)
    assert u.state=='COMPLETE_NO_SUFFICIENT_OFFER' and u.unresolved_pair is not None
    bounded=read(s,c,admitted=ad,table_budget=1);assert bounded.state=='UNSEARCHED_TABLE_BUDGET' and not bounded.contrasts
    opposed,_=target((F(0),));x,xa=problem(opposed,(('A','B'),));y=read(opposed,x,admitted=xa)
    assert {w.outcomes for w in y.witnesses}=={(False,True,False,True)} and y.packages==((),)
    with pytest.raises(DiscoveryHold):read(s,c,admitted=ad[:-2]+(c,))


def test_same_cohort_across_rival_constitutions_and_withdrawal():
    from test_C78_CONSTITUTIVE_HORIZON import joint
    s,_=target();j,ad=joint();snap=capture(s)
    links=(Participation('common-work','worker',match(A='1'),'work profile'),
           Participation('home-A:care','worker',match(B='1'),'care profile'))
    a=Claim('care','worker',(('home-A:care',),),'care need')
    i=ParticipationIntent(j,snap,(a,),links,1,(('A','B'),),((),('firm',)),'same finite cohort and material claim')
    ad=(*ad,snap,*links,a,i);p=prepare(s,i,admitted=ad)
    queries=(Query('base',('care',),1,(),'baseline'),Query('withdraw',('care',),1,('firm',),'firm withdrawal'))
    c=Comparison(p,queries,'one law across both modeled constitutions')
    ad=(*ad,p,*(m for _,_,m in p.correspondence),*queries,c)
    r=read(s,c,admitted=ad)
    assert len(r.labels)==4 and len(r.witnesses)==2
    assert {w.outcomes for w in r.witnesses}=={(False,False,False,False),(True,False,True,True)}
    assert r.packages==((('A','B'),),)
    assert read(s,c,admitted=ad,contrast_budget=1).state=='UNSEARCHED_CONTRAST_BUDGET'
