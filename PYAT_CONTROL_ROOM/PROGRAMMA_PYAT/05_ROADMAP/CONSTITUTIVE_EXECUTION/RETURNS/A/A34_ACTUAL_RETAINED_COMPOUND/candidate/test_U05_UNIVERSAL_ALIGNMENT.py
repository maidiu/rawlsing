"""Generated universal cross-context alignment and concept transport court."""
from pathlib import Path
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import (
    Entity, Source, EvidenceFabric, RecordMapping, ValueMap, map_records, observe, canonical,
)
from UNIVERSAL_ALIGNMENT import (
    EntityTranslation, AttributeTranslation, TemporalTranslation, ContextTranslation,
    Crosswalk, HeldObservation, AlignmentResult, ConceptTransport,
    align_fabric, translate_concept,
)
from UNIVERSAL_CONCEPT_FORMATION import induce_concepts

FORM = Source('form-register', 'f1', 'forms://demo', 'sha256:form', 'custodian')
STATE = Source('state-register', 's1', 'states://demo', 'sha256:state', 'steward')
NOTE = Source('note-register', 'n1', 'notes://demo', 'sha256:note', 'clerk')


def form_bundle(records=None, source=FORM):
    recs = records if records is not None else (
        {'artifact': 'D1', 'shape': 'round', 'color': 'red', 'series': 's1', 'period': 't1'},
        {'artifact': 'D2', 'shape': 'round', 'color': 'red', 'series': 's1', 'period': 't1'},
        {'artifact': 'D3', 'shape': 'square', 'color': 'blue', 'series': 's1', 'period': 't1'},
        {'artifact': 'D4', 'shape': 'square', 'color': 'blue', 'series': 's1', 'period': 't1'},
    )
    return map_records(recs, RecordMapping('artifact', 'artifact', (
        ValueMap('shape', 'shape', mode='OBSERVED'),
        ValueMap('color', 'color', mode='OBSERVED'),
    ), context=(('series', 'series'),), time_path='period'), source=source, adapter='form-map')


def state_bundle():
    recs = (
        {'artifact': 'D1', 'state': 'active', 'series': 's1', 'period': 't1'},
        {'artifact': 'D2', 'state': 'active', 'series': 's1', 'period': 't1'},
        {'artifact': 'D3', 'state': 'dormant', 'series': 's1', 'period': 't1'},
        {'artifact': 'D4', 'state': 'dormant', 'series': 's1', 'period': 't1'},
    )
    return map_records(recs, RecordMapping('artifact', 'artifact', (
        ValueMap('condition', 'state', mode='OBSERVED'),
    ), context=(('series', 'series'),), time_path='period'), source=STATE, adapter='state-map')


def base_fabric():
    f = EvidenceFabric.empty()
    for b in (form_bundle(), state_bundle()):
        f = f.admit(b)
    return f


def crosswalk():
    ent = tuple(EntityTranslation('artifact', 'D' + str(i), Entity('thing', 'X' + str(i)))
                for i in range(1, 5))
    attrs = (
        AttributeTranslation('shape', 'round', 'form', 'circular'),
        AttributeTranslation('shape', 'square', 'form', 'angular'),
        AttributeTranslation('color', 'red', 'shade', 'crimson'),
        AttributeTranslation('color', 'blue', 'shade', 'azure'),
        AttributeTranslation('condition', 'active', 'status', 'live'),
        AttributeTranslation('condition', 'dormant', 'status', 'quiet'),
    )
    times = (TemporalTranslation('t1', 'T1', 'EXACT'),
             TemporalTranslation('t2', 'T2', 'OVERLAPS'))
    contexts = (ContextTranslation('series', 's1', 'archive-series', 'A1', 'EXACT'),)
    return Crosswalk('generated-crosswalk', ent, attrs, times, contexts)


