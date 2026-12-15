from types import SimpleNamespace as N
import pytest
from mastra_transfer_reader import project_transfer


def round_of(states, request=None):
    rivals = tuple(N(predictors=(str(i),), counts=(8, 0, 8), conclusion='COMPATIBLE')
                   for i in range(len(states)))
    tests = tuple((N(conclusion=a), N(conclusion=b)) for a,b in states)
    return N(discovery=N(rivals=rivals), tests=tests, request=request)


def test_no_rule_survives_but_not_all_rules_refuted():
    before = round_of([('DEPENDS_ON_COHORT','DEPENDS_ON_COHORT')], ('Z','P'))
    after = round_of([('IMPOSSIBLE','IMPOSSIBLE')])
    reading = project_transfer([before,after])
    assert reading.next_operation.startswith('REOPEN_PRACTICE')
    assert reading.rounds[0] is before
    assert reading.rivals[0]['strict_witness'] is after.tests[0][0]
    assert reading.request is None


def test_measurement_and_unseen_distinct():
    r = project_transfer([round_of([('IMPOSSIBLE','DEPENDS_ON_COHORT')], ('Z','P'))])
    assert r.rivals[0]['status'].startswith('UNSEEN_PROFILE')
    assert r.next_operation.startswith('OFFER_EXACT')
    assert r.request == ('Z','P')


def test_empty_and_unresolved_are_not_contradiction():
    assert project_transfer([round_of([])]).next_operation.startswith('RECONSIDER')
    assert project_transfer([round_of([('DEPENDS_ON_COHORT','ALL_COHORTS')])]).next_operation.startswith('RETAIN_UNRESOLVED')
    assert project_transfer([round_of([('ALL_COHORTS','ALL_COHORTS')])]).next_operation.startswith('RETAIN_SURVIVING')


def test_refuse_invalid_monotonicity_and_missing_round():
    with pytest.raises(ValueError, match='NONMONOTONE'):
        project_transfer([round_of([('ALL_COHORTS','IMPOSSIBLE')])])
    with pytest.raises(ValueError, match='NO_TRANSFER_RESULT'):
        project_transfer([])
