"""Generated heterogeneous evidence-law court for the universal source interface.
No original-source right or fixed social ontology is asserted by these fixtures.
"""
import json
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import (
    Entity, Source, EvidenceFabric, Bundle, RecordMapping, ValueMap,
    map_records, observe, canonical, OpenRelation,
)
from pathlib import Path

ARCHIVE = Source('archival-catalogue', 'ed-1', 'catalogue://demo/ledger',
                 'sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa',
                 'archive-custodian')
RULES = Source('institutional-register', 'ed-2', 'register://demo/charters',
               'sha256:bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb',
               'clerk-of-records')
RULES_ALT = Source('institutional-register', 'ed-2-alt', 'register://demo/charters?copy=b',
                   'sha256:cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc',
                   'second-archive')
MATERIAL = Source('material-ledger', 'ed-3', 'ledger://demo/flows',
                  'sha256:dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd',
                  'material-steward')
TESTIMONY = Source('oral-account', 'ed-4', 'testimony://demo/transcripts',
                   'sha256:eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee',
                   'transcript-custodian')


def archive_bundle():
    records = (
        {'event': 'E1', 'actor': 'guild', 'action': 'mills', 'place': 'Delta', 'year': '1842', 'series': 'minutes'},
        {'event': 'E2', 'actor': 'council', 'action': 'licenses', 'place': 'Delta', 'year': '1843', 'series': 'minutes'},
        {'event': 'E3', 'actor': 'guild', 'action': 'appeals', 'place': 'Gamma', 'year': '1844', 'series': 'petitions'},
    )
    mapping = RecordMapping('event', 'event', (
        ValueMap('archive:actor', 'actor', mode='DOCUMENTED'),
        ValueMap('archive:action', 'action', mode='DOCUMENTED'),
        ValueMap('archive:place', 'place', mode='DOCUMENTED'),
    ), context=(('series', 'series'),), time_path='year')
    return map_records(records, mapping, source=ARCHIVE, adapter='catalogue-event-mapper')


def rule_bundle(source=RULES, authority='central'):
    records = (
        {'body': 'council', 'district': 'Delta', 'effective': '1842', 'instrument': 'charter',
         'authority': authority, 'activity': {'key': 'license', 'at': 0, 'parties': ('council',),
         'source': 'charter', 'uses': {}, 'yields': {'permit': 1}, 'requires': {}, 'burdens': {'council': 1}}},
        {'body': 'guild', 'district': 'Delta', 'effective': '1842', 'instrument': 'by-law',
         'authority': authority, 'activity': {'key': 'mill', 'at': 0, 'parties': ('guild',),
         'source': 'by-law', 'uses': {}, 'yields': {'flour': 1}, 'requires': {}, 'burdens': {'guild': 1}}},
    )
    mapping = RecordMapping('institution', 'body', (
        ValueMap('rule:authority', 'authority', mode='RULED'),
        ValueMap('rule:instrument', 'instrument', mode='RULED'),
        ValueMap('governance:activity', 'activity', mode='RULED'),
    ), context=(('district', 'district'),), time_path='effective')
    return map_records(records, mapping, source=source, adapter='register-rule-mapper')


def material_bundle():
    records = (
        {'site': 'joint', 'period': '1', 'regime': 'R', 'opening': 4, 'after_debit': 2,
         'closing': 4, 'care_uses': 1, 'work_uses': 1, 'receipt': 'm1'},
        {'site': 'east', 'period': '1', 'regime': 'R', 'opening': 3, 'after_debit': 3,
         'closing': 4, 'work_uses': 0, 'receipt': 'm2'},
    )
    mapping = RecordMapping('site', 'site', (
        ValueMap('material:opening', 'opening', mode='MEASURED', unit='hour'),
        ValueMap('material:after_debit', 'after_debit', mode='MEASURED', unit='hour'),
        ValueMap('material:closing', 'closing', mode='MEASURED', unit='hour'),
        ValueMap('material:care_uses', 'care_uses', mode='MEASURED', unit='hour'),
        ValueMap('material:work_uses', 'work_uses', mode='MEASURED', unit='hour'),
        ValueMap('material:receipt', 'receipt', mode='DOCUMENTED'),
    ), context=(('regime', 'regime'),), time_path='period')
    return map_records(records, mapping, source=MATERIAL, adapter='flow-ledger-mapper')


def oral_bundle():
    records = (
        {'account': 'T1', 'speaker': 'elder', 'community': 'Delta', 'period': '1844',
         'claim': 'guild mill closes in winter', 'certainty': 'witnessed'},
        {'account': 'T2', 'speaker': 'clerk', 'community': 'Gamma', 'period': '1844',
         'claim': 'council licenses only summer milling', 'certainty': 'hearsay'},
    )
    mapping = RecordMapping('account', 'account', (
        ValueMap('testimony:claim', 'claim', mode='REPORTED'),
        ValueMap('testimony:certainty', 'certainty', mode='REPORTED'),
    ), context=(('community', 'community'), ('speaker', 'speaker')), time_path='period')
    return map_records(records, mapping, source=TESTIMONY, adapter='oral-account-mapper')


def fabric_with_all():
    f = EvidenceFabric.empty()
    for b in (archive_bundle(), rule_bundle(), material_bundle(), oral_bundle()):
        f = f.admit(b)
    return f


def test_heterogeneous_sources_share_one_retained_interface_and_do_not_collapse():
    f = fabric_with_all()
    assert len(f.history) == 4
    assert {o.source.kind for o in f.observations()} == {
        'archival-catalogue', 'institutional-register', 'material-ledger', 'oral-account'}
    assert {o.mode for o in f.observations()} == {
        'DOCUMENTED', 'RULED', 'MEASURED', 'REPORTED'}
    assert {o.predicate: o.value() for o in f.query(subject=Entity('event', 'E1'))}['archive:actor'] == 'guild'
    assert f.query(predicate='material:closing', context={'regime': 'R'})[0].value() == 4
    graph = f.export_graph()
    assert graph['schema'] == 'UNIVERSAL_EVIDENCE_GRAPH@1'
    assert canonical(graph) == canonical(f.export_graph())
    assert len(graph['bundles']) == 4


