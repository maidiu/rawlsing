"""Sourcefree tests for the common R157 partition identity and routing path."""

import pytest

from rawlsing_next import pre553_r157_projection_adapter as adapter
from rawlsing_next.pre553_c11_integrity import TypedAbsence
from rawlsing_next.tests.test_pre553_source_backed_c11_facade import _fixture


def _inputs():
    fx = _fixture('partition-projection')
    p = fx['projection']
    question = p.questions[0]
    route = p.routing[0]
    doc = {
        'config_id': 'partition-projection-sourcefree',
        'binding': {'source_sha256': fx['source_sha']},
        'respondents': {'respondent_key_pattern': 'ROW-{row_ordinal:04d}',
                        'source_native_key_slot': {'ordinal': 9, 'name': 'native-key'}},
        'routing': [{'question_id': 'q', 'row_selector': 'ALL',
                     'typed_state': 'ROUTING_UNKNOWN',
                     'risk_set_ref': dict(route.risk_set_ref),
                     'routing_rule_ref': dict(route.routing_rule_ref),
                     'member_set_replay_ref': dict(route.member_set_replay_ref),
                     'authority_ref': fx['routing_auth'].authority_ref.as_dict()}],
    }
    keys = {i: TypedAbsence('UNKNOWN', f'fixture-{i}') for i in range(1, 8)}
    return doc, {'q': question}, p.universes, keys


@pytest.mark.parametrize('selector', ['ALL', [6, 1, 2], [2, 6, 2]])
def test_selected_original_row_identities_and_ordered_routes(selector):
    doc, questions, universes, keys = _inputs()
    doc['routing'][0]['row_selector'] = selector
    opts = dict(active_rows=7, universes=universes, row_native_keys=keys)
    full = adapter._respondents(doc, **opts)
    chosen = (2, 6)
    selected = adapter._respondents(doc, row_ordinals=chosen, **opts)
    assert selected == tuple(full[row - 1] for row in chosen)
    assert [r.respondent_key for r in selected] == ['ROW-0002', 'ROW-0006']
    expanded = adapter._packed_routing(doc, questions, full, active_rows=7,
                                       selected_rows=frozenset(chosen))
    partition = adapter._packed_routing(doc, questions, dict(zip(chosen, selected)),
                                        active_rows=7, selected_rows=frozenset(chosen))
    assert tuple(expanded.canonical_rows()) == tuple(partition.canonical_rows())
    # The explicit selector's order (including duplicate incidences for later
    # refusal) must survive; ALL retains ascending original source order.
    expected = chosen if selector == 'ALL' else tuple(x for x in selector if x in chosen)
    assert [adapter._ref(x.scoped_respondent_ref) for x in partition] == [full[r - 1].ref for r in expected]


@pytest.mark.parametrize('bad', ['absent', 'wrong_type'])
def test_selected_projection_still_requires_unselected_key_witness(bad):
    doc, _, universes, keys = _inputs()
    if bad == 'absent':
        del keys[1]
    else:
        keys[1] = 'not an exact witness'
    with pytest.raises(adapter.SourceConfigurationBindingError, match='whole-source row_native_keys'):
        adapter._respondents(doc, active_rows=7, universes=universes,
                             row_native_keys=keys, row_ordinals=(2, 6))


def test_out_of_range_explicit_route_refused_even_if_outside_partition():
    doc, questions, universes, keys = _inputs()
    doc['routing'][0]['row_selector'] = [2, 99]
    selected = adapter._respondents(doc, active_rows=7, universes=universes,
                                    row_native_keys=keys, row_ordinals=(2, 6))
    with pytest.raises(adapter.SourceConfigurationFactoryError, match='outside the active source row range'):
        adapter._packed_routing(doc, questions, dict(zip((2, 6), selected)),
                                active_rows=7, selected_rows=frozenset((2, 6)))
