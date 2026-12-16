"""Regression of the actual C103 entry/read path at controlled owner boundaries."""
from dataclasses import replace
from types import SimpleNamespace as N
import pytest
import C103_CONDITIONAL_COHORT as conditional
import C75_PARTICIPATION_BRIDGE as bridge
import C101R_JOINT_DISTRIBUTION as material
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C73_RELATIONAL_POSITIONS import Claim, PositionIntent
from C97_SITUATED_PARTICIPATION import Prepared as Situated, Search
from C80_COMMON_COHORT_CONTRAST import Comparison, Query
from C102_COHORT_DISTRIBUTION import Request as Distribution


@pytest.fixture
def operand(monkeypatch):
    root = 'controlled material root'
    courses = 'controlled reproductive derivation'
    claims = (Claim('care', 'bearer', (('act',),), 'controlled claim'),)
    withdrawals = ((),)
    search = Search(courses, None, (), 1, (), withdrawals, 'controlled search')
    situated = Situated(search, (), 1, 'controlled correspondence')
    intent = bridge.ParticipationIntent(root, None, claims, (), 1, (), withdrawals, 'controlled intent', situated)
    prepared = bridge.Prepared(intent, ())
    pos = PositionIntent(root, claims, withdrawals, 'controlled position', courses)
    query = Query('care-query', ('care',), 1, (), 'controlled query')
    comparison = Comparison(prepared, (query,), 'controlled comparison')
    request = conditional.Request(Distribution(comparison, pos, 'controlled distribution'), 'controlled inquiry')
    admitted = (prepared, pos, query, comparison, request.base, request)
    calls = []
    def prepare(study, i, ad, limits):
        assert i == intent and limits == {}
        calls.append('bridge')
        return prepared, ()
    def read(p, *, admitted, schedule_budget):
        assert p == pos and schedule_budget == 4096
        calls.append('material')
        return material.Reading(pos, (), 0, 'UNSEARCHED_SCHEDULE_BUDGET')
    monkeypatch.setattr(bridge, '_prepare', prepare)
    monkeypatch.setattr(material, 'read', read)
    return request, admitted, calls


def test_valid_claim_reaches_owner_and_preserves_material_hold(operand):
    request, admitted, calls = operand
    out = conditional.read(None, request, admitted=admitted)
    assert calls == ['bridge', 'material', 'bridge']
    assert out.request == request and out.state == 'UNSEARCHED_MATERIAL'
    assert out.laws == () and out.packages is None and out.selected is None and out.probability is None


@pytest.mark.parametrize('change', [dict(claims=('foreign',)), dict(claims=('care','care')),
                                    dict(claims=()), dict(minimum=0), dict(minimum=2),
                                    dict(minimum=True), dict(withdrawn=('unbound',))])
def test_invalid_claim_or_query_refused_before_owner(operand, change):
    request, admitted, calls = operand
    q = replace(request.base.comparison.queries[0], **change)
    c = replace(request.base.comparison, queries=(q,))
    r = replace(request, base=replace(request.base, comparison=c))
    with pytest.raises(DiscoveryHold, match='changed conditional scope or query'):
        conditional.read(None, r, admitted=(*admitted, q, c, r.base, r))
    assert not calls


def test_revoked_query_refused_before_owner(operand):
    request, admitted, calls = operand
    with pytest.raises(DiscoveryHold, match='changed conditional scope or query'):
        conditional.read(None, request, admitted=tuple(x for x in admitted if x != request.base.comparison.queries[0]))
    assert not calls
