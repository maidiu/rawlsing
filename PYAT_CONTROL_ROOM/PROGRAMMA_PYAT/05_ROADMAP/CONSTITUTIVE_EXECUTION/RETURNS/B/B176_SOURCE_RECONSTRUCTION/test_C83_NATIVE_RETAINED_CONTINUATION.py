"""Native generated retained court for incumbent matched continuation."""
from dataclasses import replace
import pytest
from C83_RETAINED_CONTINUATION import prepare,read
from test_C83_RETAINED_CONTINUATION import problem,experiment


def test_native_retained_matched_historical_continuation(tmp_path):
    pytest.importorskip('mastra.recipient')
    from test_actual_retained_compound import fixture
    from mastra import recipient as r
    from mastra.plans import Conflict,Limits
    from mastra.families import Held
    from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
    e=fixture(tmp_path,'ALIGNED');s,f=e.s,e.finding
    owner,q=r._resolve(s,f);targets=tuple(map(r.exact_ref,q.target_refs))
    sl=owner.joint_workspace(q.ref).query_by_refs(targets[2:],dict(zip(targets[:2],('0','0'))))
    config=next(tuple(c['output_states']) for c in sl.material()['complete_output_cells'] if c['raw_count'])
    recipient,h,n,ad=problem(s,f,q.ref,f.receipt.ref,sl.ref);calls=s.calls
    p=prepare(s,f,recipient,h,warrant='same retained population',admitted=ad)
    v,full=experiment(f,p,config,ad)
    assert isinstance(read(s,f,v,admitted=full)['answer'],Conflict)
    informed=replace(h,notices=(n,));p=prepare(s,f,recipient,informed,warrant=p.warrant,admitted=(*ad,informed))
    v,full=experiment(f,p,config,(*ad,informed));out=read(s,f,v,admitted=full)
    assert isinstance(out['answer'],Limits) and out['answer'].lower==out['answer'].upper==1
    assert out['actor'] is out['selected_law'] is out['observed_joint_with_context'] is None
    assert calls==s.calls and not e.e['path'].exists()
    resolver=s.acquired[0]._resolver;resolver.record=replace(resolver.record,currentness='REVOKED')
    with pytest.raises((Held,WorkloadAdmissionError)):read(s,f,v,admitted=full)
