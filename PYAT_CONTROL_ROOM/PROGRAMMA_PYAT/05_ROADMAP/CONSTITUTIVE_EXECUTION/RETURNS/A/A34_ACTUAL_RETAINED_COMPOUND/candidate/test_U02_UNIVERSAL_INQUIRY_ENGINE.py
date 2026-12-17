"""Generated multi-source inquiry court for universal observation-level discovery."""
from pathlib import Path
import pytest
from UNIVERSAL_EVIDENCE_INTERFACE import (
    Entity, Source, EvidenceFabric, RecordMapping, ValueMap, map_records, observe,
)
from UNIVERSAL_INQUIRY_ENGINE import (
    discover_laws, rival_sets, originate_questions, inquiry_record,
    compare_inquiries, Law, InquiryRecord,
)

RULES = Source('charter-register', 'r1', 'rules://demo', 'sha256:rule', 'clerk')
RULES_ALT = Source('charter-copy', 'r1-copy', 'rules://demo/copy', 'sha256:rule2', 'deputy')
MATERIAL = Source('flow-ledger', 'm1', 'flows://demo', 'sha256:flow', 'steward')
ARCHIVE = Source('catalogue', 'a1', 'catalogue://demo', 'sha256:arc', 'archivist')
ACCOUNT = Source('oral-account', 'o1', 'accounts://demo', 'sha256:oral', 'recorder')


def rule_bundle():
    districts = 'D1 D2 D3 D4 D5 D6 D7 D8'.split()
    recs = tuple(
        {'district': d, 'authority': 'central' if d in 'D1 D2 D3 D4 D7'.split() else 'local'}
        for d in districts)
    return map_records(({**r, 'period': '1842'} for r in recs),
                       RecordMapping('district', 'district', (
                           ValueMap('rule:authority', 'authority', mode='RULED'),
                       ), context=(('period', 'period'),)), source=RULES, adapter='charter-map')


def rule_alt_bundle():
    return map_records(
        ({'district': 'D8', 'authority': 'central', 'period': '1842'},),
        RecordMapping('district', 'district', (
            ValueMap('rule:authority', 'authority', mode='RULED'),
        ), context=(('period', 'period'),)), source=RULES_ALT, adapter='charter-copy-map')


def material_bundle():
    high = {'D1', 'D2', 'D4', 'D5', 'D7'}
    recs = tuple({'district': d, 'stock': 'high' if d in high else 'low', 'period': '1842'}
                 for d in 'D1 D2 D3 D4 D5 D6 D7 D8'.split())
    return map_records(recs, RecordMapping('district', 'district', (
        ValueMap('material:stock', 'stock', mode='MEASURED', unit='units'),
    ), context=(('period', 'period'),)), source=MATERIAL, adapter='flow-map')


def archive_bundle():
    guild = {'D1': 'active', 'D2': 'active', 'D3': 'inactive', 'D4': 'active',
             'D5': 'inactive', 'D7': 'active', 'D8': 'inactive'}
    recs = tuple({'district': d, 'guild': g, 'period': '1842'} for d, g in guild.items())
    return map_records(recs, RecordMapping('district', 'district', (
        ValueMap('archive:guild', 'guild', mode='DOCUMENTED'),
    ), context=(('period', 'period'),)), source=ARCHIVE, adapter='catalogue-map')


def account_bundle(extra=None):
    obs = {'D1': 'observed', 'D2': 'observed', 'D3': 'absent', 'D4': 'observed',
           'D5': 'absent', 'D6': 'absent', 'D8': 'absent'}
    if extra:
        obs.update(extra)
    recs = tuple({'district': d, 'observance': v, 'period': '1842'} for d, v in obs.items())
    return map_records(recs, RecordMapping('district', 'district', (
        ValueMap('account:observance', 'observance', mode='REPORTED'),
    ), context=(('period', 'period'),)), source=ACCOUNT, adapter='account-map')


