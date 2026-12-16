from dataclasses import replace
from fractions import Fraction as F
import pytest
from B90_REFINEMENT_INQUIRY import policy
from B95_PROOF_BEARING_POLICY_REPLAY import certify,verify
from test_B91_REFINEMENT_POLICY_REPLAY import majority


def test_entire_fixed_policy_replays_without_feasibility_search(monkeypatch):
    p,args,opts=majority(method='FIXED')
    import B92_FIXED_DENOMINATOR_FEASIBILITY as b
    import B93_REFINEMENT_ASSESSMENT as a
    import B90_REFINEMENT_INQUIRY as i
    def fail(*a,**kw): raise AssertionError('scientific or policy search invoked')
    monkeypatch.setattr(b,'query',fail); monkeypatch.setattr(b,'prove_box',fail); monkeypatch.setattr(a,'classify',fail); monkeypatch.setattr(i,'_search',fail)
    q=certify(p,*args,**opts); assert q['status']=='CERTIFIED' and q['fixed_leaves']>1 and q['exhaustive_leaves']==0
    c=q['certificate']; assert (c.best_cost,c.worst_cost)==(2,3) and verify(c,*args,**opts)


def test_trillion_fixed_proof_rejects_missing_exclusion_and_forged_witness():
    _,args,opts=majority(); g,n,_,_,axes=args; N=10**12
    args=(g,n,[((0,0,0),N),((0,1,0),N),((0,1,None),N)],[((0,0,0),N),((0,1,1),N)],axes)
    opts.update(left_n=3*N,right_n=2*N,depth=0,method='FIXED'); p=policy(*args,**opts)
    c=certify(p,*args,**opts)['certificate']; t,labels,proofs=c.proof
    assert t=='FIXED_LEAF' and verify(c,*args,**opts) and c.worst_cost==0
    j=next(i for i,q in enumerate(proofs) if q.label=='NECESSARY'); z=proofs[j]
    def altered(v): return replace(c,proof=(t,labels,proofs[:j]+(v,)+proofs[j+1:]))
    assert not verify(altered(replace(z,negatives=z.negatives[:-1])),*args,**opts)
    assert not verify(altered(replace(z,positive=replace(z.positive,witness=(N+1,)))),*args,**opts)
    bad=replace(z.negatives[0],requirements=z.positive.requirements)
    assert not verify(altered(replace(z,negatives=(bad,*z.negatives[1:]))),*args,**opts)
    assert not verify(replace(c,proof=('LEAF',labels)),*args,**opts)


def test_auto_fallback_qualified_and_distinguished():
    _,args,opts=majority(); g,n,_,_,axes=args
    args=(g,n,[((None,0,0),2)],[((0,0,0),2)],axes); opts.update(left_n=2,right_n=2,depth=0,method='AUTO')
    p=policy(*args,**opts); assert p['root']['status']=='STOP' and p['root']['assessment']['backend']=='EXHAUSTIVE'
    r=certify(p,*args,**opts); assert r['fixed_leaves']==0 and r['exhaustive_leaves']==1
    assert verify(r['certificate'],*args,**opts)
    assert not verify(r['certificate'],*args,**{**opts,'method':'FIXED'})


def test_policy_and_proof_caps_and_attempt_coverage_preserved():
    p,args,opts=majority(method='FIXED'); c=certify(p,*args,**opts)['certificate']; t,o,bs=c.proof
    assert not verify(replace(c,proof=(t,o,bs[:-1])),*args,**opts)
    assert not verify(c,*args,proof_options={'query_cap':1},**opts)
    assert certify(p,*args,**{**opts,'node_cap':1})['status']=='HELD'
    with pytest.raises(ValueError,match='no selected guarantee'): certify(policy(*args,**{**opts,'minimum_fraction':F(0)}),*args,**{**opts,'minimum_fraction':F(0)})
