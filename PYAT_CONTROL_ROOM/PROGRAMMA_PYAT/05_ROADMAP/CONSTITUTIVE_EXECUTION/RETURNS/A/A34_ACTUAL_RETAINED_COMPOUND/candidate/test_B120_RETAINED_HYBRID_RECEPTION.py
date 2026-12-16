from dataclasses import replace,dataclass
from fractions import Fraction as F
from types import ModuleType
import sys
import pytest
from B85_RETAINED_CONTEXT_TRANSFER import Request,Correspondence
from B120_RETAINED_HYBRID_RECEPTION import receive
from test_B99_FROZEN_QUANTITATIVE_BANDS import setup,train,AX
from B106_PARTIAL_QUANTITATIVE_POLICY import policy
from test_B106_PARTIAL_QUANTITATIVE_POLICY import args


def test_partial_policy_preserves_proved_labels_without_guarantee():
    a,k=args(False);k.update(depth=0,completion_mode='HYBRID',allocation_options={'allocation_cap':1},proof_options={'query_cap':1})
    q=policy(*a,**k)['root'];assert q['status']=='HELD' and not q['guaranteed'] and not q['exhaustive']
    assert dict(q['classification'])=={'band0:inside':'HELD','band0:below':'IMPOSSIBLE','band0:above':'IMPOSSIBLE','band0:undefined':'HELD'}


def test_controlled_retained_reader_replay_and_revalidation(monkeypatch):
    # Controlled read seam, not actual retained product execution.
    class Held(Exception):pass
    @dataclass(frozen=True)
    class Ref:content_hash:str
    class Study:
        def __init__(self,name,rows):self.basis_ref=name;self.read=( (Ref(name),name),tuple(rows));self.calls=0
        def _scientific_panel(self,p):self.calls+=1;return self.read
    for name,vals in (('mastra.inquiry',{'Study':Study}),('mastra.families',{'Held':Held})):
        m=ModuleType(name);m.__dict__.update(vals);monkeypatch.setitem(sys.modules,name,m)
    g,a,b=setup();f=train(g,a,b)['frozen'];s,t=Study('v0',a),Study('v1',b)
    roles=g.contexts+(g.parent.exposure,g.parent.outcome);x=Correspondence(s.read[0],t.read[0],tuple((k,k,tuple((v,v) for v in dict(g.domains)[k])) for k in roles),'controlled only')
    req=Request(t,AX,x)
    def run(**opts):return receive(s,AX,s.read[0],req,f,**opts)
    q=run();assert q['status']=='VERIFIED' and q['observed_n']==(sum(n for _,n in a),sum(n for _,n in b))
    assert q['partial_ingress']=='NOT_ADMITTED_COMPLETE_CASE_OWNER_ONLY' and (s.calls,t.calls)==(2,2)
    c=q['receipt'];assert run(receipt=c)['labels']==q['labels'] and (s.calls,t.calls)==(4,4)
    with pytest.raises(Held,match='grounds'):run(receipt=replace(c,grounds=()))
    with pytest.raises(Held,match='wire'):run(receipt=replace(c,wire=c.wire+b' '))
    with pytest.raises(TypeError):run(left_n=999)
    assert run(wire_options={'byte_cap':1})['status']=='HELD'
    import B120_RETAINED_HYBRID_RECEPTION as m
    old=m.verify
    def change(*a,**kw):
        z=old(*a,**kw);row,n=t.read[1][0];t.read=(t.read[0],((row,n+1),*t.read[1][1:]));return z
    monkeypatch.setattr(m,'verify',change)
    with pytest.raises(Held,match='changed retained proof evidence'):run(receipt=c)


def test_exact_actual_retained_hybrid_reception(tmp_path):
    from test_D55_ACTUAL_STUDY_TRANSFER import sources
    from B86_FROZEN_CONTEXT_LAWS import FrozenLaw,LocalClaim
    from B89_REFINEMENT_RIVALS import compile
    from B99_FROZEN_QUANTITATIVE_BANDS import FrozenBands,Band
    from B78_COMPOSITION_TRANSFER import Interval
    from mastra.families import Held
    from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
    a,_,c=sources(tmp_path);s,p,dom=a;t,q,_=c;roles=('X','Y','P');l=s._scientific_panel(p.axes);r=t._scientific_panel(q.axes)
    x=Correspondence(l[0],r[0],tuple((k,k,tuple((v,v) for v in dom[k])) for k in roles),'test-only correspondence')
    req=Request(t,q.axes,x);g=compile(FrozenLaw(('model0','model1'),'generated-premise',('X',),'Y','P',tuple((k,dom[k]) for k in roles),(dom['Y'][1],),(dom['P'][1],),(LocalClaim((dom['X'][0],),'NEGATIVE',Interval(F(-2),F(-2)),()),),F(),()),())['grammar']
    f=FrozenBands(g,('cal0','cal1'),'generated-band',(F(-2),F(0),F(2)),(Band(((0,F(1)),),Interval(F(-2),F(0)),()),))
    def run(receipt=None):return receive(s,p.axes,l[0],req,f,receipt=receipt)
    v=run();assert v['status']=='VERIFIED' and v['observed_n']==(16,16) and sum(z=='NECESSARY' for _,z in v['labels'])==1
    assert run(v['receipt'])['labels']==v['labels'] and s.calls==t.calls==0
    resolver=t.acquired[0]._resolver;resolver.record=replace(resolver.record,currentness='REVOKED')
    with pytest.raises((Held,WorkloadAdmissionError)):run(v['receipt'])
