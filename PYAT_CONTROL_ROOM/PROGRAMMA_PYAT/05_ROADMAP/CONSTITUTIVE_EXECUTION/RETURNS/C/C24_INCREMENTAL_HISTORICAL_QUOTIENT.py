"""C24: query-relative incremental continuation over incumbent MASTRA.

Compose with A23 exposure.py (6fc4f275eeca94f46c053c06f82d72778b27d87c)
and MASTRA field.py (1a213a8e7d26eb60669dfeab2e152aea051a1ac8).
This is NOT a general history equivalence or full historical-cost report.
"""
from collections import Counter
from dataclasses import dataclass


@dataclass(frozen=True)
class Course:
    key: str
    demand: tuple[str, ...]
    withdrawn: tuple[str, ...] = ()
    forbidden: tuple[str, ...] = ()


@dataclass(frozen=True)
class Suffix:
    activities: tuple[str, ...]
    burdens: tuple[tuple[str, int], ...]
    vetoes: tuple[str, ...]
    sources: tuple[tuple[str, str], ...]


@dataclass(frozen=True)
class Branch:
    exposure: tuple[str, ...]
    # All named requests evaluated against the SAME compatible history.
    answers: tuple[tuple[str, str, tuple[Suffix, ...]], ...]
    witness_scope: tuple
    witness: object


@dataclass(frozen=True)
class Reading:
    scope: tuple
    record: object
    claims: tuple
    queries: tuple[Course, ...]
    branches: tuple[Branch, ...]
    prefix_classes_examined: int


def read_suffix(field, record, claims, requests, *, admitted, budget=128,
                route_budget=128, full_reference=False):
    """Conserve joint exposure x future opportunity profiles.

    Requests are strictly prospective and compare alternative interventions,
    NOT simultaneous demands unless caller explicitly conjoins activities.
    Every returned suffix is inclusion-minimal within its one fixed prefix.
    Prior stocks/costs/events remain in a witness and reopenable root.
    Histories are not counted, selected or weighted. No empirical law issued.
    """
    from exposure import validate_exposures, exposure_signature
    from mastra.families import Held
    claims, requests, admitted = tuple(claims), tuple(requests), frozenset(admitted)
    retain = validate_exposures(field, record, claims, admitted, budget)
    if (not requests or type(route_budget) is not int or route_budget < 1
            or any(type(q) is not Course or not q.key or not q.demand
                   for q in requests)
            or len({q.key for q in requests}) != len(requests)):
        raise ValueError("invalid prospective inquiry")
    future = {k for k, a in field.rules.items() if a.at > record.through}
    for q in requests:
        if not set(q.demand + q.forbidden) <= future:
            raise Held("past/unknown action in future-only query")
    # Existing owner signature retains exposure bits, cross-cut exclusions,
    # and capped stock balances. Do not collapse prior burden/provenance
    # unless the consumer explicitly asks only for prospective increments.
    worlds = (field.prefixes(record, admitted=admitted, budget=budget)
              if full_reference else
              field._prefixes(record, admitted, budget, retain))
    if not worlds:
        raise Held("no exhaustive compatible histories")
    rows = {}
    for world in worlds:
        past = world.prefix
        if (past is None or past.record != record
                or world.scope[:3] != field.scope[:3]):
            raise Held("unbound historical prefix")
        exposure = exposure_signature(claims, past.occurred)
        answers = []
        for q in requests:
            answer = world.options(q.demand, withdrawn=q.withdrawn,
                                   forbidden=q.forbidden, budget=route_budget)
            if (answer.scope != world.scope or not answer.exhaustive
                    or answer.state not in ("FEASIBLE", "BLOCKED_IN_MODEL")
                    or (answer.state == "FEASIBLE") != bool(answer.routes)):
                raise Held("unresolved or truncated prospective support")
            suffixes = []
            for route in answer.routes:
                if not past.occurred <= route.activities:
                    raise Held("route discarded its committed history")
                if route.unresolved:
                    raise Held("unresolved route")
                keys = tuple(sorted(route.activities - past.occurred))
                if not set(keys) <= future:
                    raise Held("unbound past activity in suffix")
                costs = Counter()
                for k in keys:
                    costs.update(field.rules[k].burdens)
                suffixes.append(Suffix(keys, tuple(sorted(costs.items())),
                    tuple(sorted(route.vetoes)),
                    tuple((k, field.rules[k].source) for k in keys)))
            # Keep every minimal future suffix, not just a cheapest route.
            ordered = tuple(sorted(set(suffixes), key=lambda s:s.activities))
            answers.append((q.key, answer.state, ordered))
        signature = exposure, tuple(answers)
        rows.setdefault(signature, Branch(*signature, world.scope, past))
    return Reading(field.scope, record, claims, requests,
                   tuple(rows.values()), len(worlds))


def same_effects(left, right):
    """Equality of one named question, never global historical equality."""
    return ((left.scope, left.record, left.claims, left.queries)
            == (right.scope, right.record, right.claims, right.queries)
            and {(b.exposure, b.answers) for b in left.branches}
            == {(b.exposure, b.answers) for b in right.branches})


def test_actual_mastra_suffix_projection():
    from exposure import Exposure
    from mastra.field import Activity, Field, Record
    f = Field("C24","fixture",4,{"stock":0},(
        Activity("school",0,("p",),"school",yields={"stock":2},
                 excludes=("workshop","visit")),
        Activity("workshop",0,("p",),"workshop",yields={"stock":2}),
        Activity("noise",0,("p",),"irrelevant"),
        Activity("renew",1,("office",),"renew",requires={"stock":1}),
        Activity("visit",2,("p",),"office",uses={"stock":1},
                 veto=("gate",),burdens={"p":3}),
        Activity("replacement",2,("p",),"collective",uses={"stock":1},
                 veto=("union",),burdens={"p":1}),
    ),committed=("renew",))
    r = Record(f.scope,0,(),"fictional record")
    x = Exposure(f.scope,"instruction","p",(("school",),("workshop",)),"mapping")
    qs = (Course("visit",("visit",)),Course("substitute",("replacement",)),
          Course("closed",("visit",),withdrawn=("gate",)))
    kw = dict(admitted=(r,x))
    full = read_suffix(f,r,(x,),qs,full_reference=True,**kw)
    fast = read_suffix(f,r,(x,),qs,**kw)
    assert same_effects(full,fast)
    assert (full.prefix_classes_examined, fast.prefix_classes_examined)==(6,3)
    assert {b.answers[0][1] for b in fast.branches}=={"FEASIBLE","BLOCKED_IN_MODEL"}
    assert all(b.answers[2][1]=="BLOCKED_IN_MODEL" for b in fast.branches)
    assert all(b.exposure==("instruction",) for b in fast.branches)


def test_actual_mastra_suffix_refuses_incomplete():
    import pytest
    from exposure import Exposure
    from mastra.field import Activity, Field, Record
    from mastra.families import Held
    f=Field("C24","fixture",3,{"x":1},(
        Activity("a",0,("p",),"a"),
        Activity("b",1,("p",),"b")))
    r=Record(f.scope,0,(),"fixture")
    c=Exposure(f.scope,"A","p",(("a",),),"mapping")
    with pytest.raises(Held):
        read_suffix(f,r,(c,),(Course("past",("a",)),),admitted=(r,c))
    with pytest.raises(Held):
        read_suffix(f,r,(c,),(Course("b",("b",)),),admitted=(r,c),budget=1)
