"""Detached MASTRA retained-event reader; no issuance, persistent cache or new law."""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from mastra.families import Event, Range, Held, Inconsistent, identify, match


@dataclass(frozen=True)
class Query:
    event: Event
    given: Event = match()


@dataclass(frozen=True)
class Answer:
    query: Query
    route: str
    result: Range
    # Exact counts only when a single admitted observation supports them.
    observation: tuple | None = None  # (source hash, numerator, denominator)


def _marginal(rows, axes, keep):
    indices = tuple(axes.index(a) for a in keep)
    out = defaultdict(int)
    for cell, n in rows.items():
        if n:
            out[tuple(cell[i] for i in indices)] += n
    return dict(out)


def _tables(basis, domains, constraints):
    if not basis.frame:
        raise Held("finite common retained frame required")
    total = basis.frame[1]
    tables = {}
    for b in constraints:
        _validate(Query(b.event, b.given), domains)
        if (b.basis != basis or not b.source or b.lo != b.hi or
                b.given != match() or len(b.event.cells) != 1):
            raise Held("not an exact retained cell constraint")
        n = F(b.lo) * total
        if n.denominator != 1 or not 0 <= n <= total:
            raise Held("nonintegral or invalid retained count")
        rows = tables.setdefault((b.source, b.event.axes), {})
        cell, = b.event.cells
        if cell in rows:
            raise Held("duplicate retained cell")
        rows[cell] = int(n)
    if not tables or any(sum(t.values()) != total for t in tables.values()):
        raise Held("incomplete retained full-frame counts")
    return tables


def _validate(query, domains):
    for event in (query.event, query.given):
        if len(set(event.axes)) != len(event.axes) or not set(event.axes) <= domains.keys():
            raise Held("unbound event axes")
        for cell in event.cells:
            if len(cell) != len(event.axes) or any(v not in domains[a] for a, v in zip(event.axes, cell)):
                raise Held("unbound event state")


def _direct(query, tables, sources):
    needed = set(query.event.axes + query.given.axes)
    candidates = [(key, rows) for key, rows in tables.items() if needed <= set(key[1])]
    if not candidates:
        return None
    (source, axes), rows = min(candidates, key=lambda item: (len(item[1]), item[0]))
    numerator = denominator = 0
    for cell, n in rows.items():
        def matches(event):
            return tuple(cell[axes.index(a)] for a in event.axes) in event.cells
        if matches(query.given):
            denominator += n
            if matches(query.event):
                numerator += n
    p = F(numerator, denominator) if denominator else None
    return Answer(query, "RETAINED_EXACT_PROJECTION", Range(p, p, not denominator, (), 0, sources),
                  (source, numerator, denominator))


def answer_many(study, queries, *, cell_budget=65536, timeout_ms=10000):
    """One owner-revalidated family, checked again before return.

    Event states are canonical owner codes (not interpreted meanings). No
    claim of population, respondent reconstruction, or new S04 publication.
    A nonnested collection requires a common-law feasibility check even when
    every requested marginal is individually observed. Results never persist.
    """
    queries = tuple(queries)
    if not queries:
        return ()
    basis, domains, constraints = study.evidence()
    domains = {a: tuple(v) for a, v in domains.items()}
    constraints = tuple(constraints)
    for q in queries:
        _validate(q, domains)
    tables = _tables(basis, domains, constraints)
    sources = tuple(dict.fromkeys(b.source for b in constraints))
    solved = {}
    checked = False
    for (source, axes), rows in tables.items():
        if all(set(k[1]) <= set(axes) for k in tables):
            for (_, keep), other in tables.items():
                if _marginal(rows, axes, keep) != _marginal(other, keep, keep):
                    raise Inconsistent("retained projections disagree")
            checked = True
            break
    # Solve missing scopes first; identify checks common-law consistency itself.
    for q in dict.fromkeys(queries):
        direct = _direct(q, tables, sources)
        if direct is not None:
            solved[q] = direct
        else:
            result = identify(domains, basis, constraints, q.event, q.given,
                              cell_budget=cell_budget, timeout_ms=timeout_ms)
            solved[q] = Answer(q, "COMPATIBLE_LAW_ONLY", result)
            checked = True
    if not checked:
        identify(domains, basis, constraints, match(), match(),
                 cell_budget=cell_budget, timeout_ms=timeout_ms)
    latest_basis, latest_domains, latest_constraints = study.evidence()
    if (latest_basis != basis or {a: tuple(v) for a, v in latest_domains.items()} != domains
            or tuple(latest_constraints) != constraints):
        raise Held("retained evidence changed during batch")
    return tuple(solved[q] for q in queries)
