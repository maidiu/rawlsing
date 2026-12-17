from dataclasses import replace
from itertools import product
import random
import pytest
from B163_STRUCTURAL_EXPERIMENT import Plan, _kernel
from B164_STRUCTURAL_RECEIVING import Binding, Receipt, _bind, _contract
from test_B163_STRUCTURAL_EXPERIMENT import design, models, ev


def fixture():
    d, ad = design()
    support, assignments, visits = _kernel(models(), {'outcome': 'CONFLICTED'}, d,
        evaluate=ev, hold=ValueError, work_cap=10000, row_cap=1000)
    p = Plan(d, 'baseline', support, (), (), assignments, visits, 1024, 32768, 10000, 1000, 'conditional', 'plan')
    bindings = tuple(Binding(k, 'outcome', k+' receipt', 'independent measured correspondence') for k in ('low', 'high'))
    r = Receipt(p.identity, 'receiving inquiry', 'receiving snapshot', 'observation', ('low', 'high'), bindings, 'same assignment interpretation')
    return p, r, (*bindings, r)


def evaluate(p, r, labels, ad):
    readings = _bind(p, r, labels, ad, ValueError)
    return _contract(p.outcome_support, readings)


def test_two_joint_receipts_select_conditionally_without_marginal_fabrication():
    p, r, ad = fixture()
    c, live, status = evaluate(p, r, {'low receipt': 'SUPPORTED_ONLY', 'high receipt': 'COUNTERSUPPORTED_ONLY'}, ad)
    assert live == ('switch',) and status == 'ONE_REMAINING_WITHIN_DESIGN'
    assert c[0][-1] == 'RECEIVED_OUTCOME_INCOMPATIBLE' and c[1][3] == 1
    assert c[1][4][0][0] == ((True,), (False,))
    assert c[1][1] == 4 and c[1][2] == 2  # baseline assignments differ from vector count


def test_conflict_and_unknown_do_not_discriminate_as_negative_facts():
    p, r, ad = fixture()
    for other in ('UNRESOLVED', 'CONFLICTED'):
        c, live, status = evaluate(p, r, {'low receipt': 'SUPPORTED_ONLY', 'high receipt': other}, ad)
        assert live == ('same', 'switch') and status == 'MULTIPLE_REMAIN_WITHIN_DESIGN'
        assert [x[3] for x in c] == [1, 1]
    c, live, _ = evaluate(p, r, {'low receipt': 'CONFLICTED', 'high receipt': 'UNRESOLVED'}, ad)
    assert [x[3] for x in c] == [2, 2]


def test_exact_selected_subset_and_binding_admission():
    p, r, ad = fixture()
    sub = replace(r, experiments=('low',), bindings=r.bindings[:1])
    assert evaluate(p, sub, {'low receipt': 'SUPPORTED_ONLY'}, (*ad, sub))[1] == ('same', 'switch')
    labels = {'low receipt': 'SUPPORTED_ONLY', 'high receipt': 'SUPPORTED_ONLY'}
    for item in (r, *r.bindings):
        with pytest.raises(ValueError): evaluate(p, r, labels, tuple(x for x in ad if x != item))
    for bad in (replace(r, plan='foreign'), replace(r, experiments=('new',)), replace(r, joint_warrant=''),
                replace(r, bindings=(r.bindings[0], r.bindings[0]))):
        with pytest.raises(ValueError): evaluate(p, bad, labels, (*ad, bad))
    with pytest.raises(ValueError): evaluate(p, r, {'low receipt': 'INVALID', 'high receipt': 'UNRESOLVED'}, ad)


def test_all_defeated_and_baseline_incompatible_distinguished():
    p, r, ad = fixture()
    readings = _bind(p, r, {'low receipt': 'SUPPORTED_ONLY', 'high receipt': 'SUPPORTED_ONLY'}, ad, ValueError)
    defeated = _contract((p.outcome_support[1], ('already impossible', 0, ())), readings)
    assert defeated[1:] == ((), 'ALL_MODELED_MECHANISMS_DEFEATED')
    assert defeated[0][1][-1] == 'BASELINE_INCOMPATIBLE'
    assert _contract((('already impossible', 0, ()),), readings)[2] == 'NO_INITIAL_COMPATIBLE_MECHANISM'


def test_100_random_joint_vector_contractions_match_independent_oracle():
    p, r, ad = fixture(); rng = random.Random(164)
    grades = ('SUPPORTED_ONLY', 'COUNTERSUPPORTED_ONLY', 'UNRESOLVED', 'CONFLICTED')
    for _ in range(100):
        support = tuple((n, 4, tuple((v, ()) for v in product(((False,), (True,)), repeat=2) if rng.randrange(2))) for n in ('a','b'))
        support = tuple((n, 4 if rows else 0, rows) for n, _, rows in support)
        labels = dict(zip(('low receipt','high receipt'), (rng.choice(grades),rng.choice(grades))))
        readings = _bind(p, r, labels, ad, ValueError)
        c, live, _ = _contract(support, readings)
        expected = tuple((n, tuple((v,w) for v,w in rows if all(label in grades[2:] or v[i][0] == (label == grades[0]) for i,label in enumerate(labels.values())))) for n,_,rows in support)
        assert tuple((n, rows) for n, _, _, _, rows, _ in c) == expected
        assert live == tuple(n for n, rows in expected if rows)
