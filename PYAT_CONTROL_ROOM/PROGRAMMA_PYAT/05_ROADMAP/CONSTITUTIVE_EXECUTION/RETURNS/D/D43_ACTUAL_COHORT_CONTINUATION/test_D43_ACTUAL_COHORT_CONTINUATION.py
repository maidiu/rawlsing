"""Actual retained common-cohort consequence inquiry before/after source acquisition.
Generated independently issued test evidence only; no original or actor authority.
"""
from dataclasses import replace
import pytest
from B08_ECONOMY_FIXTURE import acquire,issue_followup
from mastra.test_cycle import study
from mastra.families import Held,match
from mastra.participation import Participation
from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
from rawlsing_next.pre553_empirical_objects import canonical_json
from C35_TARGET_FAMILY import capture
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C73_RELATIONAL_POSITIONS import Claim
from C75_PARTICIPATION_BRIDGE import ParticipationIntent,prepare
from C80_COMMON_COHORT_CONTRAST import Query,Comparison,read
from test_C75_PARTICIPATION_BRIDGE import material
from test_actual_retained_compound import reopen


def native_problem(s):
    j,ad=material();snap=capture(s);one,zero=map(canonical_json,('1','0'))
    links=(Participation('common-work','worker',match(Y=one),'generated explicit work-profile correspondence'),
           Participation('home-A:care','worker',match(P=one),'generated explicit care-profile correspondence'),
           Participation('home-B:care','worker',match(P=zero),'generated explicit opposite-care correspondence'))
    a=Claim('child','worker',(('home-A:care',),),'modeled independent reproductive need')
    b=Claim('elder','worker',(('home-B:care',),),'modeled independent reproductive need')
    i=ParticipationIntent(j,snap,(a,b),links,1,(('Y',),('P',),('Y','P')),((),),'one qualified generated retained frame, not person selection')
    ad=(*ad,snap,*links,a,b,i);p=prepare(s,i,admitted=ad)
    queries=(Query('child',('child',),1,(),'first course'),Query('elder',('elder',),1,(),'second course'),
             Query('joint',('child','elder'),2,(),'both claims'),Query('either',('child','elder'),1,(),'at least one'))
    q=Comparison(p,queries,'one finite source frame; hypothetical comparative possibility')
    return q,(*ad,p,*(m for _,_,m in p.correspondence),*queries,q)

@pytest.mark.parametrize('mode,expected',[('ALIGNED',(True,False,False,True)),('OPPOSED',(False,True,False,True))])
def test_actual_cold_cohort_acquisition_consequence(tmp_path,mode,expected):
    e=acquire(tmp_path,mode);s=study(e);s.learn('XWYZ');s.learn('XWPQ')
    before,ad=native_problem(s);r=read(s,before,admitted=ad)
    assert r.state=='COMPLETE_BOUNDED_COMMON_COHORT_SUPPORT'
    assert {w.outcomes for w in r.witnesses}=={(True,False,False,True),(False,True,False,True),(True,True,False,True)}
    assert r.packages==((('Y','P'),),) and s.calls==0
    # Explicit separate test-only source job, not a fabricated constraint.
    trail,_=s.explore(issuer=lambda axes:issue_followup(e,targets=axes)[0],budget=1)
    assert len(trail)==1 and s.calls==1 and trail[0][0].axes==tuple('XWYP')
    with pytest.raises((Held,DiscoveryHold)):read(s,before,admitted=ad)
    e['path'].unlink();assert not e['path'].exists()
    after,ad2=native_problem(s);z=read(s,after,admitted=ad2)
    assert z.state=='COMPLETE_BOUNDED_COMMON_COHORT_SUPPORT' and {w.outcomes for w in z.witnesses}=={expected}
    assert z.packages==((),) and len(z.witnesses)==1
    # Fresh product objects, same externally pinned expected snapshot.
    s.cold=reopen(s.cold,e['receipt']);s.acquired[:]=[reopen(p,e['receipt']) for p in s.acquired]
    cold=read(s,after,admitted=ad2);assert cold==z and s.calls==1
    print('COHORT',mode,'before',len(r.witnesses),'after',len(z.witnesses),'outcomes',expected,'calls',s.calls,flush=True)
    resolver=s.acquired[0]._resolver;resolver.record=replace(resolver.record,currentness='REVOKED')
    with pytest.raises((Held,DiscoveryHold,WorkloadAdmissionError)):read(s,after,admitted=ad2)
