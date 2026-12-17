from dataclasses import replace
from fractions import Fraction as F
from itertools import product
import pytest
from B66_FROZEN_TRANSFER import Frozen,Hypothesis
from B69_CONCLUSION_FEASIBILITY import prepare
from B71_JOINT_INQUIRY import Budget,classify
from B74_DISCOVERY_TO_INQUIRY import rivals
from B76_RETAINED_RIVAL_RECEPTION import decide_complete,verify_complete,investigate_retained


def setup(flip=0):
    hs=tuple(Hypothesis((),(('A',a),('B',b)),(),F(2,5) if a==b else F(1,10),F(1,4),1 if a==b else -1,10,5,3,3) for a,b in product(range(2),repeat=2))
    f=Frozen('source','digest',(('A',(0,1)),('B',(0,1))),hs)
    return (f,'target',tuple(((a,a^flip),5) for a in range(2)),('a','b'),{a:(a.lower(),((0,0),(1,1))) for a in 'AB'},rivals(f)['rivals'])


def test_complete_economy_and_adverse():
    for flip in range(2):
        f,frame,rows,axes,m,rs=setup(flip)
        a=decide_complete(f,frame,rows,axes,m,rs,eligible_n=10)
        p,_=prepare(f,frame,rows,axes,m,eligible_n=10)
        expected=classify(p,rs,Budget(10000,{}))
        assert tuple((r,s) for r,s,_ in a['classification'])==tuple((r,s) for r,s,_,_ in expected)
        assert dict((r,s) for r,s,_ in a['classification'])['global:replication']==('IMPOSSIBLE' if flip else 'NECESSARY')
        assert verify_complete(a,f,frame,rows,axes,m,rs,eligible_n=10)
        assert not verify_complete(dict(a,eligible_n=11),f,frame,rows,axes,m,rs,eligible_n=10)


def test_partial_hold_and_denominator():
    f,frame,rows,axes,m,rs=setup()
    with pytest.raises(ValueError,match='complete mapped'):
        decide_complete(f,frame,(((0,None),10),),axes,m,rs,eligible_n=10)
    with pytest.raises(ValueError,match='denominator'):
        decide_complete(f,frame,rows,axes,m,rs,eligible_n=11)
    assert decide_complete(f,frame,rows,axes,m,rs,eligible_n=10,signature_cap=1)['status']=='HELD'


def test_actual_retained_batch(tmp_path):
    from B08_ECONOMY_FIXTURE import acquire,issue_followup
    from mastra.test_cycle import study
    from mastra.predict import cells
    from mastra.families import Held
    from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
    sources=[]
    for name,mode in [('training','ALIGNED'),('replication','ALIGNED'),('adverse','OPPOSED')]:
        path=tmp_path/name; path.mkdir()
        e=acquire(path,mode,edition_suffix='-B76-'+name); s=study(e)
        q,_,_=issue_followup(e,targets=tuple('XWYP')); s.acquired.append(q)
        p=s.learn('XWYP'); e['path'].unlink()
        rows=tuple(cells(s._read(p.axes)['answer']))
        sources.append((s,p,{a:tuple(dict.fromkeys(r[i] for r,n in rows)) for i,a in enumerate(p.axes)}))
    s,p,dom=sources[0]; mapping={a:(a,tuple((v,v) for v in dom[a])) for a in ('Y','P')}
    opts=dict(event_order=2,event_budget=4,nominations=4,order=0,scope_budget=0,partition_budget=1,forest_budget=0)
    reqs=tuple((t,q.axes,q.receipt.ref.content_hash,mapping) for t,q,_ in sources[1:])
    def run(): return investigate_retained(s,p.axes,p.receipt.ref.content_hash,('Y','P'),(),('X','W'),dom,comparisons=reqs,discovery_options=opts)
    a=run(); assert len(a['frozen'].hypotheses)==4
    for i,c in enumerate(a['comparisons']):
        d=dict((r,v) for r,v,_ in c['decision']['classification'])
        assert d['global:replication']==('NECESSARY' if i==0 else 'IMPOSSIBLE')
        assert d['global:reversal']==('IMPOSSIBLE' if i==0 else 'NECESSARY')
        assert c['owner_comparison']['target_pin'][0]==sources[i+1][1].receipt.ref
    assert all(t.calls==0 for t,_,_ in sources)
    resolver=sources[-1][0].acquired[0]._resolver; resolver.record=replace(resolver.record,currentness='REVOKED')
    with pytest.raises((Held,WorkloadAdmissionError)): run()
