"""Actual retained C102 material-outcome discriminant -> Study acquisition/revision."""
from dataclasses import replace
import pytest
import B08_ECONOMY_FIXTURE as fixture
from mastra.test_cycle import study
from mastra.families import Held, match
from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
from C35_TARGET_FAMILY import capture
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C75_PARTICIPATION_BRIDGE import prepare as bridge_prepare, read as bridge_read
from C80_COMMON_COHORT_CONTRAST import Query, Comparison, AcquisitionOffer
from C94_SITUATED_REPRODUCTION import (
    prepare as courses, receive as course_receive, dependencies as course_dependencies,
)
from C97_SITUATED_PARTICIPATION import Condition, Search, prepare, receive, dependencies
from test_C99_INTERINSTITUTIONAL_REPRODUCTION import fixture as course_fixture
from C102_COHORT_DISTRIBUTION import Request, read, receive_offer
from test_actual_retained_compound import reopen


def problem(study):
    source, admitted = course_fixture()
    source = replace(source, needs=source.needs[:1])
    admitted = (*admitted, source)
    courses_prepared = courses(source, admitted=admitted)
    admitted = (*admitted, *course_dependencies(courses_prepared))
    snapshot = capture(study)
    axes = {a.name: a for a in snapshot.axes}
    conditions = tuple(
        Condition(k, template, 'worker', tick, tick, ('worker',),
                  match(**{k: axes[k].states[-1]}),
                  ((k, axes[k].ref, axes[k].reading),),
                  'independently warranted institutional role prerequisite', component)
        for k, template, tick, component in (('Y', 'labor', 6, 'work'),
                                              ('P', 'assist', 7, 'household')))
    search = Search(courses_prepared, snapshot, conditions, 1,
                    (('Y',), ('P',), ('Y', 'P')), ((), ('company',)),
                    'one independently warranted finite bearer frame')
    admitted = (*admitted, snapshot, *conditions, search)
    prepared = prepare(study, search, admitted=admitted)
    admitted = (*admitted, *dependencies(prepared))
    intent = receive(study, prepared, admitted=admitted,
                     warrant='independent cross-institutional scientific correspondence')
    admitted = (*admitted, intent)
    bridge = bridge_prepare(study, intent, admitted=admitted)
    admitted = (*admitted, bridge, *(m for _, _, m in bridge.correspondence))
    bridge_read(study, bridge, admitted=admitted)
    queries = (Query('base', ('work-care',), 1, (), 'same law baseline'),
               Query('withdrawn', ('work-care',), 1, ('company',), 'same law withdrawal'))
    comparison = Comparison(bridge, queries, 'independently warranted common finite law')
    admitted = (*admitted, *queries, comparison)
    position = course_receive(
        bridge.intent.derivation.search.courses, admitted=admitted,
        withdrawals=bridge.intent.withdrawals, warrant='joint distribution correspondence')
    admitted = (*admitted, position)
    request = Request(comparison, position, 'joint distribution correspondence')
    admitted = (*admitted, request)
    result = read(study, request, admitted=admitted)
    return result, request, admitted, conditions


def retained_study(tmp_path):
    economy = fixture.acquire(tmp_path, 'ALIGNED')
    owner = study(economy)
    owner.learn('XWYZ')
    owner.learn('XWPQ')
    return economy, owner