def base_fabric():
    f = EvidenceFabric.empty()
    for b in (rule_bundle(), rule_alt_bundle(), material_bundle(), archive_bundle(), account_bundle()):
        f = f.admit(b)
    return f


def test_discovery_finds_exact_regularities_and_rival_explanations_without_fixed_ontology():
    f = base_fabric()
    laws = discover_laws(f, 'district', context={'period': '1842'}, conditions_per_law=2, min_support=2)
    guild_active = [l for l in laws if l.target == 'account:observance'
                    and l.conditions == (('archive:guild', '"active"'),)]
    assert guild_active and guild_active[0].status == 'EXACT_REGULARITY'
    assert guild_active[0].coverage == guild_active[0].support == 3
    assert guild_active[0].exceptions == 0
    assert guild_active[0].values == (('"observed"', 3),)
    rivals = rival_sets(laws)
    target = [r for r in rivals if r.target == 'account:observance']
    assert target
    condition_predicates = [{p for p, _ in law.conditions} for law in target[0].laws]
    assert {'archive:guild'} in condition_predicates
    assert any('material:stock' in ps for ps in condition_predicates)
    assert any(l.exceptions > 0 for l in laws if l.target == 'account:observance')


def test_originates_conflict_regularity_and_missing_relation_questions():
    f = base_fabric()
    record = inquiry_record(f, 'district', context={'period': '1842'}, max_questions=128)
    kinds = {(q.subject.key, q.predicate, q.kind) for q in record.questions}
    assert ('D8', 'rule:authority', 'RESOLVE_CONFLICT') in kinds
    assert ('D7', 'account:observance', 'TEST_LAW') in kinds
    assert ('D6', 'archive:guild', 'COMPLETE_RELATION') in kinds
    d7 = next(q for q in record.questions
              if q.subject.key == 'D7' and q.kind == 'TEST_LAW')
    assert d7.reason == 'condition_matches_target_unobserved'
    assert d7.priority > 0 and d7.evidence
    assert record.snapshot_digest == f.snapshot_digest


def test_revision_is_retained_and_contradicted_regularity_is_recorded():
    f0 = base_fabric()
    before = inquiry_record(f0, 'district', context={'period': '1842'})
    old_exact = next(l for l in before.laws if l.target == 'account:observance'
                     and l.conditions == (('archive:guild', '"active"'),))
    assert old_exact.exceptions == 0
    f1 = f0.admit(account_bundle(extra={'D7': 'absent'}))
    after = inquiry_record(f1, 'district', context={'period': '1842'})
    revised = next(l for l in after.laws if l.target == 'account:observance'
                   and l.conditions == (('archive:guild', '"active"'),))
    assert revised.exceptions == 1 and revised.support == 3 and revised.coverage == 4
    delta = compare_inquiries(before, after)
    assert old_exact in delta.contradicted
    assert revised in delta.added
    assert delta.before != delta.after
    assert not any(q.subject.key == 'D7' and q.kind == 'TEST_LAW' for q in after.questions)
    assert len(f1.history) == len(f0.history) + 1


def test_no_fixed_instrument_vocabulary_and_bounded_controls():
    import importlib.util
    text = Path(importlib.util.find_spec('UNIVERSAL_INQUIRY_ENGINE').origin).read_text().lower()
    for token in ('survey', 'respondent', 'questionnaire', 'barometer', 'world values',
                  'arab', 'i03', 's04', 'country', 'wave'):
        assert token not in text
    with pytest.raises(ValueError):
        discover_laws(base_fabric(), 'district', conditions_per_law=0)
    with pytest.raises(ValueError):
        discover_laws(base_fabric(), 'district', min_support=0)
    with pytest.raises(ValueError):
        rival_sets((), per_target=0)
    with pytest.raises(ValueError):
        originate_questions(base_fabric(), (), entity_kind='district', max_questions=0)
    with pytest.raises(ValueError):
        compare_inquiries('x', 'y')
    empty = EvidenceFabric.empty()
    record = inquiry_record(empty, 'district')
    assert record.laws == () and record.rivals == () and record.questions == ()
