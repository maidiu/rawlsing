"""Actual Study local custody: fresh, retained, no-job, failed learn and postcheck."""
from dataclasses import replace
from fractions import Fraction as F

import pytest

from B08_ECONOMY_FIXTURE import acquire, issue_followup
from mastra.custody import CustodyChanged, LocalState
from mastra.families import Held, Range
from mastra.rivals import _receive
from mastra.test_cycle import study


def actual_study(tmp_path):
    e = acquire(tmp_path, 'ALIGNED')
    s = study(e)
    s.learn('XWYZ')
    s.learn('XWPQ')
    q, *_ = s.propose()
    return e, s, q.axes


def test_actual_receive_fresh_retained_and_no_job(tmp_path):
    e, s, request = actual_study(tmp_path)
    before_panels = dict(s.panels)
    before_products = tuple(s.acquired)
    seen = []

    assert s.project(request)['answer'] is None
    assert _receive(s, request, None) == (False, 0)
    assert s.calls == 0 and tuple(s.acquired) == before_products and s.panels == before_panels

    def issue(axes):
        seen.append(axes)
        return issue_followup(e, targets=axes)[0]

    assert _receive(s, request, issue) == (True, 1)
    assert seen == [request] and s.calls == 1 and request in s.panels
    retained_products = tuple(s.acquired)
    retained_panels = dict(s.panels)

    def forbidden(_):
        raise AssertionError('retained projection must not call issuer')

    assert _receive(s, request, forbidden) == (True, 0)
    assert s.calls == 1 and tuple(s.acquired) == retained_products and s.panels == retained_panels


def test_actual_receive_issuer_mutation_restores_local_state_not_external(tmp_path):
    e, s, request = actual_study(tmp_path)
    original_meanings = dict(s.meanings)
    original_products = tuple(s.acquired)
    original_panels = dict(s.panels)
    external = {'count': 0}
    s.external = external
    calls = []

    def mutating(axes):
        calls.append(axes)
        s.external['count'] += 1
        s.meanings['Y'] = replace(s.meanings['Y'], edition='mutated-by-issuer')
        return issue_followup(e, targets=axes)[0]

    with pytest.raises(Held, match='changed Study custody'):
        _receive(s, request, mutating)
    assert calls == [request] and s.calls == 1
    assert s.meanings == original_meanings and s.meanings['Y'].edition != 'mutated-by-issuer'
    assert tuple(s.acquired) == original_products and s.panels == original_panels
    assert s.external is external and external['count'] == 1


def test_actual_receive_issuer_exception_restores_local_and_uncharged_unknown(tmp_path):
    e, s, request = actual_study(tmp_path)
    original_meanings = dict(s.meanings)
    original_products = tuple(s.acquired)
    external = {'count': 0}
    s.external = external

    def failing(axes):
        s.external['count'] += 1
        s.meanings['Y'] = replace(s.meanings['Y'], edition='failed-before-return')
        raise RuntimeError('issuer failed before return')

    with pytest.raises(RuntimeError, match='issuer failed before return'):
        _receive(s, request, failing)
    assert s.calls == 0 and tuple(s.acquired) == original_products
    assert s.meanings == original_meanings
    assert s.external is external and external['count'] == 1


def test_actual_receive_failed_learn_restores_and_charges_returned_call(tmp_path, monkeypatch):
    e, s, request = actual_study(tmp_path)
    original_meanings = dict(s.meanings)
    original_refs = dict(s.refs)
    original_products = tuple(s.acquired)
    original_panels = dict(s.panels)

    def failing_learn(axes):
        s.refs.pop('P')
        s.meanings['Y'] = replace(s.meanings['Y'], edition='failed-after-adoption')
        s.panels['unadmitted'] = None
        s.acquired.append(object())
        raise RuntimeError('learn failed after returned evidence')

    monkeypatch.setattr(s, 'learn', failing_learn)
    with pytest.raises(RuntimeError, match='learn failed after returned evidence'):
        _receive(s, request, lambda axes: issue_followup(e, targets=axes)[0])
    assert s.calls == 1 and tuple(s.acquired) == original_products
    assert s.meanings == original_meanings and s.refs == original_refs and s.panels == original_panels


