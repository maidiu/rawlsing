"""Actual U01/B162/B169/A119 integration; NOT_RUN in local kernel court."""
from dataclasses import asdict
import json
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from B179_COMMON_STRUCTURAL_BRIDGE import Binding,Scope,BridgeHold
from B182_COMMON_TRAJECTORY_BRIDGE import Persistence,TrajectoryScope,assess,verify
from test_B169_TEMPORAL_MECHANISMS import fixture


def test_actual_dated_evidence_and_persistence_reopening():
    q,f,ad,_,rows=fixture()
    names=('persistent','varying')
    packet=dict(reason='Persistence versus variation',rivals=[
        dict(name=n,account='Generated conjecture',variables=[dict(name='stock',meaning='hypothetical stock',domain=[1,2,3])],equations=[]) for n in names])
    pin=digest(asdict(q));bs=tuple(Binding(n,'p'+str(i),'stock',(canonical(i+1),),'qualified dated proposition') for n in names for i in range(3))
    ss=Scope(digest(packet),pin,bs,'independent correspondence');ps=(Persistence(names[0],('stock',),'qualified persistence'),Persistence(names[1],(),'qualified varying background'))
    s=TrajectoryScope(pin,ss,ps,'independent temporal interpretation');ad=(*ad,*bs,ss,*ps,s)
    a=assess(q,f,packet,s,admitted=ad)
    assert dict(a.labels)=={'p0':'SUPPORTED_ONLY','p1':'UNRESOLVED','p2':'SUPPORTED_ONLY'}
    assert [json.loads(x)['compatible'] for x in a.candidates]==[0,3]
    assert verify(a,f,admitted=ad)==a
    g=f.revoke(rows[1].id)
    assert [json.loads(x)['compatible'] for x in assess(q,g,packet,s,admitted=ad).candidates]==[1,9]
    with pytest.raises(BridgeHold):verify(a,g,admitted=ad)
