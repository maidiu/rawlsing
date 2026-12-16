"""The incumbent Study directly receives complete-count rivalry."""
from test_D55_ACTUAL_STUDY_TRANSFER import sources
from B76_RETAINED_RIVAL_RECEPTION import verify_complete


def test_complete_rival_owner_and_receipt(tmp_path):
    a,b,c=sources(tmp_path)
    s,p,dom=a
    mapping={k:(k,tuple((v,v) for v in dom[k])) for k in ('Y','P')}
    reqs=tuple((t,q.axes,q.receipt.ref.content_hash,mapping) for t,q,_ in (b,c))
    opts=dict(event_order=2,event_budget=4,nominations=4,order=0,
              scope_budget=0,partition_budget=1,forest_budget=0)
    got=s.receive_frozen_rivals(p.axes,p.receipt.ref.content_hash,('Y','P'),(),('X','W'),dom,
                                comparisons=reqs,discovery_options=opts)
    for row,(t,axes,frame,mapping),expected in zip(got['comparisons'],reqs,('replication','reversal')):
        d=row['decision']
        assert dict((r,v) for r,v,_ in d['classification'])['global:'+expected]=='NECESSARY'
        pin,counts=t._scientific_panel(axes)
        assert pin==row['owner_comparison']['target_pin']
        assert verify_complete(d,got['frozen'],frame,counts,axes,mapping,
                               got['rival_grammar']['rivals'],eligible_n=sum(n for _,n in counts))
    assert all(t.calls==0 for t,_,_ in (a,b,c))