def test_admission_is_exact_idempotent_and_revision_preserves_history():
    f0 = EvidenceFabric.empty()
    b = archive_bundle()
    f1 = f0.admit(b)
    assert f1.admit(b) is f1
    f2 = f1.admit(rule_bundle())
    assert len(f2.history) == 2 and len(f2.active) == 2
    revised = map_records(
        ({'event': 'E1', 'actor': 'guild', 'action': 'mills', 'place': 'Delta', 'year': '1842', 'series': 'minutes'},),
        RecordMapping('event', 'event', (ValueMap('archive:actor', 'actor', mode='DOCUMENTED'),),
                      context=(('series', 'series'),), time_path='year'),
        source=ARCHIVE, adapter='catalogue-event-mapper')
    f3 = f2.supersede(b.id, revised)
    assert len(f3.history) == 3 and len(f3.active) == 2
    assert f3.query(subject=Entity('event', 'E1'), predicate='archive:action') == ()
    f4 = f3.revoke(revised.id)
    assert revised.id in f4.revoked and revised.id not in f4.active
    assert revised.id in {x.id for x in f4.history}
    assert f4.snapshot_digest != f3.snapshot_digest
    with pytest.raises(ValueError):
        f4.revoke(revised.id)
    with pytest.raises(ValueError):
        f4.supersede(f4.active[0], revised)


def test_cross_source_conflict_and_provenance_remain_explicit():
    f = EvidenceFabric.empty().admit(rule_bundle()).admit(rule_bundle(RULES_ALT, 'local'))
    conflicts = f.conflicts(('rule:authority',))
    assert len(conflicts) == 2
    first = conflicts[0]
    assert {o.source.authority for o in first.observations} == {'clerk-of-records', 'second-archive'}
    assert {o.value() for o in first.observations} == {'central', 'local'}
    assert all(o.locator for o in first.observations)
    assert f.conflicts(()) == ()


def test_missing_relations_are_discovered_without_fabricating_values():
    f = fabric_with_all()
    predicates = ('material:opening', 'material:after_debit', 'material:closing',
                  'material:care_uses', 'material:work_uses', 'material:receipt')
    rows = f.missing_links(predicates, entity_kind='site', context_keys=('regime',))
    assert rows == (OpenRelation(Entity('site', 'east'), '1', (('regime', '"R"'),),
                                 tuple(p for p in predicates if p != 'material:care_uses'),
                                 ('material:care_uses',)),)
    assert f.query(subject=Entity('site', 'east'), predicate='material:care_uses') == ()
    empty = f.missing_links(('rule:authority', 'rule:instrument', 'governance:activity', 'rule:licence'),
                            entity_kind='institution', context_keys=('district',))
    assert len(empty) == 2 and all(r.missing == ('rule:licence',) for r in empty)


def test_contextual_contrast_counts_without_fixed_measurement_framework():
    f = fabric_with_all()
    cells = f.contrast('testimony:certainty', context_key='community')
    assert {(c.context_value, c.value_json, c.count) for c in cells} == {
        ('"Delta"', '"witnessed"', 1), ('"Gamma"', '"hearsay"', 1)}
    ev = f.query(predicate='archive:action', context={'series': 'minutes'})
    assert {o.value() for o in ev} == {'licenses', 'mills'}


def test_downstream_material_discovery_consumes_retained_evidence_directly():
    from C67_MATERIAL_DISCOVERY import Resource, RecipeDomain, Ledger, Premise, discover
    f = fabric_with_all()
    vals = {o.predicate: o.value() for o in f.query(subject=Entity('site', 'joint'))}
    r = Resource('time', 'hour', 'household')
    ds = tuple(RecipeDomain(k, 'time', (0, 2), (0, 2), 'controlled generated domain')
               for k in ('care', 'work'))
    p = Premise('site', 'R', 4, (r,), ds, 'generated material premise')
    l = Ledger('joint', 'R', 1, 'time',
               (('care', vals['material:care_uses']), ('work', vals['material:work_uses'])),
               vals['material:opening'], vals['material:after_debit'], vals['material:closing'],
               (0, 0), (0, 0), vals['material:receipt'], 'complete generated census')
    ad = (r, *ds, p, l)
    result = discover(p, (l,), admitted=ad)
    assert len(result.alternatives) == 9
    assert result.state == 'PLURAL_WITHIN_BOUNDS'


def test_core_interface_has_no_source_specific_vocabulary():
    import importlib.util
    text = Path(importlib.util.find_spec('UNIVERSAL_EVIDENCE_INTERFACE').origin).read_text().lower()
    for token in ('survey', 'respondent', 'questionnaire', 'barometer', 'world values',
                  'arab', 'i03', 's04', 'country', 'wave'):
        assert token not in text


def test_downstream_institutional_field_consumes_retained_governance_rules():
    from mastra.field import Activity, Field
    f = fabric_with_all()
    acts = []
    for o in f.query(predicate='governance:activity', status='ASSERTED'):
        raw = dict(o.value())
        raw['parties'] = tuple(raw['parties'])
        acts.append(Activity(**raw))
    field = Field('Delta', 'generated-edition', 0, {'permit': 0, 'flour': 0}, tuple(acts))
    options = field.options(('license',))
    assert options.state and any('license' in r.activities for r in options.routes)
    assert set(field.rules) == {'mill', 'license'}
