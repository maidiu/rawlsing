"""Actual retained generated I03/S04 plus material/access/empirical C110 court.

B08's real retained Study supplies the scientific snapshot; the C99/C107
material root remains the explicit generated institutional fixture. This court
executes C103-C110 owners end to end through the actual retained reader.
"""
from dataclasses import replace

import pytest

from B08_ECONOMY_FIXTURE import issue_followup
from mastra.families import match
from mastra.test_cycle import study as make_study
from test_C102_RETAINED_ACQUISITION import retained_study
from test_C99_INTERINSTITUTIONAL_REPRODUCTION import fixture as course_fixture
from C35_TARGET_FAMILY import capture
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C73_RELATIONAL_POSITIONS import fields
from C75_PARTICIPATION_BRIDGE import prepare as bridge_prepare
from C80_COMMON_COHORT_CONTRAST import Query, Comparison
from C93_SITUATED_OPPORTUNITIES import prepare as opportunities, dependencies as root_dependencies
from C94_SITUATED_REPRODUCTION import prepare as courses, receive as course_receive, dependencies as course_dependencies
from C95_SITUATED_ACCESS_REVISION import Answer, Batch, prepared_dependencies, resolve
from C97_SITUATED_PARTICIPATION import Condition, Search, prepare, receive, dependencies
from C102_COHORT_DISTRIBUTION import Request
from C103_CONDITIONAL_COHORT import Request as Conditional, read as conditional_read
from C104_JOINT_INQUIRY import Inquiry, Question, Receipt, read as joint_read
from C106_ROLE_ACCESS_RELATIONS import AccessHold
from C107_JOINED_ACCESS import prepare as joined_prepare, read as joined_read
from C107_JOINED_ACCESS import revised_components, _scope_transport
from C108_RECONSTRUCTION import Plan as AccessPlan, advance as access_advance
from C109_EMPIRICAL_REGENERATION import _addition
from C110_JOINT_REGENERATION import Plan as JointPlan, JointHold, advance as joint_advance


def actual_problem(owner, other_available=None):
    source, admitted = course_fixture(other_available)
    source = replace(source, needs=source.needs[:1])
    admitted = (*admitted, source)
    prepared_courses = courses(source, admitted=admitted)
    admitted = (*admitted, *course_dependencies(prepared_courses))
    snapshot = capture(owner)
    axes = {a.name: a for a in snapshot.axes}
    conditions = tuple(
        Condition(k, template, 'worker', tick, tick, ('worker',),
                  match(**{k: axes[k].states[-1]}),
                  ((k, axes[k].ref, axes[k].reading),), 'warrant', component)
        for k, template, tick, component in (('Y', 'labor', 6, 'work'), ('P', 'assist', 7, 'household')))
    search = Search(prepared_courses, snapshot, conditions, 1,
                    (('Y',), ('P',), ('Y', 'P')), ((), ('company',)), 'frame')
    admitted = (*admitted, snapshot, *conditions, search)
    prepared = prepare(owner, search, admitted=admitted)
    admitted = (*admitted, *dependencies(prepared))
    intent = receive(owner, prepared, admitted=admitted, warrant='source correspondence')
    admitted = (*admitted, intent)
    bridge = bridge_prepare(owner, intent, admitted=admitted)
    admitted = (*admitted, bridge, *(m for _, _, m in bridge.correspondence))
    queries = (Query('base', ('work-care',), 1, (), 'baseline'),
               Query('withdrawn', ('work-care',), 1, ('company',), 'withdrawal'))
    comparison = Comparison(bridge, queries, 'law')
    admitted = (*admitted, *queries, comparison)
    position = course_receive(bridge.intent.derivation.search.courses, admitted=admitted,
                              withdrawals=bridge.intent.withdrawals, warrant='material')
    admitted = (*admitted, position)
    request = Request(comparison, position, 'joint')
    admitted = (*admitted, request)
    return request, admitted


