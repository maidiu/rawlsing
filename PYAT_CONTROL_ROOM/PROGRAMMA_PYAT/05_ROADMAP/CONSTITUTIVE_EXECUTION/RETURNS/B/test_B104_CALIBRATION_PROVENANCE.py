from dataclasses import replace
from fractions import Fraction as F
import pytest
from B104_CALIBRATION_PROVENANCE import cycle,receive
from B94_RETAINED_REFINEMENT_CYCLE import CompleteFrame
from test_B99_FROZEN_QUANTITATIVE_BANDS import setup,AX,GRID


def fixture(flip=False):
    g,a,b=setup(); va,vb=setup(flip)[1:]; fs=tuple(CompleteFrame(f'f{i}',tuple(x),sum(n for _,n in x)) for i,x in enumerate((a,b,va,vb)))
    return g,fs


def run(g,fs,**opts): return cycle(g,fs,AX,AX,'K',(0,1),GRID,**opts)


def test_calibration_reconstruction_and_validation_replay(monkeypatch):
    g,fs=fixture(); q=run(g,fs); bad=run(*fixture(True)); c=q['receipt']
    assert q['status']==bad['status']=='VERIFIED' and q['calibration']==bad['calibration']
    assert all(s=='NECESSARY' for k,s in q['validation'] if k.endswith(':inside'))
    assert all(s=='IMPOSSIBLE' for k,s in bad['validation'] if k.endswith(':inside'))
    import B103_RETAINED_QUANTITATIVE_PROOFS as v
    import B98_QUANTITATIVE_RIVALS as m
    def fail(*a,**k): raise AssertionError('validation search invoked')
    monkeypatch.setattr(v,'classify',fail); monkeypatch.setattr(m,'query',fail); monkeypatch.setattr(m,'prove_box',fail)
    assert run(g,fs,receipt=c)['validation']==q['validation']
    assert run(*fixture(True),receipt=c)['status']=='REFUSED_CHANGED_VALIDATION'


def test_calibration_evidence_and_nomination_cannot_be_forged():
    g,fs=fixture(); q=run(g,fs); c=q['receipt']
    x=replace(fs[0],rows=tuple((r,2*n) for r,n in fs[0].rows),observed_n=2*fs[0].observed_n)
    assert run(g,(x,*fs[1:]),receipt=c)['status']=='REFUSED_CHANGED_CALIBRATION'
    assert run(g,fs,receipt=replace(c,frozen=replace(c.frozen,bands=c.frozen.bands[:-1])))['status']=='REFUSED_CHANGED_CALIBRATION'
    assert run(g,fs,receipt=c,calibration_options={'candidate_cap':1})['status']=='REFUSED_CHANGED_CALIBRATION'
    with pytest.raises(ValueError,match='distinct'): run(g,(*fs[:3],replace(fs[3],name=fs[0].name)))
    with pytest.raises(ValueError,match='denominator'): run(g,(replace(fs[0],observed_n=1),*fs[1:]))
    with pytest.raises(ValueError,match='phase options'): run(g,fs,calibration_options={'left_n':1})


def test_validation_does_not_supply_calibration_blocks_or_rescue_nomination():
    g,fs=fixture(); q=run(g,fs,calibration_options={'work_cap':1})
    assert q['status']=='NO_STABLE_BAND' and q['validation'] is None
    # Validation may use only the science roles, not the calibration block.
    v=tuple(replace(f,rows=tuple(((r[0],r[2],r[3]),n) for r,n in f.rows)) for f in fs[2:])
    assert cycle(g,fs[:2]+v,AX,tuple('CXY'),'K',(0,1),GRID)['status']=='VERIFIED'


def test_exact_actual_retained_calibration_provenance(tmp_path):
    from B08_ECONOMY_FIXTURE import acquire,issue_followup
    from mastra.test_cycle import study
    from mastra.families import Held
    from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
    from B85_RETAINED_CONTEXT_TRANSFER import Correspondence,Request
    from B86_FROZEN_CONTEXT_LAWS import FrozenLaw,LocalClaim
    from B89_REFINEMENT_RIVALS import compile
    from B78_COMPOSITION_TRANSFER import Interval
    ss=[]; roles=('X','Y','P')
    for i in range(4):
        path=tmp_path/f'cal{i}'; path.mkdir(); e=acquire(path,'ALIGNED' if i%2==0 else 'OPPOSED',edition_suffix=f'-B104-{i}')
        s=study(e); cold,_,_=issue_followup(e,targets=tuple('XWYZP')); s.acquired.append(cold); p=s.learn('XWYZP'); e['path'].unlink(); ss.append((s,p,s._scientific_panel(p.axes)))
    s,p,l=ss[0]; dom={k:tuple(dict.fromkeys(r[p.axes.index(k)] for r,n in l[1])) for k in roles+('W',)}
    g=compile(FrozenLaw(('model0','model1'),'generated-premise',('X',),'Y','P',tuple((k,dom[k]) for k in roles),(dom['Y'][1],),(dom['P'][1],),(LocalClaim((dom['X'][0],),'NEGATIVE',Interval(F(-2),F(-2)),()),),F(),()),())['grammar']
    def pair(i,rs):
        a,p,l=ss[i]; b,q,r=ss[i+1]; x=Correspondence(l[0],r[0],tuple((k,k,tuple((v,v) for v in dom[k])) for k in rs),'test-only correspondence'); return a,p.axes,l[0],Request(b,q.axes,x)
    ca=pair(0,roles+('W',)); va=pair(2,roles)
    def run(receipt=None): return receive(*ca,*va,g,'W',dom['W'],GRID,receipt=receipt)
    q=run(); assert q['observed_n']==(16,)*4
    assert q['status'] in ('VERIFIED','NO_STABLE_BAND')
    if q['status']=='VERIFIED': assert run(q['receipt'])['validation']==q['validation']
    with pytest.raises(Held,match='distinct'): receive(*ca,*ca,g,'W',dom['W'],GRID)
    resolver=ss[-1][0].acquired[0]._resolver; resolver.record=replace(resolver.record,currentness='REVOKED')
    with pytest.raises((Held,WorkloadAdmissionError)): run()
