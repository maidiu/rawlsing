"""A74: conservation of A73 exact frames and feasibility under D56 batching."""
import pytest
from mastra.families import Held
from test_D55_ACTUAL_STUDY_TRANSFER import sources, compare

def test_batch_target_specific_feasibility_and_late_frame_refusal(tmp_path):
    a,b,c=sources(tmp_path)
    s,p,dom=a
    frame=p.receipt.ref.content_hash
    mapping={k:(k,tuple((v,v) for v in dom[k])) for k in ('Y','P')}
    opts=dict(event_order=2,event_budget=4,nominations=4,order=0,
              scope_budget=0,partition_budget=1,forest_budget=0)
    reqs=tuple((t,q.axes,q.receipt.ref.content_hash,mapping,
                tuple((i,expected,None) for i in range(4)),None)
               for (t,q,_),expected in zip((b,c),('REPLICATE','REVERSE')))
    def run(reqs, f=frame):
        return s.compare_frozen_minority_many(p.axes,f,('Y','P'),(),('X','W'),dom,
                                              comparisons=reqs,**opts)
    result=run(reqs)
    assert all(x['feasibility']['status']=='FEASIBLE' for x in result)
    assert result==tuple(compare(a,target,conclusions=req[4])
                         for target,req in zip((b,c),reqs))
    bad=reqs[1][:2]+('forged',)+reqs[1][3:]
    with pytest.raises(Held,match='target frame'):
        run((reqs[0],bad))
    with pytest.raises(Held,match='source frame'):
        run(reqs,'forged')
    with pytest.raises(ValueError,match='conclusion claims'):
        run((reqs[0][:4]+(None,{}),))