def test_actual_retained_c110_stages_material_access_and_additive_empirical_revision(tmp_path):
    economy, owner = retained_study(tmp_path)
    request, admitted = actual_problem(owner, None)
    conditional = Conditional(request, 'real retained fixed constitution')
    admitted = (*admitted, conditional)
    initial = conditional_read(owner, conditional, admitted=admitted,
                               table_budget=2048, package_budget=512, pair_budget=512)
    assert initial.state == 'COMPLETE_BOUNDED_CONDITIONAL_COHORT'
    unknown = tuple((scope, key) for scope, _, keys in initial.views for key in keys)
    assert unknown == ((initial.views[0][0], 'common-work:other'),
                       (initial.views[0][0], 'household:care:other:elder'),
                       (initial.views[0][0], 'work:care:other:elder'))
    offers = request.comparison.prepared.intent.offers
    questions = tuple(Question('emp' + str(i), 'empirical', axes, 'independent offered real count')
                      for i, axes in enumerate(offers))
    questions += tuple(Question('acc' + str(i), 'access', key, 'independent offered access receipt')
                       for i, key in enumerate(unknown))
    inquiry = Inquiry(conditional, questions, 'real retained joint inquiry')
    admitted = (*admitted, *questions, inquiry)
    joint = joint_read(owner, inquiry, admitted=admitted, check_budget=4096, package_budget=512)
    assert joint.state == 'COMPLETE_BOUNDED_JOINT_INQUIRY'
    assert joint.surviving_laws == tuple(range(9))

    root = inquiry.base.base.comparison.prepared.intent.joined
    work = next(c for c in root.components if c.identities.component == 'work')
    answer = Answer('labor', 6, 'worker', 'other', False,
                    'independent dated work access denial', 'real retained work institution')
    batch = Batch(work.terminal, (answer,), 'exact work access evidence')
    admitted = (*admitted, answer, batch)
    joined = joined_prepare(owner, inquiry, admitted=admitted, batches=(('work', batch),))
    assert joined.state == 'COMPLETE_BOUNDED_JOINED_ROLE_RELATIONS'
    assert len(joined.relations) == 3
    admitted = (*admitted, joined, *joined.relations)
    correlated = joined_read(owner, joined, admitted=admitted,
                             check_budget=2000000, package_budget=4096, join_budget=4096)
    assert correlated.state == 'COMPLETE_BOUNDED_CORRELATED_INQUIRY'
    assert len(correlated.cubes) == 36
    assert correlated.packages == (('emp2', 'acc1', 'acc2'),)

    revision = dict(joined.revisions)['work']
    admitted = (*admitted, *prepared_dependencies(revision))
    after = opportunities(revision.search, admitted=admitted)
    admitted = (*admitted, *root_dependencies(after))
    resolved = resolve(revision, after, admitted=admitted)
    admitted = (*admitted, resolved)
    warrant = 'independently received real retained component revision'
    regenerated = (('work', after),)
    components = revised_components(owner, joined, regenerated, admitted=admitted, warrant=warrant)
    admitted = (*admitted, *components, *(x.terminal for x in components))
    maps = tuple(_scope_transport(fields(a.terminal, admitted=admitted), fields(b.terminal, admitted=admitted))
                 for a, b in zip(root.components, components))
    historical = root.historical_compatibility
    if historical is not None:
        rows = tuple(replace(row, choices=tuple(replace(q, scope=m[q.scope]) for q, m in zip(row.choices, maps)))
                     for row in historical.rows)
        historical = replace(historical, rows=rows, warrant='independent actual transported origin support')
        admitted = (*admitted, historical)
    candidate = replace(root, components=components, historical_compatibility=historical,
                        warrant='independent real retained recomposed join')
    admitted = (*admitted, candidate)
    aplan = AccessPlan(joined, regenerated, candidate, warrant)
    admitted = (*admitted, aplan)
    for _ in range(30):
        astep = access_advance(owner, aplan, admitted=admitted)
        if not astep.pending:
            break
        admitted = (*admitted, *astep.pending)
    assert astep.state == 'COMPLETE_BOUNDED_CORRELATED_INQUIRY'
    assert astep.audit == (73, 45, 9, 649, 397)
    assert astep.retired[0][1] is False

    fresh = issue_followup(economy, targets=tuple('XWYP'))[0]
    new_owner = make_study(economy)
    new_owner.learn('XWYZ')
    new_owner.learn('XWPQ')
    new_owner.acquired.append(fresh)
    new_owner.learn('XWYP')
    new_snapshot = capture(new_owner)
    assert len(_addition(capture(owner), new_snapshot)) == 16
    admitted = (*admitted, new_snapshot)
    retired_question, retired_value = astep.retired[0]
    prior = Receipt(inquiry, retired_question, retired_value,
                    'independent dated work access denial', 'exact work batch')
    admitted = (*admitted, prior)
    joint_plan = JointPlan(aplan, new_snapshot, (prior,),
                           'real retained joint access and additive empirical revision')
    admitted = (*admitted, joint_plan)
    for _ in range(80):
        final = joint_advance(owner, new_owner, joint_plan, admitted=admitted,
                              check_budget=2000000, package_budget=4096, join_budget=4096)
        if not final.pending:
            break
        admitted = (*admitted, *final.pending)
    assert final.state == 'COMPLETE_BOUNDED_CORRELATED_INQUIRY'
    assert final.audit == ((73, 45, 9, 649, 397), (36, 36, 36), (45, 9, 1, 397, 45), (36, 4, 4))
    assert final.discharged == ((prior, False),)
    assert final.carried == ()
    assert final.empirical_step is not None
    assert final.empirical_step.state == 'COMPLETE_BOUNDED_CORRELATED_INQUIRY'
    assert final.empirical_step.result.selected is None
    assert final.empirical_step.result.probability is None

    wrong = replace(prior, value=True)
    conflict_plan = replace(joint_plan, receipts=(wrong,))
    conflict_admitted = (*admitted, wrong, conflict_plan)
    conflicted = joint_advance(owner, new_owner, conflict_plan, admitted=conflict_admitted,
                               check_budget=2000000, package_budget=4096, join_budget=4096)
    assert conflicted.state == 'INCONSISTENT_ACCESS_RECEIPT'
    assert conflicted.conflicts == ((wrong, False),)
    assert conflicted.empirical_step is None

    revoked = tuple(x for x in admitted if x is not answer)
    with pytest.raises((AccessHold, DiscoveryHold, JointHold)):
        joint_advance(owner, new_owner, joint_plan, admitted=revoked,
                      check_budget=2000000, package_budget=4096, join_budget=4096)
