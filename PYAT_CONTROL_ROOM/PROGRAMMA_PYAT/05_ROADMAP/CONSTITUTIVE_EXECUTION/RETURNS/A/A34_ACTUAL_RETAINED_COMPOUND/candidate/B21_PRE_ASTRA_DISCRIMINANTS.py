"""CEI-B21 finite independent mathematical discriminants.

Sourcefree only. The actual I03/S04 witness is the pinned inherited _ready()
fixture, not an original survey. The compact representation below is a
research comparison AFTER verified dense receipt, not a source admission
adapter, a production ABI, an owner patch, or a proposed second store.
Run with PYTHONPATH=<exact A17 source preimages> python -m pytest -q -s <file>.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import comb
import json


def compositions(n, k):
    if k == 1:
        yield (n,)
    else:
        for i in range(n + 1):
            for rest in compositions(n - i, k - 1):
                yield (i,) + rest


def projection(rows, axes, given=None):
    given = given or {}
    out = Counter()
    for cell, n in rows.items():
        if n and all(cell[i] == x for i, x in given.items()):
            out[tuple(cell[i] for i in axes)] += n
    return dict(out)


def actual_counts(workspace, axes, given=None):
    from rawlsing_next.pre553_s04_general_joint_algebra import S04Projection
    p = workspace.query(S04Projection(tuple(axes), given or {})).material()
    return p, {tuple(c['output_states']): c['raw_count'] for c in p['complete_output_cells']}


def test_nary_identification_and_decision_discrimination():
    from rawlsing_next.tests.test_pre553_s04_general_joint_algebra import _ready
    _, _, _, a = _ready(parity=0, tag='B21-PARITY')
    _, _, _, b = _ready(parity=1, tag='B21-ANTIPARITY')
    cells = tuple(product(('0', '1'), repeat=3))
    pairs = tuple(combinations(range(3), 2))
    margins = {p: actual_counts(a, p)[1] for p in pairs}
    assert all(actual_counts(b, p)[1] == margins[p] for p in pairs)
    # The entire finite-frame integer feasible family, NOT a reconstructed
    # respondent joint, conditional on an explicitly common 4-case frame.
    worlds = [dict(zip(cells, xs)) for xs in compositions(4, 8)]
    assert len(worlds) == comb(11, 7) == 330
    feasible = [w for w in worlds if all(
        projection(w, p) == {k: v for k, v in margins[p].items() if v}
        for p in pairs)]
    assert len(feasible) == 2
    observed = [actual_counts(w, (0, 1, 2))[1] for w in (a, b)]
    assert all(w in feasible for w in observed)
    def risk(w):
        den = sum(v for c, v in w.items() if c[:2] == ('1', '1'))
        return F(w['1', '1', '1'], den)
    assert sorted(map(risk, feasible)) == [F(0), F(1)]
    # Threshold 1/2 is unresolved. Another unary/pair measurement cannot
    # distinguish these two laws, but the exact target event can.
    for k in (1, 2):
        for axes in combinations(range(3), k):
            assert projection(feasible[0], axes) == projection(feasible[1], axes)
    assert {w['1', '1', '1'] for w in feasible} == {0, 1}
    assert {risk(w) >= F(1,2) for w in feasible} == {False, True}
    # The inconsistency case: every separately declared pair law is feasible,
    # all one-axis margins agree, but there is no common triple. An exact
    # pointwise separating certificate: at most 2 of 3 binary pairs disagree.
    anti = {('0','1'):2, ('1','0'):2}
    assert all(any(projection(w,p) == anti for w in worlds) for p in pairs)
    assert max(sum(c[i] != c[j] for i,j in pairs) for c in cells) == 2
    assert not any(all(projection(w,p) == anti for p in pairs) for w in worlds)
    print('nary integer worlds=330 compatible=2 conditional=0..1 decision unresolved;'
          ' actual I03/S04 resolves; three individually feasible anticorrelated pairs jointly infeasible;'
          ' certificate sum(P(pair differs))<=2 < 3')


def test_sparse_exact_projection_after_qualified_receipt():
    from dataclasses import replace
    from rawlsing_next.pre553_empirical_objects import EmpiricalFact
    from rawlsing_next.pre553_s04_observed_research import receive_s04_i03_research, MAX_CELLS
    from rawlsing_next.pre553_s04_general_joint_algebra import S04GeneralJointWorkspace
    from rawlsing_next.tests.test_pre553_s04_general_joint_algebra import _ready
    comparisons = 0
    for parity in (0,1):
        q, ex, k, w = _ready(parity=parity, tag=f'B21-SPARSE-{parity}')
        m = k.material()
        assert m['state'] == 'SUPPORTED_SAMPLE_DESCRIPTIVE'
        domains = tuple(map(tuple, m['target_domains']))
        positive = {tuple(c['cell']): c['raw_count'] for c in m['complete_cells'] if c['raw_count']}
        assert len(positive) == 4 and len(m['complete_cells']) == 8
        assert sum(positive.values()) == m['raw_fully_resolved_joint_n'] == 4
        # Domain and exact source receipt remain necessary; zero-default is
        # lawful only because this specific input was exhaustively qualified.
        for arity in range(4):
            for axes in permutations(range(3), arity):
                other = [i for i in range(3) if i not in axes]
                for choice in product((None, '0', '1'), repeat=len(other)):
                    cond = {i:v for i,v in zip(other,choice) if v is not None}
                    actual, dense = actual_counts(w, axes, cond)
                    sparse = projection(positive, axes, cond)
                    n = sum(sparse.values())
                    reconstructed = {x:sparse.get(x,0) for x in product(*(domains[i] for i in axes))}
                    assert dense == reconstructed
                    assert actual['raw_selected_full_case_n'] == n
                    for row in actual['complete_output_cells']:
                        count = reconstructed[tuple(row['output_states'])]
                        expected = F(count,n) if n else None
                        frac = row['raw_fraction_of_selected_full_cases']
                        assert (None if frac is None else F(*frac['$exact_fraction'])) == expected
                        assert row['cell_state'] == ('OBSERVED_POSITIVE' if count else
                            'OBSERVED_ZERO_IN_SUPPORTED_RISK_SET' if n else 'ZERO_WITHIN_RESOLVED_FULL_CASES')
                    comparisons += 1
        # Explicit negative: upstream held is not an empty sparse support.
        fact = ex.facts[0]
        low = EmpiricalFact(typed_state='LOW_SUPPORT',
            authority_snapshot_refs=fact.authority_snapshot_refs,
            dependency_refs=fact.dependency_refs,
            producer_replay_locator_or_reference_root=fact.producer_replay_locator_or_reference_root,
            **dict(fact.semantic_fields))
        held = receive_s04_i03_research(query=q, execution=replace(ex,facts=(low,)))
        held_w = S04GeneralJointWorkspace(knowledge=held, expected_knowledge_ref=held.ref)
        p, counts = actual_counts(held_w,(0,))
        assert p['state'] == 'UPSTREAM_SCIENCE_OR_SOURCE_HELD' and not counts
        assert p['raw_selected_full_case_n'] is None
    assert MAX_CELLS == 16384
    assert 2**14 == MAX_CELLS < 2**15
    print('exact dense-to-positive projection parity',comparisons,'queries; held is not zero;'
          ' incumbent S04 cap',MAX_CELLS,'; 15 binary domains',2**15,'cells')


def test_observation_completion_and_temporal_nonidentification():
    # Six eligible source-frame members: three known yes, one no, two
    # unresolved. One separately routed-out member is NOT in this estimand.
    completed = [F(3+sum(x),6) for x in product((0,1),repeat=2)]
    assert (min(completed),max(completed)) == (F(1,2),F(5,6))
    observed = (1, 1, 1, 0, None, None)
    resolved = [x for x in observed if x is not None]
    assert F(sum(resolved), len(resolved)) == F(3,4)  # not population estimate
    # A separate exact, closed-cohort two-time hypothetical. Cross-sectional
    # margins alone cannot identify a linked transition. This is NOT an
    # assertion of a common cohort for any pair of actual waves.
    cells = ((0,0),(0,1),(1,0),(1,1))
    possible = [dict(zip(cells, c)) for c in compositions(4,4)]
    compatible = [w for w in possible if w[1,0]+w[1,1]==2 and w[0,1]+w[1,1]==3]
    turnover = [F(w[0,1]+w[1,0],4) for w in compatible]
    assert sorted(turnover) == [F(1,4),F(3,4)]
    equal = [w for w in possible if w[1,0]+w[1,1]==2 and w[0,1]+w[1,1]==2]
    assert min(F(w[0,1]+w[1,0],4) for w in equal)==0
    assert max(F(w[0,1]+w[1,0],4) for w in equal)==1
    print('eligible-frame completion 1/2..5/6 vs resolved-case 3/4;'
          ' endpoint 1/2→3/4 permits turnover 1/4..3/4; equal endpoints permit 0..1')


def test_joint_material_feasibility_and_renewal_are_not_empirical_weights():
    # Both persons individually eligible, but at most one unit exists now.
    # A separately specified independent replenishment controls next period.
    local = ((0,1),(0,1))
    independent_product = list(product(*local))
    feasible_now = [x for x in independent_product if sum(x)<=1]
    assert len(feasible_now)==3 and (1,1) not in feasible_now
    assert all({x[i] for x in feasible_now} == {0,1} for i in (0,1))
    def possible_next(first, renewal):
        stock=1-first+renewal
        return tuple(x for x in (0,1) if x<=stock)
    assert possible_next(1,0)==(0,) and possible_next(1,1)==(0,1)
    # Identical marginal opportunity sets are not a probability measure or
    # evidence of actual selection/household/partner association.
    print('individual options identical; 4 product combinations vs 3 feasible;'
          ' independent renewal changes second action feasibility without survey change')