def test_exact_alignment_preserves_provenance_and_holds_unmapped_or_inexact():
    f = base_fabric()
    extra = observe('note:grade', Entity('artifact', 'D1'), 'gold', NOTE, 'note-1',
                    context={'series': 's1'}, at='t2', mode='DOCUMENTED')
    extra2 = observe('shape', Entity('artifact', 'D5'), 'round', NOTE, 'note-2',
                     context={'series': 's1'}, at='t1', mode='DOCUMENTED')
    f = f.admit(__import__('UNIVERSAL_EVIDENCE_INTERFACE').Bundle(
        'note-map', NOTE, (extra, extra2)))
    result = align_fabric(f, crosswalk())
    assert result.accepted == 12
    assert len(result.held) == 2
    reasons = {tuple(sorted(h.reasons)) for h in result.held}
    assert ('ATTRIBUTE_UNMAPPED', 'TEMPORAL_NOT_EXACT') in reasons
    assert ('ENTITY_UNMAPPED',) in reasons
    assert all(type(h) is HeldObservation for h in result.held)
    target = result.fabric
    assert target.query(predicate='shape') == ()
    obs = target.query(subject=Entity('thing', 'X1'), at='T1')
    assert {(o.predicate, o.value()) for o in obs} == {
        ('form', 'circular'), ('shade', 'crimson'), ('status', 'live')}
    assert all(o.context_value('archive-series') == canonical('A1') for o in obs)
    assert {o.source for o in obs} == {FORM, STATE}
    assert all('#aligned:' in o.locator for o in obs)
    assert result.crosswalk_id == crosswalk().id


def test_partial_alignment_does_not_silently_equate_unmapped_concepts():
    cw = crosswalk()
    full = align_fabric(base_fabric(), cw)
    assert full.accepted == 12
    no_condition = Crosswalk('partial', cw.entity_map,
                             tuple(a for a in cw.attribute_map if a.source_predicate != 'condition'),
                             cw.temporal_map, cw.context_map)
    partial = align_fabric(base_fabric(), no_condition)
    assert partial.accepted == 8
    assert all('condition' not in {p for p, _ in o.context} for o in partial.fabric.observations())
    held = [h for h in partial.held if h.reasons == ('ATTRIBUTE_UNMAPPED',)]
    assert len(held) == 4 and all(h.observation.predicate == 'condition' for h in held)


def test_concept_transport_and_unmapped_attribute_hold():
    source = base_fabric()
    cw = crosswalk()
    aligned = align_fabric(source, cw).fabric
    lattice = induce_concepts(source, 'artifact', at='t1')
    origin = next(c for c in lattice.concepts
                  if {('shape', canonical('round')), ('color', canonical('red'))} <= set(c.intent))
    transported = translate_concept(origin, cw, aligned, 'thing', at='T1')
    assert transported.status == 'TRANSPORTED'
    assert [e.key for e in transported.target.extent] == ['X1', 'X2']
    mapped = {p for p, _ in transported.mapped_intent}
    assert mapped == {'form', 'shade', 'status'}
    partial = Crosswalk('partial', cw.entity_map,
                        tuple(a for a in cw.attribute_map if a.source_predicate != 'condition'),
                        cw.temporal_map, cw.context_map)
    partial_aligned = align_fabric(source, partial).fabric
    held = translate_concept(origin, partial, partial_aligned, 'thing', at='T1')
    assert held.status == 'HELD_UNMAPPED_ATTRIBUTES' and held.target is None
    assert held.origin == origin


def test_alignment_validation_and_no_fixed_vocabulary():
    with pytest.raises(ValueError):
        Crosswalk('bad', (EntityTranslation('artifact', 'D1', Entity('thing', 'X1')),
                          EntityTranslation('artifact', 'D1', Entity('thing', 'X2'))))
    with pytest.raises(ValueError):
        Crosswalk('bad', (), (AttributeTranslation('shape', 'round', 'form', 'circular'),
                              AttributeTranslation('shape', 'round', 'form', 'angular')))
    with pytest.raises(ValueError):
        EntityTranslation('artifact', 'D1', Entity('thing', 'X1'), 'MAYBE')
    with pytest.raises(ValueError):
        TemporalTranslation('t1', 'T1', 'SOMETIMES')
    with pytest.raises(ValueError):
        align_fabric('not-fabric', crosswalk())
    with pytest.raises(ValueError):
        translate_concept('not-concept', crosswalk(), base_fabric(), 'thing')
    import importlib.util
    text = Path(importlib.util.find_spec('UNIVERSAL_ALIGNMENT').origin).read_text().lower()
    for token in ('survey', 'respondent', 'questionnaire', 'barometer', 'world values',
                  'arab', 'i03', 's04', 'country', 'wave'):
        assert token not in text
