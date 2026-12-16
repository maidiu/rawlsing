from dataclasses import replace
from itertools import product
from B92_FIXED_DENOMINATOR_FEASIBILITY import query,verify as verify_query,classify
from B96_FIXED_ASSESSMENT_RECEIPTS import extract,verify
from test_B92_FIXED_DENOMINATOR_FEASIBILITY import build
from test_B88_JOINT_CONTEXT_CONCLUSIONS import fixture
import pytest


def test_stable_variable_identity_under_row_permutation_and_splitting():
    a,b=fixture(); a.append(((0,1,0,None),2))
    p,_=build(a,b); q,_=build(a[::-1],b[::-1]); r,_=build(a[:-1]+[(a[-1][0],1)]*2,b)
    assert p==q==r
    for signs in product(('POSITIVE','NEGATIVE','ZERO','UNDEFINED'),repeat=2):
        assert verify_query(q,query(p,tuple(enumerate(signs))))


def test_contingent_and_impossible_receipts_replay_without_search(monkeypatch):
    p,_=build(*fixture()); a=classify(p); c=extract(p,a)
    def fail(*a,**kw): raise AssertionError('search invoked')
    import B92_FIXED_DENOMINATOR_FEASIBILITY as kernel
    monkeypatch.setattr(kernel,'query',fail); monkeypatch.setattr(kernel,'prove_box',fail)
    assert verify(p,c)==tuple((r.name,s) for r,s,_,_ in a['classification'])
    assert [x.label for x in c.proofs]==['CONTINGENT','CONTINGENT','IMPOSSIBLE']


def test_contingent_needs_opposing_witness_and_exact_problem():
    p,_=build(*fixture()); c=extract(p,classify(p)); z=c.proofs[0]
    def changed(v): return replace(c,proofs=(v,*c.proofs[1:]))
    assert verify(p,changed(replace(z,negatives=()))) is None
    assert verify(p,changed(replace(z,negatives=(z.positive,)))) is None
    assert verify(p,changed(replace(z,label='NECESSARY'))) is None
    assert verify(p,changed(replace(z,positive=replace(z.positive,witness=(2,))))) is None
    a,b=fixture(); a.append(((0,0,1,None),1)); q,_=build(a,b)
    assert verify(q,c) is None and verify(p,c,query_cap=1) is None


def test_necessary_and_held_distinct():
    a,b=fixture(); a=[(tuple(0 if v is None else v for v in row),n) for row,n in a]
    p,_=build(a,b); q=classify(p); c=extract(p,q)
    assert verify(p,c)==tuple((r.name,s) for r,s,_,_ in q['classification'])
    i=next(i for i,z in enumerate(c.proofs) if z.label=='NECESSARY'); z=c.proofs[i]
    assert verify(p,replace(c,proofs=c.proofs[:i]+(replace(z,negatives=z.negatives[:-1]),)+c.proofs[i+1:])) is None
    with pytest.raises(ValueError,match='complete'): extract(p,classify(p,query_cap=1))
