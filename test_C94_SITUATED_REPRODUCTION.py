from dataclasses import replace
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C93_SITUATED_OPPORTUNITIES import prepare as opportunities,receive as root_receive,dependencies as root_dependencies
from C94_SITUATED_REPRODUCTION import Stage,Continuity,Need,Search,prepare,receive,dependencies
from C73_RELATIONAL_POSITIONS import read
from test_C93_SITUATED_OPPORTUNITIES import fixture as root_fixture


def fixture(other_available=None):
    s,ad=root_fixture(other_available)
    p=opportunities(s,admitted=ad);ad=(*ad,*root_dependencies(p))
    root=root_receive(p,admitted=ad,warrant='independent situated root');ad=(*ad,root)
    work=Stage((('labor','worker'),),6,6,'modeled work realization')
    care_worker=Stage((('assist','worker'),),7,7,'modeled worker care realization')
    care_beneficiary=Stage((('assist','beneficiary'),),7,7,'modeled care realization')
    same=Continuity(0,1,'worker','worker',True,'one continuing worker')
    worker=Need('work-and-care','worker',(work,care_worker),(same,),'independent worker reproduction')
    child=Need('child-care','child',(care_beneficiary,),(),'independent child need')
    elder=Need('elder-care','elder',(care_beneficiary,),(),'independent elder need')
    absent=Need('unserved-care','absent',(care_beneficiary,),(),'independent need with no bounded course')
    s=Search(root,(worker,child,elder,absent),'complete bounded modeled need correspondence')
    return s,(*ad,work,care_worker,care_beneficiary,same,worker,child,elder,absent,s)


def test_reproductive_course_and_conflict_derivation():
    s,ad=fixture();p=prepare(s,admitted=ad)
    assert p.state=='COMPLETE_BOUNDED_REPRODUCTIVE_COURSES' and p.absent==('unserved-care',)
    assert tuple(len(c.alternatives) for c in p.claims)==(2,1,2,0)
    assert all(len(path)==2 for path in p.claims[0].alternatives)
    full=(*ad,*dependencies(p));i=receive(p,admitted=full,withdrawals=((),('company',)),warrant='independent withdrawal inquiry');full=(*full,i)
    out=read(i,admitted=full);case,=out.cases;base,withdrawn=case.coalitions
    assert base.capacity==(2,2) and base.blocked_claims==('unserved-care',)
    assert ('child-care','elder-care') in base.minimal_conflicts
    assert base.positions[-1].state=='BLOCKED_IN_MODEL' and not base.positions[-1].routes
    assert withdrawn.capacity==(0,0)
    with pytest.raises(DiscoveryHold):read(i,admitted=tuple(x for x in full if x!=s.needs[0].continuity[0]))
    bad=replace(i,claims=i.claims[:-1]);
    with pytest.raises(DiscoveryHold,match='changed situated reproductive'):read(bad,admitted=(*full,bad))
    assert prepare(s,admitted=ad,node_budget=1).state=='UNSEARCHED'
    assert not prepare(s,admitted=ad,course_budget=1).claims


def test_absent_course_not_silently_discarded_or_authorized():
    s,ad=fixture();s=replace(s,needs=s.needs[-1:]);ad=(*ad,s);p=prepare(s,admitted=ad);full=(*ad,*dependencies(p))
    i=receive(p,admitted=full,withdrawals=((),),warrant='independent all-absent inquiry');full=(*full,i)
    row=read(i,admitted=full).cases[0].coalitions[0]
    assert row.capacity==(0,0) and row.blocked_claims==('unserved-care',)
    bare=replace(i,derivation=None)
    with pytest.raises(DiscoveryHold,match='invalid reproductive claim'):read(bare,admitted=(*full,bare))
    n=replace(s.needs[0],stages=(replace(s.needs[0].stages[0],alternatives=(('assist','unknown'),)),));bad=replace(s,needs=(n,))
    with pytest.raises(DiscoveryHold,match='invalid situated realization'):prepare(bad,admitted=(*ad,n,*n.stages,bad))


def test_actual_horizon_receives_derived_nonempty_claims():
    import z3 as z
    from mastra.field import Record
    from C78_CONSTITUTIVE_HORIZON import Office,Inquiry,prepare as horizon_prepare,read as horizon_read
    if not hasattr(z,'substitute'):
        from C31_HORIZON_TEST_BRIDGE import install
        install()
    s,ad=fixture(True);s=replace(s,needs=s.needs[1:3]);ad=(*ad,s)
    p=prepare(s,admitted=ad);ad=(*ad,*dependencies(p));h=horizon_prepare(s.root,admitted=ad);ad=(*ad,h)
    records=tuple(Record(x.scope,4,(),'independently warranted cut') for x in h.scenarios)
    offices=tuple(Office(k,'office','explicit jurisdiction') for k,_ in h.jurisdiction)
    q=Inquiry(h,records,offices,(),p.claims,((),),'independently warranted modeled local policies',p)
    full=(*ad,*records,*offices,q)
    assert horizon_read(q,admitted=full).prospects[0][1].security.guaranteed_same==1
    with pytest.raises(DiscoveryHold):horizon_read(q,admitted=tuple(x for x in full if x!=s.needs[0]))


def test_repeated_care_provider_continuity_changes_the_course_inventory():
    from C93_SITUATED_OPPORTUNITIES import Window,RoleMenu,Constraint
    s,ad=root_fixture(True);windows=(*s.windows,Window('assist',8,None,False,'second care occasion'))
    menus=(*s.menus,*(replace(m,tick=8) for m in s.menus if m.template=='assist'))
    c=Constraint('assist',8,('worker','beneficiary'),(('worker','child'),('other','child')),'second dated provider options')
    s=replace(s,windows=windows,menus=menus,constraints=(*s.constraints,c));ad=(*ad,*windows,*menus,c,s)
    p=opportunities(s,admitted=ad);ad=(*ad,*root_dependencies(p));root=root_receive(p,admitted=ad,warrant='explicit two-date care world');ad=(*ad,root)
    stages=tuple(Stage((('assist','beneficiary'),),t,t,'independent dated care') for t in (7,8))
    same=Continuity(0,1,'worker','worker',True,'same provider required');different=replace(same,same=False,warrant='different provider required')
    needs=tuple(Need(k,'child',stages,(c,),'independently modeled care need') for k,c in (('same',same),('different',different)))
    search=Search(root,needs,'bounded comparison of distinct need correspondences');ad=(*ad,*stages,same,different,*needs,search)
    p2=prepare(search,admitted=ad);a,b=p2.claims
    assert len(a.alternatives)==len(b.alternatives)==1 and a.alternatives!=b.alternatives
    assert a.alternatives[0][0]==b.alternatives[0][0]
    assert a.alternatives[0][1]!=b.alternatives[0][1]
