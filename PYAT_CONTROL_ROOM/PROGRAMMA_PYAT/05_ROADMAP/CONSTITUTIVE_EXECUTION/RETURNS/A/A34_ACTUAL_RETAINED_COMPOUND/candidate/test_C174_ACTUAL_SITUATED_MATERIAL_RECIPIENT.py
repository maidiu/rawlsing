"""Actual C124/C115/121/123/Field material fixture; no empirical Study."""
from dataclasses import replace
from C115_BECOMING_FORMATIONS import episode_id
from C117_COMPOUND_FORMATION_INQUIRY import MaterialObservation
from C124_FORWARD_RECIPIENT import replay, formation_contexts
from C174_MATERIAL_SITUATED_RECIPIENT import Demand, read
from test_C124_FORWARD_RECIPIENT import material


def test_actual_situated_material_offers_keep_counterhistories_separate():
    history, admitted, _ = material(resolved=True)
    stage = history.stages[-1]
    observation = MaterialObservation(stage.parent_id, 'closing_stock', 'voucher', 1, 1,
        'generated independent material challenge', 'exact generated voucher correspondence')
    stage = replace(stage, observations=(observation,))
    history = replace(history, stages=(*history.stages[:-1], stage))
    admitted = (*admitted, observation, stage, history)
    family, pairs = replay(history, admitted=admitted)
    assert family.state == 'COMPLETE_BOUNDED_FORWARD_HISTORY'
    expected = dict(formation_contexts(family))
    demand = Demand(history, 'worker', 'independent generated bearer/need inquiry', need='work-care')
    result = read(demand, admitted=(*admitted, demand))
    assert result.state == 'COMPLETE_BOUNDED_MATERIAL_OFFERS'
    assert {episode_id(c.episode) for c in result.cases} == {episode_id(e) for e, _ in pairs}
    assert all(c.material_history == expected[episode_id(c.episode)]['material_history'] for c in result.cases)
    assert all(c.recipe_history == expected[episode_id(c.episode)]['recipe_history'] for c in result.cases)
    assert any(c.material_history[-1][4] == 'CONTRADICTED' for c in result.cases)
    courses = tuple(x for c in result.cases for x in c.courses)
    assert any(x.known for x in courses) and any(x.state == 'BLOCKED_IN_MODEL' for x in courses)
    assert any(x.known and not x.exercised_in_episode for x in courses)
    assert all(set(p.key for p in r.practices) == set(r.activities) for x in courses for r in x.routes)
    assert result.owner_calls <= result.visited == result.logical_courses
    assert result.selected is result.actual_history is result.issued is result.route_probability is None
