"""Discover a measured contrast and challenge its compositional explanation.

Finite same-cohort tables only. A stratum is a report, never a certificate
of practical access. The optional institutional question orders work only.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from math import prod
import z3 as z

from mastra.families import Held, separate
from mastra.motifs import discover
from mastra.predict import cells


@dataclass(frozen=True)
class Lens:
    axis: str
    referent: str
    period: str
    warrant: str
    # Exact state -> reason this is not an evaluable stratum. Retain counts.
    excluded: tuple = ()
    # Optional independent institution correspondence, scope and course.
    scope: tuple = ()
    demand: tuple = ()


@dataclass(frozen=True)
class Challenge:
    lens: Lens
    access: object
    counts: tuple
    outside_comparison: tuple
    imbalance: F
    conclusion: str
    separation: object
    observed: object


@dataclass(frozen=True)
class Round:
    grounds: tuple
    meanings: tuple
    atlas: object
    generator: tuple
    rates: tuple
    challenges: tuple
    requested: tuple | None


def _denominators(study, generator, lens, states):
    """Use one actual measured position × stratum joint, never a product."""
    axes = tuple(a for a,_ in generator)+(lens.axis,)
    panel = next((p for p in study.panels.values() if set(axes)<=set(p.axes)),None)
    if panel is None:
        return None
    ix = tuple(panel.axes.index(a) for a in axes)
    counts = {v:[0,0] for v in states}
    pattern = tuple(v for _,v in generator)
    for row,n in cells(panel.receipt):
        c = tuple(row[i] for i in ix)
        counts[c[-1]][int(c[:-1]==pattern)] += n
    return tuple((k,*v) for k,v in counts.items())


def _challenge(study, field, lens, generator, target, event, evidence, offers):
    basis,domains,constraints = evidence
    if not all((lens.referent,lens.period,lens.warrant)) or lens.axis not in domains:
        raise Held("unqualified stratifier")
    pos = tuple(a for a,_ in generator)
    pattern = tuple(v for _,v in generator)
    focus = pos + (target,lens.axis)
    study._roles(focus)
    excluded = dict(lens.excluded)
    states = domains[lens.axis]
    if (len(excluded)!=len(lens.excluded) or not set(excluded)<=set(states)
            or not all(excluded.values())):
        raise Held("unbound exclusion")
    access = None
    if lens.scope or lens.demand:
        if field is None or not lens.demand or lens.scope != field.scope:
            raise Held("unbound institutional correspondence")
        access = field.options(lens.demand)
    counts = _denominators(study,generator,lens,states)
    if counts is None:
        return Challenge(lens,access,(),(),F(),"MISSING_POSITION_MARGIN",None,None)
    total_out,total_in = (sum(row[i] for row in counts) for i in (1,2))
    imbalance = sum(abs(F(o,total_out)-F(i,total_in)) for _,o,i in counts)/2
    comparable = {v:(o,i) for v,o,i in counts if o and i and v not in excluded}
    outside = tuple((v,excluded.get(v,"NO_COMMON_SUPPORT")) for v,o,i in counts
                    if o+i and v not in comparable)
    def finish(label, sep=None, observed=None):
        return Challenge(lens,access,counts,outside,imbalance,label,sep,observed)
    if not comparable:
        return finish("NO_COMPARABLE_STRATUM")

    def differences(table):
        # Unnormalised difference of rates within each stratum. Both
        # denominators are pinned by the retained position × lens margin.
        return {v:sum(n*(o if c[:-2]==pattern else -i) for c,n in table.items()
                      if c[-2:]==(event,v)) for v,(o,i) in comparable.items()}

    def departure(table):
        return z.Or(*(d!=0 for d in differences(table).values()))

    # Only authorized single observations inside the measured focus.
    # Cost is output cells, then arity. Keep the caller's order for ties.
    allowed = [q for q in offers if set(q)<=set(focus)]
    allowed.sort(key=lambda q:(prod(len(domains[a]) for a in q),len(q)))
    sep = separate(domains,basis,constraints,focus,departure,allowed)
    if sep.selected is None:
        return finish("NO_SUFFICIENT_OFFER",sep)
    if sep.selected:
        return finish("UNRESOLVED",sep)
    # The decision is fixed. Get its direction from one feasible table,
    # or report exact measured rates if an actual complete joint exists.
    panel = next((p for p in study.panels.values() if set(focus)<=set(p.axes)),None)
    if panel is not None:
        answer = panel.receipt
        ix = tuple(panel.axes.index(a) for a in focus)
        table = {}
        for row,n in cells(answer):
            key = tuple(row[i] for i in ix)
            table[key] = table.get(key,0)+n
        rates = {}
        for v,(o,i) in comparable.items():
            rates[v] = tuple(F(sum(n for c,n in table.items() if c[-2:]==(event,v)
                                   and (c[:-2]==pattern)==inside),den)
                             for inside,den in ((True,i),(False,o)))
        return finish("RESIDUAL" if any(differences(table).values()) else "EQUAL_WITHIN",
                      sep,(answer.ref,rates))
    return finish("RESIDUAL" if any(differences(sep.example).values()) else "EQUAL_WITHIN",sep)


def _positions(study,panel,target,value,predictors,extent_budget):
    study._roles(panel)
    read = study._read(panel)
    if read["answer"].ref != study.panels[panel].receipt.ref:
        raise Held("changed discovery joint")
    owner = next(p for p in (study.cold,*study.acquired)
                 if p._question_root()==read["selected_product_root"])
    w = owner.joint_workspace(read["selected_query_ref"])
    indices = dict(zip(panel,(a["index"] for a in read["answer"].material()["output_axes"])))
    names = {i:a for a,i in indices.items()}
    atlas = discover(w,target=indices[target],value=value,
                     predictors=tuple(indices[a] for a in predictors),budget=extent_budget)
    return atlas,names


def pursue(study, panel, *, target, value, predictors, lenses, offers,
           field=None, extent_budget=128, issuer=None, jobs=0):
    """Follow one strongest supported contrast. Recompute *all* linked
    challenges after each acquisition. Retain the alternatives and old rounds.
    Offers are an explicit finite menu, never authority to launch a job.
    """
    panel,predictors = tuple(panel),tuple(predictors)
    lenses,offers = tuple(lenses),tuple(map(tuple,offers))
    if type(jobs) is not int or jobs<0 or (jobs and issuer is None):
        raise ValueError("finite authorized budget and issuer required")
    for q in offers:
        if not q:
            raise ValueError("empty offer")
        study._roles(q)
    atlas,names = _positions(study,panel,target,value,predictors,extent_budget)
    base = atlas.motifs[0]
    def rates(m):
        return m.rate,F(base.event_n-m.event_n,base.n-m.n)
    def gap(m):
        a,b = rates(m)
        return abs(a-b)
    motif = max(atlas.motifs[1:],key=lambda m:(gap(m),m.n),default=None)
    generator = tuple((names[i],v) for i,v in motif.generator) if motif and gap(motif) else ()
    meanings = tuple((a,study.meanings[a]) for a in dict.fromkeys(
        (*panel,*(l.axis for l in lenses),*(a for q in offers for a in q))))
    trail = []
    while True:
        if any(study.meanings[a]!=r for a,r in meanings):
            raise Held("interpretation changed during inquiry")
        evidence = study.evidence()
        grounds = tuple(p.receipt.ref for p in study.panels.values())
        rivals = tuple(_challenge(study,field,l,generator,target,atlas.event,evidence,offers)
                       for l in lenses) if generator else ()
        def priority(r):
            return (r.access is not None and r.access.state=="FEASIBLE",r.imbalance)
        best = max((r for r in rivals if r.conclusion=="UNRESOLVED"),
                   key=priority,default=None)
        request = best.separation.selected if best else None
        trail.append(Round(grounds,meanings,atlas,generator,rates(motif) if generator else (),
                           rivals,request))
        if not request:
            break
        received,fresh = _receive(study,request,issuer if jobs else None)
        jobs -= fresh
        if not received:
            break
    return tuple(trail)


def _receive(study,request,issuer):
    """One admitted projection, with fresh acquisition only when needed."""
    read = study.project(request)
    if read["answer"] is not None:
        study.learn(request)
        return True,0
    if not read["route"].startswith("NO_SINGLE_RETAINED_JOINT"):
        raise Held(read["route"])
    if issuer is None:
        return False,0
    fresh = issuer(request)
    study.calls += 1
    study.acquired.append(fresh)
    try:
        study.learn(request)
    except Exception:
        study.acquired.pop()
        raise
    return True,1
