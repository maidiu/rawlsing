"""A73: exact retained scientific transfer through the incumbent Study."""
from dataclasses import replace
import pytest
from B08_ECONOMY_FIXTURE import acquire, issue_followup
from mastra.test_cycle import study
from mastra.predict import cells
from mastra.families import Held
from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError

def test_retained_study_transfer_and_revoke(tmp_path):
    sources=[]
    for name,mode in [('training','ALIGNED'),('replication','ALIGNED'),('adverse','OPPOSED')]:
        path=tmp_path/name
        path.mkdir()
        e=acquire(path,mode,edition_suffix='-'+name)
        s=study(e)
        product,_,_=issue_followup(e,targets=tuple('XWYP'))
        s.acquired.append(product)
        p=s.learn('XWYP')
        e['path'].unlink()
        rows=tuple(cells(s._read(p.axes)['answer']))
        dom={a:tuple(dict.fromkeys(r[i] for r,n in rows)) for i,a in enumerate(p.axes)}
        sources.append((s,p,dom))
    s,p,dom=sources[0]
    opts=dict(event_order=2,event_budget=4,nominations=4,
              order=0,scope_budget=0,partition_budget=1,forest_budget=0)
    mapping={a:(a,tuple((v,v) for v in dom[a])) for a in ('Y','P')}
    frame=p.receipt.ref.content_hash
    for (s2,p2,_),expected in zip(sources[1:],('REPLICATE','REVERSE')):
        args=dict(target_study=s2,target_panel=p2.axes,
                  target_frame=p2.receipt.ref.content_hash,mapping=mapping,**opts)
        got=s.compare_frozen_minority(p.axes,frame,('Y','P'),(),('X','W'),dom,**args,
            conclusions=tuple((i,expected,None) for i in range(4)))
        assert len(got['frozen'].hypotheses)==4
        assert got['feasibility']['status']=='FEASIBLE'
        assert got['source_pin'][0]==p.receipt.ref and got['target_pin'][0]==p2.receipt.ref
        assert s.calls==s2.calls==0
        with pytest.raises(Held,match='source frame'):
            s.compare_frozen_minority(p.axes,'forged',('Y','P'),(),('X','W'),dom,**args)
        with pytest.raises(Held,match='target frame'):
            s.compare_frozen_minority(p.axes,frame,('Y','P'),(),('X','W'),dom,
                                      **{**args,'target_frame':'forged'})
        resolver=s2.acquired[0]._resolver
        resolver.record=replace(resolver.record,currentness='REVOKED')
        with pytest.raises((Held,WorkloadAdmissionError)):
            s.compare_frozen_minority(p.axes,frame,('Y','P'),(),('X','W'),dom,**args)
