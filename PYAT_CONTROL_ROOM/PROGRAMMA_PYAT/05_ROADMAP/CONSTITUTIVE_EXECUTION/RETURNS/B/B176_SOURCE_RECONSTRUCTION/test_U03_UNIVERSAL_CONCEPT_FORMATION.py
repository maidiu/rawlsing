"""Generated universal concept-formation and transformation court."""
from pathlib import Path
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import (
    Entity, Source, EvidenceFabric, RecordMapping, ValueMap, map_records,
)
from UNIVERSAL_CONCEPT_FORMATION import (
    Concept, ConceptLattice, ConceptTrace, induce_concepts, trace_concept,
)

FORM = Source('form-catalogue', 'f1', 'forms://demo', 'sha256:form', 'custodian')
ROLE = Source('role-ledger', 'r1', 'roles://demo', 'sha256:role', 'steward')
STATE = Source('condition-log', 's1', 'states://demo', 'sha256:state', 'observer')


def form_bundle(records=None):
    recs = records if records is not None else (
        {'artifact': 'A', 'shape': 'round', 'color': 'red', 'period': 't1'},
        {'artifact': 'B', 'shape': 'round', 'color': 'red', 'period': 't1'},
        {'artifact': 'C', 'shape': 'square', 'color': 'blue', 'period': 't1'},
        {'artifact': 'D', 'shape': 'square', 'color': 'blue', 'period': 't1'},
    )
    return map_records(recs, RecordMapping('artifact', 'artifact', (
        ValueMap('form:shape', 'shape', mode='OBSERVED'),
        ValueMap('form:color', 'color', mode='OBSERVED'),
    ), context=(('period', 'period'),), time_path='period'), source=FORM, adapter='form-map')


def role_bundle(records=None):
    recs = records if records is not None else (
        {'artifact': 'A', 'role': 'x', 'period': 't1'},
        {'artifact': 'B', 'role': 'y', 'period': 't1'},
        {'artifact': 'C', 'role': 'x', 'period': 't1'},
        {'artifact': 'D', 'role': 'y', 'period': 't1'},
    )
    return map_records(recs, RecordMapping('artifact', 'artifact', (
        ValueMap('role:kind', 'role', mode='DOCUMENTED'),
    ), context=(('period', 'period'),), time_path='period'), source=ROLE, adapter='role-map')


def state_bundle(records=None):
    recs = records if records is not None else (
        {'artifact': 'A', 'condition': 'active', 'period': 't1'},
        {'artifact': 'B', 'condition': 'active', 'period': 't1'},
        {'artifact': 'C', 'condition': 'dormant', 'period': 't1'},
        {'artifact': 'D', 'condition': 'dormant', 'period': 't1'},
    )
    return map_records(recs, RecordMapping('artifact', 'artifact', (
        ValueMap('condition:state', 'condition', mode='MEASURED'),
    ), context=(('period', 'period'),), time_path='period'), source=STATE, adapter='state-map')


def base_fabric():
    f = EvidenceFabric.empty()
    for b in (form_bundle(), role_bundle(), state_bundle()):
        f = f.admit(b)
    return f


def find_concept(lattice, pairs):
    wanted = set(pairs)
    return next(c for c in lattice.concepts if wanted <= set(c.intent))


def test_concept_lattice_is_closed_across_sources_and_respects_partial_observations():
    f = base_fabric()
    lattice = induce_concepts(f, 'artifact', at='t1')
    assert lattice.complete and lattice.reason == 'CLOSED'
    assert len(lattice.attributes) == 8
    assert any(c.intent == () and c.support == 4 for c in lattice.concepts)
    predecessor = find_concept(lattice, (('form:shape', '"round"'), ('form:color', '"red"')))
    assert [e.key for e in predecessor.extent] == ['A', 'B']
    assert ('condition:state', '"active"') in predecessor.intent
    assert not any(p == 'role:kind' for p, _ in predecessor.intent)
    single = find_concept(lattice, (('role:kind', '"x"'),))
    assert [e.key for e in single.extent] == ['A', 'C']
    assert not any(p == 'condition:state' for p, _ in single.intent)
    entities = sorted({o.subject for o in f.query(at='t1')}, key=lambda x: (x.kind, x.key))
    attrs = {e: {(o.predicate, o.value_json) for o in f.query(subject=e, at='t1')} for e in entities}
    for concept in lattice.concepts:
        extent = [e for e in entities if set(concept.intent) <= attrs[e]]
        assert [e.key for e in concept.extent] == [e.key for e in extent]
        assert set(concept.intent) == set.intersection(*(attrs[e] for e in concept.extent))
        assert len(concept.extent) == concept.support
    assert len({c.id for c in lattice.concepts}) == len(lattice.concepts)


