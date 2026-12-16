"""Actual explicit discrimination -> independent acquisition -> changed consequence."""
from dataclasses import replace
import pytest
from B08_ECONOMY_FIXTURE import acquire,issue_followup
from mastra.test_cycle import study
from mastra.families import Held
from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C80_COMMON_COHORT_CONTRAST import AcquisitionOffer,receive_offer,read
from C35_TARGET_FAMILY import capture
from test_D43_ACTUAL_COHORT_CONTINUATION import native_problem
from test_actual_retained_compound import reopen

@pytest.mark.parametrize('mode,expected',[('ALIGNED',(True,False,False,True)),('OPPOSED',(False,True,False,True))])
def test_explicit_consequence_acquisition(tmp_path,mode,expected):
    e=acquire(tmp_path,mode);s=study(e);s.learn('XWYZ');s.learn('XWPQ')
    comparison,ad=native_problem(s);r=read(s,comparison,admitted=ad)
    offer=AcquisitionOffer(('Y','P'),tuple('XWYP'),'separately admitted generated source offer')
    calls=[]
    def issuer(axes):
        calls.append(axes);return issue_followup(e,targets=axes)[0]
    with pytest.raises(DiscoveryHold):receive_offer(s,comparison,r,offer,admitted=(*ad,r),issuer=issuer,jobs=1)
    bad=replace(offer,focus=('Y',));bad2=replace(offer,request=tuple('XWYQ'))
    for invalid in (bad,bad2):
        with pytest.raises(DiscoveryHold):receive_offer(s,comparison,r,invalid,admitted=(*ad,r,invalid),issuer=issuer,jobs=1)
    forged=replace(r,witnesses=r.witnesses[:-1])
    with pytest.raises(DiscoveryHold,match='changed consequence inquiry'):
        receive_offer(s,comparison,forged,offer,admitted=(*ad,forged,offer),issuer=issuer,jobs=1)
    admitted=(*ad,r,offer)
    withheld=receive_offer(s,comparison,r,offer,admitted=admitted,issuer=issuer,jobs=0)
    assert withheld.state=='NO_ISSUER_OR_BUDGET' and withheld.snapshot==capture(s) and not calls
    receipt=receive_offer(s,comparison,r,offer,admitted=admitted,issuer=issuer,jobs=1)
    assert receipt.state=='RETAINED_CONSEQUENCE_EVIDENCE' and receipt.fresh==1 and s.calls==1
    assert calls==[offer.request] and receipt.snapshot==capture(s)
    assert receipt.panel_ref==s.panels[offer.request].receipt.ref
    assert receipt.product_root==s.panels[offer.request].product_root
    with pytest.raises((Held,DiscoveryHold)):receive_offer(s,comparison,r,offer,admitted=admitted,issuer=issuer,jobs=1)
    with pytest.raises((Held,DiscoveryHold)):read(s,comparison,admitted=ad)
    e['path'].unlink();after,ad2=native_problem(s);z=read(s,after,admitted=ad2)
    assert len(r.witnesses)==9 and len(z.witnesses)==1 and z.witnesses[0].outcomes==expected and z.packages==((),)
    s.cold=reopen(s.cold,e['receipt']);s.acquired[:]=[reopen(p,e['receipt']) for p in s.acquired]
    assert read(s,after,admitted=ad2)==z and s.calls==1
    resolver=s.acquired[0]._resolver;resolver.record=replace(resolver.record,currentness='REVOKED')
    with pytest.raises((Held,DiscoveryHold,WorkloadAdmissionError)):read(s,after,admitted=ad2)
    print('EXPLICIT',mode,'before',len(r.witnesses),'after',len(z.witnesses),'issued',calls)


def test_retained_offer_without_fresh_issue(tmp_path):
    e=acquire(tmp_path,'ALIGNED');s=study(e);s.learn('XWYZ');s.learn('XWPQ')
    # The independently authorized product already exists but its joint has
    # not yet been incorporated into the Study's scientific panel set.
    s.acquired.append(issue_followup(e,targets=tuple('XWYP'))[0])
    comparison,ad=native_problem(s);r=read(s,comparison,admitted=ad)
    offer=AcquisitionOffer(('Y','P'),tuple('XWYP'),'independent retained projection offer')
    def forbidden(_):raise AssertionError('no fresh source job is authorized')
    receipt=receive_offer(s,comparison,r,offer,admitted=(*ad,r,offer),issuer=forbidden,jobs=0)
    assert receipt.state=='RETAINED_CONSEQUENCE_EVIDENCE' and receipt.fresh==0 and s.calls==0
    after,ad2=native_problem(s);z=read(s,after,admitted=ad2)
    assert len(r.witnesses)==9 and len(z.witnesses)==1


def test_changed_meaning_during_source_job_refused(tmp_path):
    e=acquire(tmp_path,'ALIGNED');s=study(e);s.learn('XWYZ');s.learn('XWPQ')
    comparison,ad=native_problem(s);r=read(s,comparison,admitted=ad)
    offer=AcquisitionOffer(('Y','P'),tuple('XWYP'),'independent generated source offer')
    def issuer(axes):
        product=issue_followup(e,targets=axes)[0]
        s.meanings['Y']=replace(s.meanings['Y'],edition='changed-during-issuance')
        return product
    with pytest.raises(DiscoveryHold,match='changed Study custody'):
        receive_offer(s,comparison,r,offer,admitted=(*ad,r,offer),issuer=issuer,jobs=1)
    assert s.calls==1 # returned external invocation remains charged
    assert not s.acquired and offer.request not in s.panels
    assert s.meanings['Y'].edition != 'changed-during-issuance'
