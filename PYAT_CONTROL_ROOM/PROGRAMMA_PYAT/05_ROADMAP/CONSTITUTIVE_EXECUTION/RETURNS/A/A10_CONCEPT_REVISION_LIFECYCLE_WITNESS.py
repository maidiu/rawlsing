"""Generated lifecycle-only witness over exact PRE-MAIN B5 + inherited fixtures.
Run from a checkout of a75b49ea80fbcd4c50654b982efce18009090687:
PYTHONPATH=. python /path/to/this_file.py
No empirical query, R16, N10E/FF or native authorization is executed.
"""
import json
from rawlsing_next.tests.test_pre553_learned_product_lifecycle import (
    _ref, _authority, _rule, _attest, _register, _subject, _key, _select,
)
from rawlsing_next.pre553_learned_product_lifecycle import (
    LearnedProductLifecycleExecutor, LearnedProductLifecycleError,
)


def witness():
    ex = LearnedProductLifecycleExecutor()
    source = _ref('SemanticDeterminant', 'fixture-observation-scope')
    old_meaning = _ref('SemanticDeterminant', 'fixture-pooled-meaning-v1')
    new_meaning = _ref('SemanticDeterminant', 'fixture-local-meaning-v2')
    unrelated = _ref('SemanticDeterminant', 'fixture-unrelated')
    family = _ref('ProductFamily', 'fixture-concept')
    scope = _ref('SelectionScope', 'fixture-target')

    def mk(tag, determinant, dependencies=(), fam=None, sc=None):
        return _register(ex, _subject(tag, determinant_refs=(determinant,),
            dependency_refs=dependencies,
            product_family_ref=fam or _ref('ProductFamily', tag),
            selection_scope_ref=sc or _ref('SelectionScope', tag)), publish=True)

    # These are lifecycle subjects, not respondent observations or actual N10E outputs.
    evidence = mk('retained-evidence-product', source)
    old = mk('old-concept', old_meaning, (evidence.product_ref,), family, scope)
    offer = mk('dependent-offer-product', _ref('SemanticDeterminant', 'offer-policy'), (old.product_ref,))
    other = mk('unrelated-concept', unrelated, (), family, _ref('SelectionScope', 'other-target'))
    replacement = mk('corrected-concept', new_meaning, (evidence.product_ref,), family, scope)
    keys = {tag: _key(ex, v) for tag, v in [('evidence', evidence), ('concept', old), ('offer', offer), ('other', other)]}
    original = {tag: _select(ex, keys[tag], v, tag=tag) for tag, v in [('evidence', evidence), ('concept', old), ('offer', offer), ('other', other)]}
    before = ex.export_checkpoint()
    def invalidate(changed, transitions, tag):
        return ex.declare_invalidation((changed,), event_authority_ref=_authority(tag),
            event_rule_ref=_rule(tag), dependency_closure_receipt_ref=_ref('DependencyClosure', tag),
            selection_attestation_ref=_attest(tag), current_transitions=transitions)
    def must_refuse(transitions, text):
        try:
            invalidate(old_meaning, transitions, 'bad')
        except LearnedProductLifecycleError as err:
            assert text in str(err), str(err)
        else:
            raise AssertionError('unsafe current transition accepted')
        assert ex.export_checkpoint()['checkpoint_hash'] == before['checkpoint_hash']
    must_refuse({keys['concept'].ref.key: replacement.release_ref}, 'current invalidation')
    must_refuse({keys['concept'].ref.key: old.release_ref, keys['offer'].ref.key: None}, 'invalidated release')

    receipt = invalidate(old_meaning, {keys['concept'].ref.key: replacement.release_ref,
                                     keys['offer'].ref.key: None}, 'meaning-revision')
    assert set(receipt.directly_affected_release_refs) == {old.release_ref}
    assert set(receipt.transitively_affected_release_refs) == {offer.release_ref}
    assert set(receipt.unaffected_product_refs) == {evidence.product_ref, other.product_ref, replacement.product_ref}
    for x in (old, offer):
        assert ex.lifecycle_state(x.release_ref).validity == 'INVALIDATED_REBUILD_REQUIRED'
    for x in (evidence, other, replacement):
        assert ex.lifecycle_state(x.release_ref).validity == 'VALID'
    def actual_current(obj, tag):
        key = keys[tag].ref
        return obj.resolve_selection_exact(key, obj.current_selection_receipt_ref(key))
    assert actual_current(ex, 'concept').selected_release_ref == replacement.release_ref
    assert actual_current(ex, 'offer').state == 'NO_CURRENT'
    for tag, value in [('evidence', evidence), ('other', other)]:
        assert ex.current_selection_receipt_ref(keys[tag].ref) == original[tag].ref
        assert actual_current(ex, tag).selected_release_ref == value.release_ref
    try:
        ex.resolve_selection_exact(keys['concept'].ref, original['concept'].ref)
    except LearnedProductLifecycleError:
        pass
    else:
        raise AssertionError('stale selected receipt remained current')
    after = ex.export_checkpoint()
    cold = LearnedProductLifecycleExecutor.from_checkpoint(json.loads(json.dumps(after)))
    assert cold.export_checkpoint()['checkpoint_hash'] == after['checkpoint_hash']
    assert actual_current(cold, 'concept').selected_release_ref == replacement.release_ref
    assert actual_current(cold, 'offer').state == 'NO_CURRENT'
    assert cold.resolve_current_as_of(keys['concept'].ref, as_of_checkpoint=before).selected_release_ref == old.release_ref
    assert cold.resolve_current_as_of(keys['offer'].ref, as_of_checkpoint=before).selected_release_ref == offer.release_ref

    # A genuine change to retained-evidence determinants cannot take the cheap path.
    # The corrected concept shares that dependency and must now be invalidated too.
    second = invalidate(source, {keys['evidence'].ref.key: None, keys['concept'].ref.key: None}, 'observation-revision')
    assert evidence.release_ref in second.directly_affected_release_refs
    assert replacement.release_ref in second.transitively_affected_release_refs
    assert actual_current(ex, 'concept').state == 'NO_CURRENT'
    assert actual_current(ex, 'evidence').state == 'NO_CURRENT'
    assert actual_current(ex, 'other').selected_release_ref == other.release_ref
    return {'scope':'GENERATED_LIFECYCLE_FIXTURE_ONLY', 'meaning_revision':{'direct':len(receipt.directly_affected_release_refs),
        'transitive':len(receipt.transitively_affected_release_refs), 'unaffected':len(receipt.unaffected_product_refs),
        'concept':'CURRENT_SELECTED_REPLACEMENT', 'dependent_offer':'NO_CURRENT', 'unrelated_and_evidence_receipts':'UNCHANGED',
        'historical_selection':'PRESERVED', 'cold_checkpoint':'EXACT_REPLAY'},
        'observation_revision':{'direct':len(second.directly_affected_release_refs),'transitive':len(second.transitively_affected_release_refs),
        'new_concept':'NO_CURRENT','unrelated':'UNCHANGED'},
        'adverse_refusals':['missing affected key atomically refused','self replacement atomically refused','stale receipt refused'],
        'checkpoint_hash_before':before['checkpoint_hash'],'checkpoint_hash_after':after['checkpoint_hash'],
        'actual_empirical_query':'NOT_RUN','actual_R16_N10E_FF_consumer':'NOT_RUN','native_authority':False}

if __name__=='__main__':
    print(json.dumps(witness(),indent=2,sort_keys=True))
