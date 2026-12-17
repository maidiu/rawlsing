from dataclasses import replace
from fractions import Fraction as F
import pytest
from B103_RETAINED_QUANTITATIVE_PROOFS import certify_counts,replay_counts,receive
from B102_PROOF_WIRE import decode,encode
from test_B99_FROZEN_QUANTITATIVE_BANDS import setup,train,AX


def test_wire_reception_and_adverse_pair_no_feasibility_search(monkeypatch):
    g,a,b=setup(); f=train(g,a,b)['frozen']; names=('v0','v1')
    q=certify_counts(f,names,a,b,AX); bad=certify_counts(f,names,*setup(True)[1:],AX)
    assert q['status']==bad['status']=='VERIFIED' and all(s=='NECESSARY' for k,s in q['labels'] if k.endswith(':inside'))
    assert all(s=='IMPOSSIBLE' for k,s in bad['labels'] if k.endswith(':inside'))
    import B103_RETAINED_QUANTITATIVE_PROOFS as o
    import B98_QUANTITATIVE_RIVALS as m
    def fail(*a,**k): raise AssertionError('feasibility search called')
    monkeypatch.setattr(o,'classify',fail); monkeypatch.setattr(m,'query',fail); monkeypatch.setattr(m,'prove_box',fail)
    assert replay_counts(q['receipt'],f,names,a[::-1],b[::-1],AX)==q['labels']
    assert replay_counts(q['receipt'],f,names,*setup(True)[1:],AX) is None


def test_changed_frozen_grammar_frame_wire_and_limits():
    g,a,b=setup(); f=train(g,a,b)['frozen']; names=('v0','v1'); q=certify_counts(f,names,a,b,AX); r=q['receipt']
    assert replay_counts(r,replace(f,digest='different'),names,a,b,AX) is None
    assert replay_counts(r,f,('v2','v1'),a,b,AX) is None
    assert replay_counts(replace(r,wire=r.wire+b' '),f,names,a,b,AX) is None
    c=decode(r.wire); assert replay_counts(replace(r,wire=encode(replace(c,proofs=c.proofs[:-1]))),f,names,a,b,AX) is None
    assert certify_counts(f,names,a,b,AX,wire_options={'byte_cap':1})['status']=='HELD'
    assert certify_counts(f,names,a,b,AX,proof_options={'query_cap':1})['status']=='HELD'
    with pytest.raises(ValueError,match='separate'): certify_counts(f,f.calibration_frames,a,b,AX)
    with pytest.raises(ValueError,match='unmapped'): certify_counts(f,names,[((*a[0][0][:-1],None),1)],b,AX)


def test_exact_actual_retained_quantitative_proofs(tmp_path):
    from test_D55_ACTUAL_STUDY_TRANSFER import sources
    from B85_RETAINED_CONTEXT_TRANSFER import Request,Correspondence
    from B86_FROZEN_CONTEXT_LAWS import FrozenLaw,LocalClaim
    from B89_REFINEMENT_RIVALS import compile
    from B99_FROZEN_QUANTITATIVE_BANDS import FrozenBands,Band
    from B78_COMPOSITION_TRANSFER import Interval
    from mastra.families import Held
    from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
    a,_,c=sources(tmp_path); s,p,dom=a; t,q,_=c; roles=('X','Y','P'); l=s._scientific_panel(p.axes); r=t._scientific_panel(q.axes)
    x=Correspondence(l[0],r[0],tuple((k,k,tuple((v,v) for v in dom[k])) for k in roles),'test-only correspondence')
    req=Request(t,q.axes,x); g=compile(FrozenLaw(('model0','model1'),'generated-premise',('X',),'Y','P',tuple((k,dom[k]) for k in roles),(dom['Y'][1],),(dom['P'][1],),(LocalClaim((dom['X'][0],),'NEGATIVE',Interval(F(-2),F(-2)),()),),F(),()),())['grammar']
    # A supplied synthetic band, not a claim of actual calibration.
    f=FrozenBands(g,('cal0','cal1'),'generated-band',(F(-2),F(0),F(2)),(Band(((0,F(1)),),Interval(F(-2),F(0)),()),))
    def run(receipt=None): return receive(s,p.axes,l[0],req,f,receipt=receipt)
    v=run(); assert v['status']=='VERIFIED' and v['observed_n']==(16,16)
    assert sum(z=='NECESSARY' for _,z in v['labels'])==1
    assert run(v['receipt'])['labels']==v['labels'] and s.calls==t.calls==0
    with pytest.raises(Held,match='changed quantitative proof grounds'): run(replace(v['receipt'],target_pin=l[0]))
    resolver=t.acquired[0]._resolver; resolver.record=replace(resolver.record,currentness='REVOKED')
    with pytest.raises((Held,WorkloadAdmissionError)): run(v['receipt'])
