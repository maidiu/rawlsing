from dataclasses import replace
import pytest
from B08_ECONOMY_FIXTURE import acquire,issue_followup
from mastra.test_cycle import study
from mastra.predict import cells
from mastra.families import Held
from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError


def sources(tmp_path):
    values=[]
    for name,mode in [('training','ALIGNED'),('replication','ALIGNED'),('adverse','OPPOSED')]:
        path=tmp_path/name;path.mkdir();e=acquire(path,mode,edition_suffix='-'+name);s=study(e)
        product,_,_=issue_followup(e,targets=tuple('XWYP'));s.acquired.append(product)
        p=s.learn('XWYP');e['path'].unlink();rows=tuple(cells(s._read(p.axes)['answer']))
        dom={a:tuple(dict.fromkeys(r[i] for r,n in rows)) for i,a in enumerate(p.axes)}
        values.append((s,p,dom))
    return values


def compare(a,b,**kw):
    s,p,dom=a;t,q,_=b;options=dict(event_order=2,event_budget=4,nominations=4,order=0,scope_budget=0,partition_budget=1,forest_budget=0)
    options.update(kw);mapping={k:(k,tuple((v,v) for v in dom[k])) for k in ('Y','P')}
    return s.compare_frozen_minority(p.axes,p.receipt.ref.content_hash,('Y','P'),(),('X','W'),dom,
                target_study=t,target_panel=q.axes,target_frame=q.receipt.ref.content_hash,mapping=mapping,**options)


def test_actual_study_frozen_transfer(tmp_path):
    a,b,c=sources(tmp_path);r=compare(a,b);z=compare(a,c)
    assert r['frozen']==z['frozen'] and len(r['frozen'].hypotheses)==4
    assert all(x[-1]=='REPLICATED_DIRECTION' for x in r['assessment']['results'])
    assert all(x[-1]=='REVERSED_DIRECTION' for x in z['assessment']['results'])
    assert a[0].calls==b[0].calls==c[0].calls==0
    assert r['source_pin']==z['source_pin'] and r['target_pin']!=z['target_pin']
    resolver=c[0].acquired[0]._resolver;resolver.record=replace(resolver.record,currentness='REVOKED')
    with pytest.raises((Held,WorkloadAdmissionError)):compare(a,c)
