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


def _covered_family(domains, tables):
    """Certify a retained family with the incumbent elimination bags.

    A covered bag is a measured table projection, not a guessed coupling.
    Equal separator counts imply existence of a common integer extension by
    the same gluing argument used by families._system. If any bag needs an
    unobserved fill, defer to the existing general solver; never infer zero.
    """
    from mastra.families import bags
    # Preserve the cheapest D04 nested case.
    for (_, axes), rows in tables.items():
        if all(set(k[1]) <= set(axes) for k in tables):
            for (_, keep), other in tables.items():
                if _marginal(rows, axes, keep) != _marginal(other, keep, keep):
                    raise Inconsistent("retained projections disagree")
            return True
    order = bags(domains, [set(axes) for _,axes in tables])
    observed = tuple((axes,rows) for (_,axes),rows in tables.items())
    projections = {}
    for bag in order:
        candidates = [(axes,rows) for axes,rows in observed if set(bag)<=set(axes)]
        if not candidates:
            return False  # an unobserved fill is not a contradiction
        axes,rows = min(candidates,key=lambda x:len(x[1]))
        projections[bag] = _marginal(rows,axes,bag)
    # Every source restriction must agree with its containing bag; a single
    # chosen covering observation does not authenticate redundant inputs.
    for axes,rows in observed:
        bag = next(b for b in order if set(axes)<=set(b))
        if _marginal(projections[bag],bag,axes)!=_marginal(rows,axes,axes):
            raise Inconsistent("retained projections disagree")
    # Elimination guarantees a later containing bag for every separator.
    # Empty separators join independently at the common finite frame size.
    for i,bag in enumerate(order):
        sep=bag[1:]
        if not sep:continue
        parent=next(b for b in order[i+1:] if set(sep)<=set(b))
        if _marginal(projections[bag],bag,sep)!=_marginal(projections[parent],parent,sep):
            raise Inconsistent("retained separator projections disagree")
    return True


def _freeze_evidence(evidence):
    """Internal immutable view of actual Study.evidence's qualified triple."""
    basis, domains, constraints = evidence
    return basis, tuple(sorted((a,tuple(v)) for a,v in domains.items())), tuple(constraints)


def _answer_frozen(snapshot, queries, *, cell_budget=65536, timeout_ms=10000):
    """Internal calculation only; caller owns the before/after source guard."""
    queries=tuple(queries)
    if not queries:return ()
    basis, items, constraints=snapshot
    domains=dict(items)
    for q in queries:
        _validate(q, domains)
    tables = _tables(basis, domains, constraints)
    sources = tuple(dict.fromkeys(b.source for b in constraints))
    solved = {}
    checked = _covered_family(domains, tables)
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
    return tuple(solved[q] for q in queries)


def answer_many(study, queries, *, cell_budget=65536, timeout_ms=10000):
    """One owner-revalidated family, checked again before return."""
    queries=tuple(queries)
    if not queries:return ()
    before=_freeze_evidence(study.evidence())
    answers=_answer_frozen(before,queries,cell_budget=cell_budget,timeout_ms=timeout_ms)
    if _freeze_evidence(study.evidence())!=before:
        raise Held("retained evidence changed during batch")
    return answers