def test_actual_c102_discriminant_acquires_revises_and_reenters(tmp_path):
    economy, owner = retained_study(tmp_path)
    before, request, admitted, conditions = problem(owner)
    assert before.state == 'COMPLETE_BOUNDED_COHORT_DISTRIBUTION'
    assert before.packages == ((('Y', 'P'),),) and len(before.laws) == 9
    assert before.selected is None and before.probability is None
    with pytest.raises(DiscoveryHold):
        read(owner, request, admitted=admitted, schedule_budget=0)
    offer = AcquisitionOffer(('Y', 'P'), tuple('XWYP'),
                             'separately admitted generated material-outcome discriminant')
    bound = (*admitted, before, offer)
    calls = []

    def issuer(axes):
        calls.append(axes)
        return fixture.issue_followup(economy, targets=axes)[0]

    def forbidden(axes):
        raise AssertionError('no fresh source job is authorized')

    for invalid in (replace(offer, focus=('Y',)), replace(offer, request=tuple('XWYQ'))):
        with pytest.raises(DiscoveryHold):
            receive_offer(owner, request, before, invalid,
                          admitted=(*bound, invalid), issuer=issuer, jobs=1)
    with pytest.raises(DiscoveryHold):
        receive_offer(owner, request, before, offer, admitted=admitted, issuer=issuer, jobs=1)
    forged = replace(before, laws=before.laws[:-1])
    with pytest.raises(DiscoveryHold, match='changed cohort distribution inquiry'):
        receive_offer(owner, request, forged, offer,
                      admitted=(*bound, forged), issuer=issuer, jobs=1)
    revoked = tuple(x for x in bound if x is not conditions[0])
    with pytest.raises(DiscoveryHold):
        receive_offer(owner, request, before, offer,
                      admitted=revoked, issuer=issuer, jobs=1)
    snapshot_before = capture(owner)
    held = receive_offer(owner, request, before, offer, admitted=bound,
                         issuer=forbidden, jobs=0)
    assert held.state == 'NO_ISSUER_OR_BUDGET' and held.fresh == 0
    assert capture(owner) == snapshot_before and not calls
    assert offer.request not in owner.panels

    receipt = receive_offer(owner, request, before, offer, admitted=bound,
                            issuer=issuer, jobs=1)
    assert receipt.state == 'RETAINED_CONSEQUENCE_EVIDENCE' and receipt.fresh == 1
    assert receipt.prior is before and receipt.offer is offer
    assert owner.calls == 1 and calls == [offer.request]
    assert receipt.snapshot == capture(owner)
    assert receipt.panel_ref == owner.panels[offer.request].receipt.ref
    assert receipt.product_root == owner.panels[offer.request].product_root
    with pytest.raises(DiscoveryHold):
        receive_offer(owner, request, before, offer, admitted=bound,
                      issuer=issuer, jobs=1)
    economy['path'].unlink()
    assert not economy['path'].exists()

    after, revised, admitted_after, _ = problem(owner)
    assert revised != request and after.state == 'COMPLETE_BOUNDED_COHORT_DISTRIBUTION'
    assert after.packages == ((),) and len(after.laws) == 1
    assert all(all(law.outcomes) for law in after.laws)
    assert len(before.laws) == 9 and before != after and owner.calls == 1
    owner.cold = reopen(owner.cold, economy['receipt'])
    owner.acquired[:] = [reopen(p, economy['receipt']) for p in owner.acquired]
    cold = read(owner, revised, admitted=admitted_after)
    assert cold == after and owner.calls == 1
    resolver = owner.acquired[0]._resolver
    resolver.record = replace(resolver.record, currentness='REVOKED')
    with pytest.raises((Held, DiscoveryHold, WorkloadAdmissionError)):
        read(owner, revised, admitted=admitted_after)


def test_actual_c102_retained_offer_without_fresh_issue(tmp_path):
    economy, owner = retained_study(tmp_path)
    before, request, admitted, _ = problem(owner)
    offer = AcquisitionOffer(('Y', 'P'), tuple('XWYP'),
                             'independently retained projection offer')
    owner.acquired.append(fixture.issue_followup(economy, targets=offer.request)[0])

    def forbidden(_):
        raise AssertionError('no fresh source job is authorized')

    receipt = receive_offer(owner, request, before, offer,
                            admitted=(*admitted, before, offer),
                            issuer=forbidden, jobs=0)
    assert receipt.state == 'RETAINED_CONSEQUENCE_EVIDENCE'
    assert receipt.fresh == 0 and owner.calls == 0
    after, _, _, _ = problem(owner)
    assert len(before.laws) == 9 and len(after.laws) == 1 and after.packages == ((),)
