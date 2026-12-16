from dataclasses import replace
from fractions import Fraction as F
import pytest
from B97_RETAINED_PROOF_RECEPTION import certify_counts,replay_counts,receive
from test_B89_REFINEMENT_RIVALS import setup,frames,AX
from B86_FROZEN_CONTEXT_LAWS import FrozenLaw,LocalClaim
from B78_COMPOSITION_TRANSFER import Interval
from B89_REFINEMENT_RIVALS import compile


def test_complete_refinement_proof_replay_without_search(monkeypatch):
    _,g=setup(); a,b=frames(); names=('v0','v1'); z=certify_counts(g,names,a,b,AX)
    assert z['status']=='VERIFIED' and dict(z['labels'])['refinement0:local']=='NECESSARY'
    import B97_RETAINED_PROOF_RECEPTION as owner
    import B92_FIXED_DENOMINATOR_FEASIBILITY as kernel
    def fail(*args,**kw): raise AssertionError('scientific search invoked')
    monkeypatch.setattr(owner,'classify',fail); monkeypatch.setattr(kernel,'query',fail); monkeypatch.setattr(kernel,'prove_box',fail)
    assert replay_counts(z['receipt'],g,names,a[::-1],b[::-1],AX)==z['labels']


def test_changed_evidence_even_when_compiled_problem_matches():
    # The grammar observes only C=0. Redistributing Y in C=1 doesn't alter
    # the compiled local affine contrast, but changes projected evidence.
    p=FrozenLaw(('t0','t1'),'generated',('C',),'X','Y',tuple((a,(0,1)) for a in 'CXY'),(1,),(1,),
      (LocalClaim((0,),'ZERO',Interval(F(),F()),()),),F(),())
    g=compile(p,())['grammar']; a=[((0,0,0),1),((0,1,1),1),((1,0,0),1)]; b=list(a); names=('v0','v1')
    q=certify_counts(g,names,a,b,tuple('CXY')); assert q['status']=='VERIFIED'
    c=q['receipt']; b[-1]=((1,0,1),1)
    new=certify_counts(g,names,a,b,tuple('CXY'))['receipt']
    assert c.assessment==new.assessment and c.evidence_digest!=new.evidence_digest
    assert replay_counts(c,g,names,a,b,tuple('CXY')) is None


def test_adverse_and_limits_and_declared_training_reuse():
    _,g=setup(); a,b=frames(True); names=('v0','v1'); q=certify_counts(g,names,a,b,AX)
    assert dict(q['labels'])['refinement0:reversed']=='NECESSARY'
    assert replay_counts(q['receipt'],g,('v2','v1'),a,b,AX) is None
    assert certify_counts(g,names,a,b,AX,proof_options={'query_cap':1})['status']=='HELD'
    with pytest.raises(ValueError,match='separate'): certify_counts(g,g.parent.frames,a,b,AX)
    with pytest.raises(ValueError,match='unmapped'): certify_counts(g,names,[((*a[0][0][:-1],None),1)],b,AX)


def test_exact_actual_retained_proof_reception(tmp_path):
    from test_D55_ACTUAL_STUDY_TRANSFER import sources
    from B85_RETAINED_CONTEXT_TRANSFER import Request,Correspondence
    from mastra.families import Held
    from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
    a,_,c=sources(tmp_path); s,p,dom=a; t,q,_=c
    roles=('X','Y','P'); l=s._scientific_panel(p.axes); r=t._scientific_panel(q.axes)
    x=Correspondence(l[0],r[0],tuple((k,k,tuple((v,v) for v in dom[k])) for k in roles),'test-only correspondence')
    req=Request(t,q.axes,x); g=compile(FrozenLaw(('model0','model1'),'generated-premise',('X',),'Y','P',tuple((k,dom[k]) for k in roles),
        (dom['Y'][1],),(dom['P'][1],),(LocalClaim((dom['X'][0],),'NEGATIVE',Interval(F(-2),F(-2)),()),),F(),()),())['grammar']
    def run(receipt=None): return receive(s,p.axes,l[0],req,g,receipt=receipt)
    result=run(); assert result['status']=='VERIFIED' and result['observed_n']==(16,16)
    assert dict(result['labels'])['parent:local']=='NECESSARY'
    assert run(result['receipt'])['labels']==result['labels'] and s.calls==t.calls==0
    with pytest.raises(Held,match='changed retained proof grounds'): run(replace(result['receipt'],target_pin=l[0]))
    resolver=t.acquired[0]._resolver; resolver.record=replace(resolver.record,currentness='REVOKED')
    with pytest.raises((Held,WorkloadAdmissionError)): run(result['receipt'])