def test_concept_transformation_tracks_expansion_contraction_and_stability():
    old_fabric = base_fabric()
    old_lattice = induce_concepts(old_fabric, 'artifact', at='t1')
    origin = find_concept(old_lattice, (('form:shape', '"round"'),
                                        ('form:color', '"red"'),
                                        ('condition:state', '"active"')))
    assert [e.key for e in origin.extent] == ['A', 'B']
    stable = trace_concept(origin, old_fabric, 'artifact', at='t1')
    assert stable.status == 'STABLE' and stable.current == origin

    expanded_fabric = old_fabric.admit(form_bundle((
        {'artifact': 'E', 'shape': 'round', 'color': 'red', 'period': 't1'},))).admit(state_bundle((
        {'artifact': 'E', 'condition': 'active', 'period': 't1'},)))
    expanded = trace_concept(origin, expanded_fabric, 'artifact', at='t1')
    assert expanded.status == 'EXTENT_EXPANDED'
    assert [e.key for e in expanded.current.extent] == ['A', 'B', 'E']
    assert [e.key for e in expanded.extent_gained] == ['E'] and expanded.extent_lost == ()
    assert expanded.intent_gained == () and expanded.intent_lost == ()

    changed_forms = form_bundle((
        {'artifact': 'A', 'shape': 'round', 'color': 'red', 'period': 't1'},
        {'artifact': 'B', 'shape': 'round', 'color': 'blue', 'period': 't1'},
        {'artifact': 'C', 'shape': 'square', 'color': 'blue', 'period': 't1'},
        {'artifact': 'D', 'shape': 'square', 'color': 'blue', 'period': 't1'},
    ))
    old_form = form_bundle()
    contracted_fabric = old_fabric.supersede(old_form.id, changed_forms)
    contracted = trace_concept(origin, contracted_fabric, 'artifact', at='t1')
    assert contracted.status == 'REFINED'
    assert [e.key for e in contracted.current.extent] == ['A']
    assert [e.key for e in contracted.extent_lost] == ['B']
    assert ('role:kind', '"x"') in contracted.intent_gained

    extinguished = trace_concept(origin, EvidenceFabric.empty(), 'artifact', at='t1')
    assert extinguished.status == 'EXTINGUISHED' and extinguished.current is None
    assert len(extinguished.extent_lost) == 2


def test_empty_scope_bounds_and_no_fixed_instrument_vocabulary():
    empty = induce_concepts(EvidenceFabric.empty(), 'artifact', at='t1')
    assert empty.concepts == () and empty.complete and empty.reason == 'EMPTY_SCOPE'
    f = base_fabric()
    capped = induce_concepts(f, 'artifact', at='t1', max_concepts=1)
    assert capped.complete is False and capped.reason == 'BOUNDED_SEARCH_LIMIT'
    assert len(capped.concepts) == 1
    with pytest.raises(ValueError):
        induce_concepts(f, 'artifact', at='t1', max_attributes=1)
    with pytest.raises(ValueError):
        induce_concepts(f, 'artifact', at='t1', max_concepts=0)
    with pytest.raises(ValueError):
        trace_concept('not-a-concept', f, 'artifact')
    import importlib.util
    text = Path(importlib.util.find_spec('UNIVERSAL_CONCEPT_FORMATION').origin).read_text().lower()
    for token in ('survey', 'respondent', 'questionnaire', 'barometer', 'world values',
                  'arab', 'i03', 's04', 'country', 'wave'):
        assert token not in text
