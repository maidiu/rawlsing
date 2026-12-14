"""From independently modeled routes to tests of necessary report patterns.

The payer of a fee, the holder of a veto and the subject reporting an
activity need not coincide. A reporting implication must be separately
supplied. An unmarked alternative can defeat the entire reporting test.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from math import prod
import z3 as z

from mastra.families import Held, separate
from mastra.field import minimal_hits
from mastra.predict import cells
from mastra.rivals import _receive


@dataclass(frozen=True)
class Report:
    axis: str
    target: object
    reading: object
    # What a report refers to and the separately warranted implication.
    subject: str
    period: str
    warrant: str


@dataclass(frozen=True)
class Account:
    name: str
    scope: tuple
    basis_ref: object
    demand: tuple
    success: Report
    # Each activity entails a positive report under this hypothesis.
    markers: tuple
    # Maximum tolerated incompatible fraction among reported successes.
    tolerance: F
    warrant: str
    # Optional measured location, exact canonical state per position axis.
    position: tuple = ()


@dataclass(frozen=True)
class Test:
    account: Account
    access: object
    # Each minimal set is a disjunction of reports. All are required.
    clauses: tuple
    known_clauses: tuple
    unavailable: tuple
    focus: tuple
    conclusion: str
    proof: object = None
    observation: object = None


@dataclass(frozen=True)
class Revision:
    grounds: tuple
    tests: tuple
    request: tuple | None
    held: tuple


def _marker_status(study,r,domains):
    if not all((r.axis,r.subject,r.period,r.warrant)):
        raise Held("unqualified report implication")
    if r.axis not in study.refs:
        return "ABSENT_ITEM"
    if study.refs[r.axis]!=r.target or study.meanings[r.axis]!=r.reading:
        raise Held("report identity or interpretation changed")
    if r.axis not in domains:
        try:
            study._read((r.axis,))
        except Held as exc:
            return str(exc)
        return "NOT_IN_LEARNED_PANELS"
    m = r.reading
    if (not m.positive or not m.negative or m.positive & m.negative
            or not m.positive|m.negative <= set(domains[r.axis])):
        raise Held("invalid report polarity")
    # States outside the two sets remain unevaluable.
    return None


def _test(study,field,account,evidence,offers,route_budget):
    basis,domains,bs = evidence
    a = account
    if (not a.warrant or not a.name or a.scope!=field.scope or a.basis_ref!=study.basis_ref
            or type(a.tolerance) is not F or not 0<=a.tolerance<1):
        raise Held("unbound account or reporting tolerance")
    pos = dict(a.position)
    if (len(pos)!=len(a.position) or not pos.keys()<=set(study.positions)
            or any(v not in domains.get(k,()) for k,v in pos.items())):
        raise Held("unbound position")
    access = field.options(a.demand,budget=route_budget)
    markers = {}
    reports = {}
    for k,r in a.markers:
        if k not in field.rules or reports.setdefault(r.axis,r)!=r:
            raise Held("incoherent activity correspondence")
        markers.setdefault(k,set()).add(r.axis)
    if a.success.axis in reports:
        raise Held("circular success report")
    missing = {}
    def finish(label,clauses=(),known=(),focus=(),proof=None,obs=None):
        return Test(a,access,clauses,known,tuple(missing.items()),focus,label,proof,obs)
    if not access.exhaustive:
        return finish("UNSEARCHED_ROUTES")
    if access.state!="FEASIBLE":
        return finish(access.state)
    routes = [(route,set().union(*(markers.get(k,()) for k in route.activities)))
              for route in access.routes]
    relevant = set().union(*(m for _,m in routes))
    for r in (a.success,*(reports[k] for k in sorted(relevant))):
        reason = _marker_status(study,r,domains)
        if reason:
            missing[r.axis] = reason
    if a.success.axis in missing:
        return finish("NO_SUCCESS_REPORT")
    # Any feasible course contains a minimal one. Additional actions can
    # add reporting obligations but cannot erase those on the subcourse.
    def clauses(known_only):
        # Missing items cannot deny an activity. Nor can a route with
        # missing required markers certify full reporting support.
        return minimal_hits([frozenset(m-missing.keys()) for route,m in routes
                             if not known_only or (not route.unresolved and
                                                   not (m & missing.keys()))],2048)
    all_c,known = clauses(False),clauses(True)
    if all_c is None or known is None:
        return finish("UNSEARCHED_CLAUSES")
    if not known:
        return finish("NO_NECESSARY_REPORT")
    if missing and not all_c and known==(frozenset(),):
        return finish("MISSING_REPORT")
    names = sorted(set().union(*known,*all_c))
    focus = (*pos,a.success.axis,*names)
    study._roles(focus)
    offset = len(pos)
    def flag(c):
        if c[:offset]!=tuple(pos.values()) or c[offset] not in a.success.reading.positive:
            return None
        values = dict(zip(names,c[offset+1:]))
        # A certain conflict needs explicit denials covering every possible
        # route. For a clean pass even a known route must have all markers.
        def denied(clause):
            return all(values[k] in reports[k].reading.negative for k in clause)
        def unsupported(clause):
            return all(values[k] not in reports[k].reading.positive for k in clause)
        return (any(map(denied,all_c)),any(map(unsupported,known)))

    def counts(table):
        totals = [0,0,0]
        for c,n in table.items():
            flags = flag(c)
            if flags is not None:
                totals[0] += n
                for j,yes in enumerate(flags,1):
                    if yes:
                        totals[j] += n
        return tuple(totals)

    def classify(table):
        success,low,high = counts(table)
        allowed = a.tolerance.numerator*success
        return z.If(success==0,0,z.If(low*a.tolerance.denominator>allowed,1,
                    z.If(high*a.tolerance.denominator<=allowed,2,3)))
    sep = separate(domains,basis,bs,focus,classify,offers)
    if sep.selected is None:
        return finish("NO_SUFFICIENT_OFFER",all_c,known,focus,sep)
    if sep.selected:
        return finish("UNRESOLVED",all_c,known,focus,sep)
    result = ("NO_REPORTED_SUCCESS","CONTRADICTED","NOT_CONTRADICTED",
              "REPORT_OR_ACCESS_UNRESOLVED")[z.simplify(classify(sep.example)).as_long()]
    obs = None
    for panel in study.panels.values():
        if set(focus)<=set(panel.axes):
            ix = tuple(panel.axes.index(k) for k in focus)
            table = {}
            for row,n in cells(panel.receipt):
                key = tuple(row[i] for i in ix)
                table[key] = table.get(key,0)+n
            counter = tuple((c,n) for c,n in table.items() if n and flag(c) and flag(c)[0])
            obs = panel.receipt.ref,counts(table),counter
            break
    return finish(result,all_c,known,focus,sep,obs)


def confront(study,accounts,*,offers,issuer=None,jobs=0,route_budget=128):
    """Test competing field accounts. Buy the smallest individually decisive
    observation first, then reopen every implication with the new evidence.
    """
    accounts,offers = tuple(accounts),tuple(map(tuple,offers))
    if (not accounts or type(jobs) is not int or jobs<0 or (jobs and issuer is None)):
        raise ValueError("supply accounts and finite authorized job budget")
    history = []
    held = {}
    while True:
        evidence = study.evidence()
        domains = evidence[1]
        menu = []
        for q in offers:
            if not q or any(k not in domains for k in q):
                held[q] = "OUTSIDE_LEARNED_FRAME"
            elif q not in held:
                study._roles(q)
                menu.append(q)
        cost = lambda q:(prod(len(domains[x]) for x in q),len(q))
        menu.sort(key=cost)
        tests = tuple(_test(study,field,a,evidence,menu,route_budget) for field,a in accounts)
        request = min((t.proof.selected for t in tests if t.conclusion=="UNRESOLVED"),
                      key=cost,default=None)
        history.append(Revision(tuple(p.receipt.ref for p in study.panels.values()),
                                tests,request,tuple(held.items())))
        if not request:
            break
        before = study.calls
        try:
            received,fresh = _receive(study,request,issuer if jobs else None)
        except Held as exc:
            jobs -= study.calls-before
            held[request] = str(exc)
            continue
        jobs -= fresh
        if not received:
            break
    return tuple(history)
