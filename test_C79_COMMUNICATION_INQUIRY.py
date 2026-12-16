from dataclasses import replace
import pytest
import z3 as z
from mastra.field import Record
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C73_RELATIONAL_POSITIONS import Claim
from C78_CONSTITUTIVE_HORIZON import Office,News,Inquiry,prepare
from C79_COMMUNICATION_INQUIRY import Menu,search
from test_C78_CONSTITUTIVE_HORIZON import joint


def test_minimal_actual_information_packages_and_unknown_budget():
    if not hasattr(z,'substitute'):
        from C31_HORIZON_TEST_BRIDGE import install
        install()
    j,ad=joint();p=prepare(j,admitted=ad)
    records=tuple(Record(s.scope,4,(),'independent cutoff') for s in p.scenarios)
    offices=tuple(Office(k,'office' if ':filing:' in k else 'worker','explicit jurisdiction') for k,_ in p.jurisdiction)
    claim=Claim('care','worker',(('home-A:care',),),'reproductive need')
    base=Inquiry(p,records,offices,(),(claim,),((),),'conditional local policy');ad=(*ad,p,*records,*offices,claim,base)
    timely=News('timely',5,'office',tuple((s.scope,v) for s,v in zip(p.scenarios,('firm','union'))),(),'independently available truthful notice')
    late=replace(timely,key='late',at=6);wrong=replace(timely,key='wrong',audience='worker')
    m=Menu(base,(timely,late,wrong),'all these subsets are permitted optional communication inquiries');full=(*ad,timely,late,wrong,m)
    q=search(m,admitted=full)
    assert q.state=='SUFFICIENT_PACKAGES' and q.unfinished is None
    assert tuple(k for k,_ in q.sufficient)==(('timely',),)
    assert tuple(k for k,_ in q.insufficient)==(('late','wrong'),)
    assert q.sufficient[0][1].prospects[0][1].instructions
    u=search(m,admitted=full,inquiry_budget=1);assert u.state=='UNSEARCHED' and u.unfinished is not None
    bad=replace(m,offers=(late,wrong));b=search(bad,admitted=(*full,bad))
    assert b.state=='NO_OFFERED_SUFFICIENT_PACKAGE'
    with pytest.raises(DiscoveryHold):search(m,admitted=tuple(x for x in full if x!=timely))
