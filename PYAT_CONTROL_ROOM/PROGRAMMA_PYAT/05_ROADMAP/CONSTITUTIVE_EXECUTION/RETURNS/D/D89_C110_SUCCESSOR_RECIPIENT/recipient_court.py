# D89: test-only helpers for the actual C110 court. No additional runtime.
def _retained_finding(study, axes):
    from fractions import Fraction
    from mastra import recipient as r
    axes = tuple(axes)
    snapshot = capture(study)
    calls = study.calls
    # Explicit independently warranted within-panel fixture contrast; no new job.
    panel = study.panels[axes]
    question = study._question(axes[-2:], (panel.receipt.ref,), Fraction(1, 2))
    finding = study.investigate(question, require_observed=True)
    product, query = r._resolve(study, finding)
    assert finding.question.axes == axes and finding.receipt.ref == panel.receipt.ref
    assert study.calls == calls and capture(study) == snapshot
    targets = tuple(map(r.exact_ref, query.target_refs))
    slice_ref = product.joint_workspace(query.ref).query_by_refs(
        targets[2:], dict(zip(targets[:2], ('0', '0')))).ref
    return finding, query.ref, slice_ref


def _check_nonissuing(out, entrance):
    from rawlsing_next.pre553_c6_seam_contextual_entrances import HELD_WORLD_STATE
    assert out.selected is out.route_probability is out.actor_state_transition is None
    assert out.cases
    for case in out.cases:
        assert case.provision.entrances and not case.provision.withheld
        assert case.empirical_state == 'CONDITIONAL_SOURCE_SUPPORT'
        for packet, world in case.provision.entrances:
            m = packet.material()
            assert m['entrance'] == entrance
            assert m['world_or_actor_issuer'] is None and m['actor_state_transition'] is None
            assert m['original_data_usable'] is False
            assert world.step['state'] == HELD_WORLD_STATE and not world.step['cells']


def _access_recipient(study, source, root, admitted, expected):
    from C70_CONSTITUTIVE_RECIPIENT import RecipientIntent, prepare, read, C6Intent
    from rawlsing_next.pre553_c6_seam_contextual_entrances import ENTRY_PARENT
    finding, query_ref, slice_ref = source
    intent = RecipientIntent(root, 'other', query_ref, finding.receipt.ref, ('0', '0'),
                            ('common-work:other',), 'independent generated role-to-source crosswalk',
                            slice_ref, (), (), 'independent fixture recipient warrant')
    bound = (*admitted, intent)
    p = prepare(study, finding, intent, admitted=bound)
    spec = C6Intent(p, ENTRY_PARENT, 'C110-access', 0)
    bound = (*bound, p, spec)
    result = read(study, finding, p, admitted=bound, c6=spec)
    _check_nonissuing(result, ENTRY_PARENT)
    assert all(c.material.state == expected and not c.usable_in_model for c in result.cases)
    return result, bound, spec


def _source_signature(reading):
    return tuple((c.empirical_state, c.empirical_source, c.law,
                  tuple(packet.ref for packet, _ in c.provision.entrances)) for c in reading.cases)


