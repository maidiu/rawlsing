"""Generated universal structural abduction, intervention and rival-account court."""
from pathlib import Path
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import (
    Entity, Source, EvidenceFabric, observe, canonical,
)
from UNIVERSAL_STRUCTURAL_EXPLANATION import (
    Equation, StructuralAccount, ExplanationSet, OutcomeBounds,
    abduce, intervention_bounds, entity_observations, account_from_observations,
)


def wet_account(name='coupled-moisture'):
    return StructuralAccount(
        name,
        (('rain', ('yes', 'no')), ('sprinkler', ('on', 'off')),
         ('wet', ('wet', 'dry')), ('alarm', ('ring', 'silent'))),
        (Equation('wet', ('rain', 'sprinkler'), (
            (('yes', 'on'), 'wet'), (('yes', 'off'), 'wet'),
            (('no', 'on'), 'wet'), (('no', 'off'), 'dry'))),
         Equation('alarm', ('wet',), ((('wet',), 'ring'), (('dry',), 'silent')))),
        'generated physical mechanism test')


def rival_account():
    return StructuralAccount(
        'rain-only-account',
        (('rain', ('yes', 'no')), ('sprinkler', ('on', 'off')),
         ('wet', ('wet', 'dry')), ('alarm', ('ring', 'silent'))),
        (Equation('wet', ('rain',), ((('yes',), 'wet'), (('no',), 'dry'))),
         Equation('alarm', ('wet',), ((('wet',), 'ring'), (('dry',), 'silent')))),
        'generated rival mechanism test')


def test_abduction_finds_all_compatible_exogenous_worlds_and_marks_contradiction():
    a = wet_account()
    result = abduce(a, {'wet': 'wet'})
    assert result== ExplanationSet(a.id, result.compatible_exogenous, 4, True, 'COMPATIBLE_WORLDS')
    assert result.worlds_checked == 4
    worlds = {frozenset(w) for w in result.compatible_exogenous}
    assert worlds == {
        frozenset((('rain', canonical('yes')), ('sprinkler', canonical('on')))),
        frozenset((('rain', canonical('yes')), ('sprinkler', canonical('off')))),
        frozenset((('rain', canonical('no')), ('sprinkler', canonical('on')))),
    }
    contradiction = abduce(a, {'wet': 'wet', 'alarm': 'silent'})
    assert contradiction.status == 'INCOMPATIBLE'
    assert contradiction.complete and contradiction.compatible_exogenous == ()
    bounded = abduce(a, {'wet': 'wet'}, max_worlds=1)
    assert bounded.complete is False
    assert bounded.status == 'BOUNDED_SEARCH_INCOMPLETE'
    assert bounded.worlds_checked == 1


def test_intervention_bounds_differ_between_rival_structural_accounts():
    a, b = wet_account(), rival_account()
    background = {'wet': 'wet'}
    do_off = {'sprinkler': 'off'}
    left = intervention_bounds(a, background, do_off, 'wet')
    right = intervention_bounds(b, background, do_off, 'wet')
    assert left.complete and right.complete
    assert left.status == right.status == 'EXACT_COMPATIBLE_WORLDS'
    assert dict(left.counts) == {canonical('dry'): 1, canonical('wet'): 2}
    assert left.possible_values == tuple(sorted((canonical('dry'), canonical('wet'))))
    assert dict(right.counts) == {canonical('wet'): 2}
    assert right.possible_values == (canonical('wet'),)
    assert set(left.possible_values) != set(right.possible_values)
    incompatible = intervention_bounds(a, {'wet': 'dry', 'alarm': 'ring'}, do_off, 'wet')
    assert incompatible.status == 'INCOMPATIBLE' and incompatible.compatible_worlds == 0


def test_evidence_fabric_entity_observations_feed_abduction_and_actions():
    source = Source('mechanism-log', 'ed-1', 'log://demo/mechanism', 'sha256:mechanism', 'observer')
    f = EvidenceFabric.empty().admit(__import__('UNIVERSAL_EVIDENCE_INTERFACE').Bundle(
        'generated-mechanism-map',
        source,
        (observe('rain', Entity('site', 'S1'), 'yes', source, 'r1'),
         observe('sprinkler', Entity('site', 'S1'), 'on', source, 'r2'),
         observe('wet', Entity('site', 'S1'), 'wet', source, 'r3'),
         observe('alarm', Entity('site', 'S1'), 'ring', source, 'r4')),
    ))
    observations = entity_observations(f, Entity('site', 'S1'))
    a = wet_account()
    explained = account_from_observations(a, f, Entity('site', 'S1'))
    assert explained.status == 'COMPATIBLE_WORLDS'
    assert len(explained.compatible_exogenous) == 1
    assert dict(explained.compatible_exogenous[0]) == {
        'rain': canonical('yes'), 'sprinkler': canonical('on')}
    bounds = intervention_bounds(a, observations, {'sprinkler': 'off'}, 'wet')
    assert dict(bounds.counts) == {canonical('wet'): 1}
    assert dict(intervention_bounds(rival_account(), observations, {'sprinkler': 'off'}, 'wet').counts) == {
        canonical('wet'): 1}


def test_numeric_domains_are_canonical_idempotent_under_abduction_and_actions():
    a = StructuralAccount('numeric', (('x', (0, 1)), ('y', (0, 1))), (
        Equation('y', ('x',), (((0,), 0), ((1,), 1))),))
    result = abduce(a, {'y': 1})
    assert result.status == 'COMPATIBLE_WORLDS' and result.complete
    assert result.compatible_exogenous == ((('x', '1'),),)
    bounds = intervention_bounds(a, {'y': 1}, {'x': 0}, 'y')
    assert dict(bounds.counts) == {'0': 1} and bounds.possible_values == ('0',)


def test_structural_validation_cycles_bounds_and_no_fixed_vocabulary():
    a = wet_account()
    with pytest.raises(ValueError):
        abduce(a, {'unknown': 'yes'})
    with pytest.raises(ValueError):
        abduce(a, {'rain': 'maybe'})
    with pytest.raises(ValueError):
        intervention_bounds(a, {}, {'sprinkler': 'off'}, 'unknown')
    with pytest.raises(ValueError):
        StructuralAccount('incomplete', (('x', ('a', 'b')), ('y', ('c',))), (
            Equation('y', ('x',), ((('a',), 'c'),)),))
    with pytest.raises(ValueError):
        StructuralAccount('cycle', (('x', ('a', 'b')), ('y', ('a', 'b'))), (
            Equation('x', ('y',), ((('a',), 'a'), (('b',), 'b'))),
            Equation('y', ('x',), ((('a',), 'a'), (('b',), 'b'))),))
    with pytest.raises(ValueError):
        StructuralAccount('no-exogenous', (('x', ('a',)),), (
            Equation('x', (), (((), 'a'),)),))
    with pytest.raises(ValueError):
        abduce(a, {}, max_worlds=0)
    import importlib.util
    text = Path(importlib.util.find_spec('UNIVERSAL_STRUCTURAL_EXPLANATION').origin).read_text().lower()
    for token in ('survey', 'respondent', 'questionnaire', 'barometer', 'world values',
                  'arab', 'i03', 's04', 'country', 'wave'):
        assert token not in text
