import pytest
from mastra.field import Activity as A, Field


def town(*, renewal=True, clinic=True, rights=False, as_of=3, committed=()):
    rules = [
        A("parish", 0, ("parish","family"), "charter", {"seat":1}, {"care":1,"notice":1},
          burdens={"family.dues":3}, veto=() if rights else ("parish",)),
        A("mutual", 0, ("union","family"), "roster", {"volunteer":1}, {"care":1},
          burdens={"neighbour.hours":4}, veto=("union",), admitted=clinic),
        A("shift", 1, ("parent","firm"), "payroll", {"care":1}, {"pay":1}),
        A("other_shift", 1, ("other","firm"), "payroll", {"care":1}),
        A("meeting", 1, ("parish","public"), "forum", requires={"notice":1}),
        A("renew", 2, ("cooperative","parent"), "amendment", {"pay":1}, {"care":1},
          admitted=renewal, admission_known_at=2, veto=("cooperative",)),
        A("return", 3, ("parent","firm"), "roster", {"care":1}),
    ]
    return Field("ward", "history-A", as_of, dict(seat=1, volunteer=1, care=0,
                 pay=0,notice=0), rules, committed=committed)


def test_shared_control_substitutes_and_cross_field_conversion():
    t = town()
    o = t.options(["shift"])
    assert len(o.routes) == 2 and o.cuts == ({"union","parish"},)
    assert {tuple(r.burdens) for r in o.routes} == {("family.dues",),("neighbour.hours",)}
    assert t.options(["shift","meeting"]).cuts == ({"parish"},)
    assert t.options(["shift"],withdrawn=["parish"]).state == "FEASIBLE"
    assert t.options(["shift"],budget=1).cuts is None
    assert town(rights=True).options(["shift"]).cuts == ()
    assert t.options(["shift","other_shift"]).state == "FEASIBLE"
    assert t.options(["shift","other_shift","return"]).cuts == ({"cooperative"},{"parish"},{"union"})


def test_history_access_reproduction_unknown_and_commitment():
    t = town(clinic=False)
    assert all(t.options([one]).state == "FEASIBLE" for one in ["shift","other_shift"])
    assert t.options(["shift","other_shift"]).state == "BLOCKED_IN_MODEL"
    assert t.options(["shift","return"]).state == "FEASIBLE"
    assert town(clinic=False,renewal=False).options(["shift","return"]).state == "BLOCKED_IN_MODEL"
    assert town(clinic=False,as_of=1).options(["shift","return"]).state == "CONTINGENT"
    assert town(clinic=None).options(["shift"],withdrawn=["parish"]).state == "CONTINGENT"
    fixed = town(committed=["parish","shift"])
    assert fixed.options(["meeting"],withdrawn=["parish"]).state == "FEASIBLE"
    with pytest.raises(ValueError):
        fixed.options(["meeting"],forbidden=["shift"])
    with pytest.raises(ValueError):
        town(clinic=False,committed=["shift","other_shift"])


def test_route_receipt_order_is_not_solver_enumeration_order():
    t = town(clinic=None)
    o = t.options(["shift"])
    assert o.exhaustive and len(o.routes) == 2
    assert not o.routes[0].unresolved and o.routes[1].unresolved
    assert t._result(tuple(reversed(o.routes)), True, 2048) == o
    assert t.options(["shift"]) == o
    partial = t._result(tuple(reversed(o.routes)), False, 2048)
    assert partial.routes == o.routes
    assert not partial.exhaustive and partial.cuts is None
