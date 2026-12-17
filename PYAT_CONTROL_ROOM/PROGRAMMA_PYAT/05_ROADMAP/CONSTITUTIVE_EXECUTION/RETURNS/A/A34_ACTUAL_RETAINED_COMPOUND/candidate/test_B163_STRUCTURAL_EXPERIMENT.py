from dataclasses import replace
from itertools import product
import random
import pytest
from B163_STRUCTURAL_EXPERIMENT import Arm, Experiment, Design, _validate, _kernel, _packages


def ev(e, values):
    if e[0] == 'node': return values[e[1]]
    if e[0] == 'const': return e[1]
    if e[0] == 'not': return not ev(e[1], values)
    return (ev(e[1], values) and ev(e[2], values)) if e[0] == 'and' else (ev(e[1], values) or ev(e[2], values))


def models():
    # Both baseline models allow a conflicted observation of outcome.
    # Two arms produce identical single-arm marginals but different joint vectors.
    return (('same', ('x', 'latent'), (('out', ('node', 'latent')),), (('outcome', 'out'),)),
            ('switch', ('x', 'latent'), (('out', ('or', ('and', ('node', 'x'), ('not', ('node', 'latent'))),
                                                               ('and', ('not', ('node', 'x')), ('node', 'latent')))),), (('outcome', 'out'),)))


def design():
    arms = (Arm('same', 'x', 'qualified common intervention'), Arm('switch', 'x', 'qualified common intervention'))
    experiments = tuple(Experiment(k, v, ('outcome',), arms, 'hypothetical matched intervention') for k, v in (('low', False), ('high', True)))
    d = Design('record', experiments, 'same exogenous inputs across both hypothetical arms')
    return d, (d, *experiments, *arms)


def run(ms, d, labels=None, **kw):
    return _kernel(ms, labels or {'outcome': 'CONFLICTED'}, d, evaluate=ev, hold=ValueError,
                   work_cap=kw.get('work_cap', 10000), row_cap=kw.get('row_cap', 1000))


def test_joint_experiment_discriminates_when_single_arms_do_not():
    d, ad = design(); ms = models()
    _validate(d, ms, {'outcome'}, ad, ValueError)
    support, assignments, _ = run(ms, d)
    assert assignments == 8
    assert {v for v, _ in support[0][2]} == {((False,), (False,)), ((True,), (True,))}
    assert {v for v, _ in support[1][2]} == {((False,), (True,)), ((True,), (False,))}
    assert _packages(support, d.experiments) == ((('same', 'switch', (('low', 'high'),)),), (('low', 'high'),))


def test_exclusive_baseline_evidence_and_unknown_do_not_collapse_inputs():
    d, _ = design(); ms = models()
    a, _, _ = run(ms, d, {'outcome': 'SUPPORTED_ONLY'})
    assert [x[1] for x in a] == [2, 2]
    b, _, _ = run(ms, d, {'outcome': 'UNRESOLVED'})
    assert [x[1] for x in b] == [4, 4]
    assert _packages((a[0], ('incompatible', 0, ())), d.experiments) == ((), ())


def test_intervention_on_intermediate_node_propagates_descendants():
    ms = (('same', ('x',), (('middle', ('node', 'x')), ('out', ('not', ('node', 'middle')))), (('outcome', 'out'),)),
          ('switch', ('x',), (('middle', ('node', 'x')), ('out', ('node', 'middle'))), (('outcome', 'out'),)))
    arms = (Arm('same', 'middle', 'qualified'), Arm('switch', 'middle', 'qualified'))
    e = Experiment('force', True, ('outcome',), arms, 'conditional')
    d = Design('record', (e,), 'qualified')
    s, _, _ = run(ms, d)
    assert _packages(s, d.experiments)[1] == (('force',),)
    assert s[0][2][0][0] == ((False,),) and s[1][2][0][0] == ((True,),)


def test_exact_mapping_admission_and_caps():
    d, ad = design(); ms = models()
    for x in (d, d.experiments[0], d.experiments[0].arms[0]):
        with pytest.raises(ValueError): _validate(d, ms, {'outcome'}, tuple(y for y in ad if y != x), ValueError)
    bad = replace(d.experiments[0].arms[0], node='invented')
    e = replace(d.experiments[0], arms=(bad, d.experiments[0].arms[1]))
    v = replace(d, experiments=(e,))
    with pytest.raises(ValueError): _validate(v, ms, {'outcome'}, (*ad, bad, e, v), ValueError)
    for kw in ({'work_cap': 1}, {'row_cap': 1}):
        with pytest.raises(ValueError, match='unsearched'): run(ms, d, **kw)


def test_100_random_finite_models_match_independent_truth_table_oracle():
    rng = random.Random(163); d, _ = design()
    for _ in range(100):
        tables = tuple(tuple(bool(rng.randrange(2)) for _ in range(4)) for _ in range(2))
        # Build expressions in disjunctive normal form from independently sampled truth tables.
        def expression(table):
            e = ('const', False)
            for (x, y), yes in zip(product((False, True), repeat=2), table):
                if yes:
                    term = ('and', ('node', 'x') if x else ('not', ('node', 'x')),
                            ('node', 'latent') if y else ('not', ('node', 'latent')))
                    e = ('or', e, term)
            return e
        ms = tuple((n, ('x', 'latent'), (('out', expression(t)),), (('outcome', 'out'),)) for n, t in zip(('same', 'switch'), tables))
        s, _, _ = run(ms, d)
        for (_, fits, rows), t in zip(s, tables):
            assert fits == 4
            assert {v for v, _ in rows} == {((t[y],), (t[2+y],)) for y in (0, 1)}
        expected = []
        for subset in ((0,), (1,), (0, 1)):
            p = [{tuple(t[2*i+y] for i in subset) for y in (0, 1)} for t in tables]
            if p[0].isdisjoint(p[1]) and not any(set(a) <= set(subset) for a in expected): expected.append(subset)
        assert _packages(s, d.experiments)[1] == tuple(tuple(d.experiments[i].key for i in q) for q in expected)