def test_local_state_restores_nested_aliases_records_and_counters(tmp_path):
    _, s, _ = actual_study(tmp_path)
    meanings_alias = s.meanings
    panel = s.panels[('X', 'W', 'Y', 'Z')]
    scores_alias = panel.scores
    forecast = scores_alias['Y']
    pattern = forecast.best
    counts_alias = pattern.counts
    key = next(iter(counts_alias))
    bucket = counts_alias[key]
    reading = s.meanings['Y']
    originals = (reading.edition, forecast.gain, dict(bucket), tuple(s.findings))

    state = LocalState(s)
    meanings_alias['Y'] = replace(reading, edition='replaced')
    object.__setattr__(reading, 'edition', 'in-place-record')
    scores_alias['Y'] = replace(forecast, gain=F(0))
    bucket['"0"'] += 7
    s.findings.append('bogus')
    s.panels['bogus'] = None
    s.calls = 89
    assert not state.unchanged()

    state.restore(returned=2)
    assert s.meanings is meanings_alias and s.meanings['Y'] is reading
    assert s.meanings['Y'].edition == originals[0]
    assert s.panels[('X', 'W', 'Y', 'Z')] is panel and panel.scores is scores_alias
    assert scores_alias['Y'] is forecast and forecast.best is pattern
    assert forecast.gain == originals[1] and pattern.counts is counts_alias
    assert pattern.counts[key] is bucket and dict(bucket) == originals[2]
    assert tuple(s.findings) == originals[3] and 'bogus' not in s.panels
    assert s.calls == 2


def test_local_state_cap_refuses_before_issuer_and_keeps_economy(tmp_path):
    e, s, request = actual_study(tmp_path)
    original_calls = s.calls
    original_products = tuple(s.acquired)

    with pytest.raises(CustodyChanged, match='local scientific custody snapshot cap'):
        LocalState(s, node_cap=1)

    def forbidden(_):
        raise AssertionError('cap refusal must precede issuer')

    from mastra.custody import guarded_receive
    with pytest.raises(CustodyChanged, match='local scientific custody snapshot cap'):
        guarded_receive(s, request, forbidden, held=Held, custody_hold=CustodyChanged, node_cap=1)
    assert s.calls == original_calls and tuple(s.acquired) == original_products


def test_actual_study_investigate_postadoption_failure_restores_local_custody(tmp_path, monkeypatch):
    e, s, request = actual_study(tmp_path)
    q = next(x for x in s.propose() if x.axes == request)
    original_products = tuple(s.acquired)
    original_panels = dict(s.panels)
    original_meanings = dict(s.meanings)
    original_refs = dict(s.refs)
    seen = []

    def bad_learn(axes):
        seen.append(axes)
        s.refs.pop('P')
        s.meanings['Y'] = replace(s.meanings['Y'], edition='postadoption-failure')
        s.panels[request] = None
        s.acquired.append(object())
        raise RuntimeError('post-adoption learn failure')

    monkeypatch.setattr(s, 'learn', bad_learn)
    with pytest.raises(RuntimeError, match='post-adoption learn failure'):
        s.investigate(q, issuer=lambda axes: issue_followup(e, targets=axes)[0])
    assert seen and s.calls == 1
    assert tuple(s.acquired) == original_products and s.panels == original_panels
    assert s.meanings == original_meanings and s.refs == original_refs


def test_actual_study_investigate_fresh_retained_and_no_job(tmp_path):
    e, s, request = actual_study(tmp_path)
    q = next(x for x in s.propose() if x.axes == request)
    assert isinstance(s.investigate(q), Range) and s.calls == 0 and not s.acquired

    seen = []

    def issue(axes):
        seen.append(axes)
        return issue_followup(e, targets=axes)[0]

    fresh = s.investigate(q, issuer=issue)
    assert seen == [request] and s.calls == 1 and request in s.panels
    assert fresh.receipt.ref == s.panels[request].receipt.ref

    def forbidden(_):
        raise AssertionError('retained investigate must not call issuer')

    retained = s.investigate(q, issuer=forbidden)
    assert s.calls == 1 and retained.receipt.ref == fresh.receipt.ref
