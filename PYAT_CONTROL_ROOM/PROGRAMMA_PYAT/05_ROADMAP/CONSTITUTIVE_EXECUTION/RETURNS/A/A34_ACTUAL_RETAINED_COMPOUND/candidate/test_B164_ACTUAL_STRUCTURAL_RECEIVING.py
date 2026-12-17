"""Full B162/B163/U01 receiving court; NOT_RUN in local kernel execution."""
import pytest
from dataclasses import replace
from UNIVERSAL_EVIDENCE_INTERFACE import digest
from B155_OBSERVATION_SCIENCE import ScienceHold
from B162_STRUCTURAL_ABDUCTION import abduct, StructuralInquiry, _probe
from B163_STRUCTURAL_EXPERIMENT import Arm, Experiment, Design, plan
from B164_STRUCTURAL_RECEIVING import Binding, Receipt, receive, verify
from test_B162_STRUCTURAL_ABDUCTION import setup


def test_incumbent_receiving_and_snapshot_replay():
    s,f,ad,p,rows=setup()
    r=abduct(s,f,p,admitted=ad)
    arms=(Arm('dependent','control','qualified conditional forcing'),Arm('opposed','control','qualified conditional forcing'))
    e=Experiment('control true',True,('stock condition',),arms,'hypothetical intervention')
    d=Design(r.identity,(e,),'qualified common input assumption')
    ad=(*ad,*arms,e,d)
    a=plan(r,f,d,admitted=ad)
    # Generated fixture reused as a separately interpreted outcome frame, not a performed intervention.
    t,g,received,_,received_rows=setup()
    q=StructuralInquiry(t.inquiry,(t.probes[0],),'independent receiving scope')
    received=(*received,q)
    o=_probe(q,g,received)
    binding=Binding(e.key,'stock condition',q.probes[0].name,'qualified outcome correspondence')
    receipt=Receipt(a.identity,q,o['snapshot'],digest(o),(e.key,),(binding,),'generated matched outcome assumption')
    received=(*received,binding,receipt)
    result=receive(a,r,f,receipt,g,baseline_admitted=ad,admitted=received)
    assert result.surviving==('dependent',)
    assert verify(result,a,r,f,g,baseline_admitted=ad,admitted=received)==result
    for x in (receipt,binding,q,received_rows[0]):
        with pytest.raises(ScienceHold):receive(a,r,f,receipt,g,baseline_admitted=ad,admitted=tuple(y for y in received if y!=x))
    with pytest.raises(ScienceHold):verify(result,a,r,f,g.revoke(received_rows[0].id),baseline_admitted=ad,admitted=received)