def _final_recipient_family(economy, old, new, final, admitted, baseline, mid, answer, prior_finding):
    from C98_SITUATED_RETAINED_FAMILY import (Search, prepare, dependencies, bind,
        bound_dependencies, Entrance, entrances, read)
    from C70_CONSTITUTIVE_RECIPIENT import read as read_one
    from C74_INTERPENETRATION import compose
    from mastra.families import Held
    from rawlsing_next.pre553_c6_seam_contextual_entrances import ENTRY_PARENT, ENTRY_NADIA
    from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
    from test_actual_retained_compound import reopen
    from time import perf_counter
    from fractions import Fraction
    t = perf_counter()
    old_snapshot, new_snapshot = capture(old), capture(new)
    old_calls, new_calls = old.calls, new.calls
    # Use actual C108/C109 successor objects, not a reconstructed second fixture.
    middle_intent = final.access_step.inquiry.base.base.comparison.prepared.intent
    successor = final.empirical_step.inquiry.base.base.comparison.prepared.intent
    assert successor.joined == middle_intent.joined == final.plan.access.root
    assert successor.derivation.search.courses == middle_intent.derivation.search.courses
    assert successor.snapshot == new_snapshot
    assert len(final.empirical_step.result.conditional.laws) == 1
    assert _source_signature(baseline[0]) == _source_signature(mid[0])
    assert baseline[0].prepared.intent.constitution != mid[0].prepared.intent.constitution
    # The old finding is not an in-session successor finding.
    with pytest.raises(Held):
        read_one(new, prior_finding, mid[0].prepared, admitted=mid[1], c6=mid[2])
    # Actual retained product only; no issue after the C110 acquisition.
    economy['path'].unlink()
    assert not economy['path'].exists()
    new.cold = reopen(new.cold, economy['receipt'])
    new.acquired[:] = [reopen(p, economy['receipt']) for p in new.acquired]
    finding, qref, sl = _retained_finding(new, 'XWYP')
    assert finding.rate == 1
    courses = successor.derivation.search.courses
    claim, = (c for c in courses.claims if c.key == 'work-care')
    s = Search(courses, claim.key, qref, finding.receipt.ref, ('0', '0'),
               'independent generated successor role-to-source crosswalk', sl, (),
               successor.withdrawals, 'independent modeled successor recipient warrant')
    full = (*admitted, s)
    prepared = prepare(s, admitted=full)
    assert prepared.state == 'COMPLETE_BOUNDED_RETAINED_COURSES'
    full = (*full, *dependencies(prepared))
    bound = bind(new, finding, prepared, admitted=full)
    full = (*full, *bound_dependencies(bound))
    actual_root = compose(successor.joined, admitted=full)
    assert actual_root.state == 'COMPLETE_BOUNDED_INTERPENETRATION'
    expected_origins = {c.field.scope: c.origins for c in actual_root.cases}
    results = []
    for entrance in (ENTRY_PARENT, ENTRY_NADIA):
        e = Entrance(entrance, 'C110-successor', 0)
        received = (*full, e)
        specs = entrances(bound, e, admitted=received)
        received = (*received, *specs)
        out = read(new, finding, bound, admitted=received, entrance=e, c6=specs)
        assert out.selection is out.route_probability is out.actor_state_transition is None
        assert tuple((path, w) for path, w, _ in out.results) == tuple(
            (p, w) for p in claim.alternatives for w in s.withdrawals)
        assert out.results
        for path, w, reading in out.results:
            _check_nonissuing(reading, entrance)
            assert {c.field_scope: c.origins for c in reading.cases} == expected_origins
            assert all(c.material.state == ('BLOCKED_IN_MODEL' if w else 'FEASIBLE')
                       and c.usable_in_model == (not w) for c in reading.cases)
            for c in reading.cases:
                assert {tuple(values) for values, _ in c.law} == {('0', '0'), ('1', '1')}
                assert all(probability == Fraction(1, 2) for _, probability in c.law)
        results.append((e, specs, received, out))
    assert old.calls == old_calls and new.calls == new_calls
    assert capture(old) == old_snapshot and capture(new) == new_snapshot
    # Revoke original access evidence, not merely the derived successor packet.
    e, specs, received, out = results[-1]
    with pytest.raises(DiscoveryHold):
        read(new, finding, bound, admitted=tuple(x for x in received if x != answer),
             entrance=e, c6=specs)
    # Actual retained source revocation must invalidate the complete recipient family.
    resolver = new.acquired[0]._resolver
    record = resolver.record
    try:
        resolver.record = replace(record, currentness='REVOKED')
        with pytest.raises((Held, WorkloadAdmissionError)):
            read(new, finding, bound, admitted=received, entrance=e, c6=specs)
    finally:
        resolver.record = record
    print('D89 actual successor recipient:', len(out.results), 'courses/withdrawals per entrance;',
          len(actual_root.cases), 'historical fields;', round(perf_counter()-t, 3), 's', flush=True)
