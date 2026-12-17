"""Generated universal time-indexed structural trajectory and intervention court."""
from pathlib import Path
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import (
    Entity, Source, EvidenceFabric, observe, canonical,
)
from UNIVERSAL_STRUCTURAL_EXPLANATION import Equation, StructuralAccount
from UNIVERSAL_TRAJECTORY_STRUCTURE import (
    TrajectoryPath, TrajectoryExplanation, TrajectoryOutcome,
    abduce_trajectory, trajectory_intervention_bounds, trajectory_observations,
)


def mechanism(texture='coupled'):
    wet_eq = (
        Equation('wet', ('rain', 'sprinkler'), (
            (('yes', 'on'), 'wet'), (('yes', 'off'), 'wet'),
            (('no', 'on'), 'wet'), (('no', 'off'), 'dry')))
        if texture == 'coupled' else
        Equation('wet', ('rain',), ((('yes',), 'wet'), (('no',), 'dry'))))
    return StructuralAccount(
        texture + '-trajectory-account',
        (('rain', ('yes', 'no')), ('sprinkler', ('on', 'off')),
         ('wet', ('wet', 'dry')), ('alarm', ('ring', 'silent'))),
        (wet_eq, Equation('alarm', ('wet',), ((('wet',), 'ring'), (('dry',), 'silent')))),
        'generated structural trajectory mechanism')


def test_persistence_joins_compatible_worlds_across_explicit_times():
    a = mechanism()
    times = ('t0', 't1')
    obs = {'t0': {'wet': 'wet'}, 't1': {'wet': 'dry'}}
    result = abduce_trajectory(a, obs, times, persistent=('rain',))
    assert result.status == 'COMPATIBLE_TRAJECTORIES' and result.complete
    assert len(result.paths) == 1
    row = dict(result.paths[0].assignments)
    assert dict(row['t0']) == {'rain': canonical('no'), 'sprinkler': canonical('on')}
    assert dict(row['t1']) == {'rain': canonical('no'), 'sprinkler': canonical('off')}
    free = abduce_trajectory(a, obs, times)
    assert free.complete and len(free.paths) == 3
    impossible = abduce_trajectory(a, {'t0': {'rain': 'yes'}, 't1': {'wet': 'dry'}},
                                   times, persistent=('rain',))
    assert impossible.status == 'INCOMPATIBLE' and impossible.paths == ()
    bounded = abduce_trajectory(a, {}, ('t0',), max_worlds=2)
    assert bounded.complete is False and bounded.status == 'BOUNDED_SEARCH_INCOMPLETE'
    assert len(bounded.paths) == 2


def test_trajectory_intervention_bounds_and_rival_structural_accounts():
    times = ('t0', 't1')
    obs = {'t0': {'wet': 'wet'}}
    schedule = {'t1': {'sprinkler': 'off'}}
    left = trajectory_intervention_bounds(mechanism('coupled'), obs, times, schedule, 'wet',
                                          persistent=('rain',))
    right = trajectory_intervention_bounds(mechanism('rain-only'), obs, times, schedule, 'wet',
                                           persistent=('rain',))
    assert left.complete and right.complete
    assert left.status == right.status == 'EXACT_COMPATIBLE_TRAJECTORIES'
    wetwn = canonical('wet')
    dry = canonical('dry')
    assert dict(left.sequences) == {(wetwn, wetwn): 4, (wetwn, dry): 2}
    assert dict(right.sequences) == {(wetwn, wetwn): 4}
    assert set(left.sequences) != set(right.sequences)
    assert left.compatible_paths == 6 and right.compatible_paths == 4
    impossible = trajectory_intervention_bounds(
        mechanism(), {'t0': {'wet': 'dry', 'alarm': 'ring'}}, times, schedule, 'wet')
    assert impossible.status == 'INCOMPATIBLE' and impossible.compatible_paths == 0


def test_evidence_fabric_observations_feed_trajectory_abduction():
    source = Source('trace-ledger', 'ed-1', 'trace://demo', 'sha256:trace', 'custodian')
    f = EvidenceFabric.empty().admit(__import__('UNIVERSAL_EVIDENCE_INTERFACE').Bundle(
        'linear-observations',
        source,
        (observe('wet', Entity('site', 'S1'), 'wet', source, 'o0', at='t0'),
         observe('wet', Entity('site', 'S1'), 'dry', source, 'o1', at='t1')),
    ))
    obs = trajectory_observations(f, Entity('site', 'S1'), ('t0', 't1'))
    assert obs == {'t0': {'wet': canonical('wet')}, 't1': {'wet': canonical('dry')}}
    result = abduce_trajectory(mechanism(), obs, ('t0', 't1'), persistent=('rain',))
    assert result.status == 'COMPATIBLE_TRAJECTORIES' and len(result.paths) == 1


def test_trajectory_validation_bounds_and_no_fixed_vocabulary():
    a = mechanism()
    with pytest.raises(ValueError):
        abduce_trajectory(a, {}, ())
    with pytest.raises(ValueError):
        abduce_trajectory(a, {}, ('t0', 't0'))
    with pytest.raises(ValueError):
        abduce_trajectory(a, {}, ('t0',), persistent=('wet',))
    with pytest.raises(ValueError):
        abduce_trajectory(a, {'t1': {}}, ('t0',))
    with pytest.raises(ValueError):
        abduce_trajectory(a, {}, ('t0',), max_worlds=0)
    with pytest.raises(ValueError):
        trajectory_intervention_bounds(a, {}, ('t0',), {'t9': {}}, 'wet')
    with pytest.raises(ValueError):
        trajectory_intervention_bounds(a, {}, ('t0',), {'t0': {'rain': 'maybe'}}, 'wet')
    with pytest.raises(ValueError):
        trajectory_intervention_bounds(a, {}, ('t0',), {}, 'unknown')
    with pytest.raises(ValueError):
        trajectory_observations('bad', Entity('site', 'S1'), ('t0',))
    import importlib.util
    text = Path(importlib.util.find_spec('UNIVERSAL_TRAJECTORY_STRUCTURE').origin).read_text().lower()
    for token in ('survey', 'respondent', 'questionnaire', 'barometer', 'world values',
                  'arab', 'i03', 's04', 'country', 'wave'):
        assert token not in text
