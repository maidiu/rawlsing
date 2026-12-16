"""Actual separate generated retained releases; descriptive transfer only."""
from dataclasses import replace
import pytest
from B08_ECONOMY_FIXTURE import acquire,issue_followup
from mastra.test_cycle import study
from mastra.predict import cells
from mastra.families import Held
from B64_SCOPE_DISCOVERY import discover_study
from B66_FROZEN_TRANSFER import freeze,evaluate
from B67_PARTIAL_TRANSFER import assess
from B69_CONCLUSION_FEASIBILITY import prepare,query
from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
from test_actual_retained_compound import reopen


def test_actual_frozen_contrast_transfer(tmp_path):
    # Independent generated release identities, explicit hypothetical meaning
    # correspondence; not an original source relation or transport authority.
    sources=[]
    for name,mode in [('training','ALIGNED'),('replication','ALIGNED'),('adverse','OPPOSED')]:
        path=tmp_path/name;path.mkdir();e=acquire(path,mode,edition_suffix='-'+name);s=study(e)
        product,_,_=issue_followup(e,targets=tuple('XWYP'));s.acquired.append(product)
        panel=s.learn('XWYP');e['path'].unlink();rows=tuple(cells(s._read(panel.axes)['answer']))
        dom={a:tuple(dict.fromkeys(r[i] for r,n in rows)) for i,a in enumerate(panel.axes)}
        sources.append((e,s,panel,rows,dom))
    e,s,p,rows,dom=sources[0]
    got=discover_study(s,p.axes,('Y','P'),(),('X','W'),dom,order=0,scope_budget=0,partition_budget=1,forest_budget=0)
    assert got['receipt']==p.receipt.ref and got['assessment']['cases']==16
    frame=lambda panel:panel.receipt.ref.content_hash
    f,meta=freeze(frame(p),rows,p.axes,('Y','P'),(),('X','W'),dom,event_order=2,event_budget=4,nominations=4,
                  order=0,scope_budget=0,partition_budget=1,forest_budget=0)
    assert len(f.hypotheses)==4 and not meta['held']
    mapping={a:(a,tuple((v,v) for v in dom[a])) for a in ('Y','P')}
    for (e2,s2,p2,rs,d2),expected in zip(sources[1:],('REPLICATE','REVERSE')):
        assert frame(p2)!=frame(p)
        z=evaluate(f,frame(p2),rs,p2.axes,mapping)
        assert all(v[-1]==('REPLICATED_DIRECTION' if expected=='REPLICATE' else 'REVERSED_DIRECTION') for v in z['results'])
        bounds=assess(f,frame(p2),rs,p2.axes,mapping,eligible_n=16)
        assert all(x['bounds'].lower.rate==x['bounds'].upper.rate for x in bounds['results'])
        problem,_=prepare(f,frame(p2),rs,p2.axes,mapping,eligible_n=16)
        good=tuple((i,expected,None) for i in range(len(f.hypotheses)))
        bad=tuple((i,'REVERSE' if expected=='REPLICATE' else 'REPLICATE',None) for i in range(len(f.hypotheses)))
        assert query(problem,good)['status']=='FEASIBLE' and query(problem,bad)['status']=='INFEASIBLE'
        s2.cold=reopen(s2.cold,e2['receipt']);s2.acquired[:]=[reopen(x,e2['receipt']) for x in s2.acquired]
        assert tuple(cells(s2._read(p2.axes)['answer']))==rs and s2.calls==0
        assert evaluate(f,frame(p2),rs,p2.axes,mapping)==z
        resolver=s2.acquired[0]._resolver;resolver.record=replace(resolver.record,currentness='REVOKED')
        with pytest.raises((Held,WorkloadAdmissionError)):s2._read(p2.axes)
    assert s.calls==0 and tuple(cells(s._read(p.axes)['answer']))==rows
    print('FROZEN',len(f.hypotheses),'source cases',sum(n for _,n in rows),'retained transfer targets',len(sources)-1)
