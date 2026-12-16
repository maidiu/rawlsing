from dataclasses import replace
from fractions import Fraction as F
import pytest
from B101_QUANTITATIVE_PROOF_REPLAY import receipt,verify_receipt,certify,verify
from B98_QUANTITATIVE_RIVALS import Claim,Rival,classify
from B100_QUANTITATIVE_INQUIRY import policy
from test_B100_QUANTITATIVE_INQUIRY import fixture
from test_B92_FIXED_DENOMINATOR_FEASIBILITY import build
from test_B88_JOINT_CONTEXT_CONCLUSIONS import fixture as cells


def test_quantitative_contingent_and_settled_receipts(monkeypatch):
    p,_=build(*cells()); w=((0,F(1)),)
    rs=(Rival('positive',(Claim(w,'GT'),)),Rival('large',(Claim(w,'GE',F(3,4)),)),Rival('bounded',(Claim(w,'LE',F(1,2)),)))
    q=classify(p,rs); c=receipt(p,rs,q)
    import B98_QUANTITATIVE_RIVALS as m
    def fail(*a,**k): raise AssertionError('search called')
    monkeypatch.setattr(m,'query',fail); monkeypatch.setattr(m,'prove_box',fail)
    assert verify_receipt(p,rs,c)==(('positive','CONTINGENT'),('large','IMPOSSIBLE'),('bounded','NECESSARY'))
    assert verify_receipt(p,rs,replace(c,proofs=(replace(c.proofs[0],negatives=()),*c.proofs[1:]))) is None
    assert verify_receipt(p,rs,replace(c,proofs=(*c.proofs[:-1],replace(c.proofs[-1],negatives=())))) is None
    assert verify_receipt(p,rs,c,query_cap=1) is None
    assert verify_receipt(p,rs[::-1],c) is None


def test_selected_policy_without_search_or_feasibility(monkeypatch):
    args,opts=fixture(); p=policy(*args,**opts)
    import B98_QUANTITATIVE_RIVALS as m
    import B100_QUANTITATIVE_INQUIRY as a
    import B83_ATTEMPT_AWARE_POLICY as b
    def fail(*a,**k): raise AssertionError('search called')
    monkeypatch.setattr(m,'query',fail); monkeypatch.setattr(m,'prove_box',fail); monkeypatch.setattr(a,'classify',fail); monkeypatch.setattr(a,'_search',fail); monkeypatch.setattr(b,'successor',fail)
    c=certify(p,*args,**opts)['certificate']; assert verify(c,*args,**opts)
    assert (c.best_cost,c.worst_cost)==(1,1)


def test_policy_receipt_tampering():
    args,opts=fixture(); p=policy(*args,**opts); c=certify(p,*args,**opts)['certificate']; t,o,bs=c.proof
    a,l=bs[0]; tag,labels,proofs=l
    i=next(i for i,z in enumerate(proofs) if z.label=='NECESSARY'); z=proofs[i]
    def forged(v): return replace(c,proof=(t,o,((a,(tag,labels,proofs[:i]+(v,)+proofs[i+1:])),*bs[1:])))
    assert not verify(forged(replace(z,negatives=z.negatives[:-1])),*args,**opts)
    assert not verify(forged(replace(z,positive=replace(z.positive,values=(F(999),)))),*args,**opts)
    assert not verify(replace(c,proof=(t,o,((a,('LEAF',labels)),*bs[1:]))),*args,**opts)
    assert not verify(replace(c,proof=(t,o,bs[:-1])),*args,**opts)
    assert not verify(c,*args,proof_options={'query_cap':1},**opts)
    assert certify(p,*args,**{**opts,'node_cap':1})['status']=='HELD'
    with pytest.raises(ValueError,match='no selected guarantee'): certify(policy(*args,**{**opts,'minimum_fraction':F(0)}),*args,**{**opts,'minimum_fraction':F(0)})
