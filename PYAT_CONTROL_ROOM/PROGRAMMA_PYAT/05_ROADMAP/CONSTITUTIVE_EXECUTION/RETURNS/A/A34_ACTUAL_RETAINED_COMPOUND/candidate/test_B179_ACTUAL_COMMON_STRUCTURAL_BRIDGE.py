"""Actual B162/U01/common U04 bridge court; execute with incumbent imports."""
from dataclasses import asdict
import json
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from B179_COMMON_STRUCTURAL_BRIDGE import Binding,Scope,BridgeHold,assess,verify
from B155_OBSERVATION_SCIENCE import ScienceHold
from test_B162_STRUCTURAL_ABDUCTION import setup


def test_real_observation_owner_and_common_account_engine():
    q,f,ad,_,rows=setup()
    def model(name,table):
        return dict(name=name,account='generated material account',
            variables=[dict(name='authority',meaning='hypothetical authority',domain=['guild','other']),
                       dict(name='stock',meaning='hypothetical stock',domain=[4,5])],
            equations=[dict(target='stock',parents=['authority'],table=table)])
    p=dict(reason='Opposed stock accounts',rivals=[
        model('dependent',[[['guild'],4],[['other'],5]]),
        model('opposed',[[['guild'],5],[['other'],4]])])
    bs=tuple(Binding(n,k,v,(canonical(x),),'qualified generated mapping')
             for n in ('dependent','opposed') for k,v,x in (
                 ('authority condition','authority','guild'),('stock condition','stock',4)))
    s=Scope(digest(p),digest(asdict(q)),bs,'independently qualified mapping')
    ad=(*ad,*bs,s)
    a=assess(q,f,p,s,admitted=ad)
    assert [json.loads(x)['compatible'] for x in a.candidates]==[1,1]
    assert verify(a,f,admitted=ad)==a
    after=f.revoke(rows[1].id)
    assert [json.loads(x)['compatible'] for x in assess(q,after,p,s,admitted=ad).candidates]==[1,0]
    with pytest.raises(BridgeHold):verify(a,after,admitted=ad)
    with pytest.raises(ScienceHold):assess(q,f,p,s,admitted=tuple(x for x in ad if x!=rows[0]))
    with pytest.raises(BridgeHold):assess(q,f,p,s,admitted=tuple(x for x in ad if x!=bs[0]))
