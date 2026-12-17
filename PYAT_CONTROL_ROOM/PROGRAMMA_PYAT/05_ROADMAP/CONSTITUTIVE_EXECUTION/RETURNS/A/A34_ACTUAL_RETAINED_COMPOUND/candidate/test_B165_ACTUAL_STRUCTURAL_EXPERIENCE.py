"""Full incumbent B162/B163/B164 aligned receiving court; NOT_RUN locally."""
import pytest
from dataclasses import replace
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from B155_OBSERVATION_SCIENCE import ScienceHold
from B162_STRUCTURAL_ABDUCTION import abduct, StructuralInquiry, Probe, _probe
from B163_STRUCTURAL_EXPERIMENT import Arm, Experiment, Design, plan
from B164_STRUCTURAL_RECEIVING import Binding, Receipt, receive
from B165_STRUCTURAL_EXPERIENCE import Alignment, consolidate, extend, verify_history
from test_B162_STRUCTURAL_ABDUCTION import setup


def test_incumbent_aligned_receipts_reopen_conditional_mechanisms():
    s,f,ad,p,_=setup()
    r=abduct(s,f,p,admitted=ad)
    arms=(Arm('dependent','control','qualified conditional forcing'),Arm('opposed','control','qualified conditional forcing'))
    e=Experiment('control true',True,('stock condition',),arms,'hypothetical intervention')
    d=Design(r.identity,(e,),'qualified common input assumption')
    ad=(*ad,*arms,e,d)
    a=plan(r,f,d,admitted=ad)

    # Generated observation fixtures with separately admitted interpretations.
    # These are not performed experiments.
    t,g,rad,_,_=setup()
    pos=Probe('observed stock','generated positive outcome',canonical(['eq','stock',4]),'qualified generated measurement')
    neg=Probe('observed contrary','generated contrary outcome',canonical(['eq','stock',5]),'qualified generated measurement')
    def get(probe):
        q=StructuralInquiry(t.inquiry,(probe,),'independent generated receiving scope')
        local=(*rad,probe,q);o=_probe(q,g,local)
        b=Binding(e.key,'stock condition',probe.name,'qualified generated correspondence')
        v=Receipt(a.identity,q,o['snapshot'],digest(o),(e.key,),(b,),'qualified matched outcome assumption')
        local=(*local,b,v)
        return receive(a,r,f,v,g,baseline_admitted=ad,admitted=local),(g,local)
    x,xf=get(pos)
    y,yf=get(neg)
    assert x.surviving==('dependent',) and y.surviving==('opposed',)
    first=Alignment(a.identity,(x.identity,),'qualified generated alignment')
    both=Alignment(a.identity,(x.identity,y.identity),'qualified generated cross-receipt alignment')
    admitted=(first,both)
    one=consolidate(a,r,f,(x,),(xf,),first,baseline_admitted=ad,admitted=admitted)
    history=extend((one,),a,r,f,(x,y),(xf,yf),both,baseline_admitted=ad,admitted=admitted)
    assert history[-1].surviving==('dependent','opposed')
    assert history[-1].cells[0][4]=='CONFLICTED'
    assert verify_history(history,a,r,f,(x,y),(xf,yf),baseline_admitted=ad,admitted=admitted)==history[-1]
    with pytest.raises(ScienceHold):verify_history(history,a,r,f,(x,y),(xf,yf),baseline_admitted=ad,admitted=(first,))
