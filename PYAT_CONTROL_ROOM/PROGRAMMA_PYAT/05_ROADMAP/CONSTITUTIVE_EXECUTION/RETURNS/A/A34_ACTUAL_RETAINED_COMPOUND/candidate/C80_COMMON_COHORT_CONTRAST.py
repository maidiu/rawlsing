"""Paired consequences of material constitutions on one common finite cohort.
Reuse the actual MASTRA law, field, bearer-assignment and transversal owners.
Projected compatible laws are hypotheses, never respondent rows or weights.
"""
from dataclasses import dataclass
from itertools import combinations
from C67_MATERIAL_DISCOVERY import DiscoveryHold, _nat
from C75_PARTICIPATION_BRIDGE import Prepared, _prepare


@dataclass(frozen=True)
class Query:
    key: str
    claims: tuple[str, ...]
    minimum: int
    withdrawn: tuple[str, ...]
    warrant: str


@dataclass(frozen=True)
class Comparison:
    prepared: Prepared
    queries: tuple[Query, ...]
    warrant: str  # one common finite cohort law, not respondent identity across alternatives


@dataclass(frozen=True)
class LawWitness:
    focus_counts: tuple
    offer_counts: tuple
    outcomes: tuple[bool, ...]


@dataclass(frozen=True)
class Contrast:
    left: tuple
    right: tuple
    patterns: tuple[tuple[bool,bool], ...]
    grade: str


@dataclass(frozen=True)
class Reading:
    comparison: Comparison
    labels: tuple
    witnesses: tuple[LawWitness, ...]
    contrasts: tuple[Contrast, ...]
    packages: tuple | None
    unresolved_pair: tuple | None
    state: str
    material_checks: int
    grade: str = 'COMPATIBLE_COMMON_COHORT_CONSEQUENCES__NOT_CAUSAL_OR_PERSON_LINK'


def _paired_patterns(outcomes, width):
    """Exact observed outcome-vector projections, not independent marginals."""
    # Distinct vectors suffice for set-valued contrast patterns. Build one
    # bitset per label, then derive the four exact joint truth patterns.
    vectors=tuple(dict.fromkeys(outcomes));full=(1<<len(vectors))-1
    bits=[0]*width
    for i,row in enumerate(vectors):
        flag=1<<i
        for k,value in enumerate(row):
            if value:bits[k]|=flag
    for a,b in combinations(range(width),2):
        x,y=bits[a],bits[b]
        flags=(full&~(x|y),y&~x,x&~y,x&y)
        yield a,b,tuple(v for v,flag in zip(((False,False),(False,True),(True,False),(True,True)),flags) if flag)


def _different_outcome_pairs(outcomes):
    """Lexicographic order of original pairs, skipping equal-vector runs.

    The caller still charges each different-outcome pair against the exact
    original budget. No witness or unresolved-pair index is discarded.
    """
    n=len(outcomes);next_change=[n]*n
    for i in range(n-2,-1,-1):
        next_change[i]=next_change[i+1] if outcomes[i]==outcomes[i+1] else i+1
    for a in range(n):
        b=a+1
        while b<n:
            if outcomes[a]==outcomes[b]:b=next_change[b]
            else:
                yield a,b
                b+=1


def read(study,comparison,*,admitted,join_limits=None,table_budget=4096,
         case_budget=4096,cell_budget=65536,pair_budget=65536,package_budget=2048,contrast_budget=65536):
    import z3 as z
    from mastra.families import Event, _system, Inconsistent, Held
    from mastra.participation import _bind, _slots, _assignment, _check
    from mastra.field import minimal_hits
    if (type(comparison) is not Comparison or comparison not in admitted or not comparison.warrant
            or type(comparison.prepared) is not Prepared or comparison.prepared not in admitted
            or not comparison.queries or len({q.key for q in comparison.queries})!=len(comparison.queries)
            or not all(_nat(n) and n for n in (table_budget,case_budget,cell_budget,pair_budget,package_budget,contrast_budget))):
        raise DiscoveryHold('unadmitted common-cohort comparison or invalid budget')
    p=comparison.prepared;i=p.intent;claims={c.key:c for c in i.claims}
    for q in comparison.queries:
        if (type(q) is not Query or q not in admitted or not q.key or not q.warrant
                or not q.claims or len(set(q.claims))!=len(q.claims) or not set(q.claims)<=claims.keys()
                or not _nat(q.minimum) or not 1<=q.minimum<=len(q.claims) or q.withdrawn not in i.withdrawals):
            raise DiscoveryHold('unadmitted or unbound comparative question')
    def live():
        actual,rows=_prepare(study,i,admitted,join_limits or {})
        if (actual!=p or p not in admitted or comparison not in admitted
                or any(m not in admitted for _,m in rows) or any(q not in admitted for q in comparison.queries)):
            raise DiscoveryHold('changed common-cohort source or constitution')
        return rows
    pairs=live();labels=tuple((c.field.scope,q.key) for c,_ in pairs for q in comparison.queries)
    witnesses=[];checks=0
    def finish(status,contrasts=(),packages=None,pair=None):
        live()
        return Reading(comparison,labels,tuple(witnesses),contrasts,packages,pair,status,checks)
    if len(labels)>case_budget:return finish('UNSEARCHED_CASE_BUDGET')
    if len(labels)*(len(labels)-1)//2>contrast_budget:return finish('UNSEARCHED_CONTRAST_BUDGET')
    s=i.snapshot;basis=s.basis;domains={a.name:a.states for a in s.axes};bounds=s.bounds
    if not basis.frame:raise DiscoveryHold('common finite frame required')
    focus=tuple(a for a,_,_ in pairs[0][1].axes)
    projections=(focus,*i.offers)
    try:
        conditions,marginal,_,_,_=_system(domains,basis,bounds,
            tuple(Event(a,frozenset()) for a in projections),cell_budget)
        table=marginal(focus);offers=tuple(marginal(a) for a in i.offers)
        law=z.Solver();law.set(timeout=10000);law.add(*conditions)
        # One independent actual material/assignment constraint system per
        # case and withdrawal, not one cohort draw per activity or question.
        solvers=[]
        for case,model in pairs:
            f=case.field
            if _bind(study,f,model,basis,domains)!=focus:
                raise DiscoveryHold('changed common focus')
            slots=_slots(f,model,focus,table)
            if len(slots)*len(table)>cell_budget:return finish('UNSEARCHED_ASSIGNMENT_BUDGET')
            cached={}
            for q in comparison.queries:
                if q.withdrawn not in cached:
                    material=list(f.solver.assertions())
                    material.extend(z.Not(f.choices[k]) for k,a in f.rules.items()
                                    if k not in f.committed and set(q.withdrawn)&set(a.veto))
                    solver=z.Solver();solver.set(timeout=10000);solver.add(*material)
                    if _check(solver)==z.unsat:raise Held("inconsistent material withdrawal")
                    guarded={r:[(k,cells,True) for k,cells in links] for r,links in slots.items()}
                    _,usage=_assignment(material,f.choices,guarded,table)
                    solver.add(*material,*(usage[c]<=table[c] for c in table))
                    cached[q.withdrawn]=solver
                roles=tuple(z.Or(*(z.And(*(f.choices[k] for k in path)) for path in claims[c].alternatives)) for c in q.claims)
                solvers.append((cached[q.withdrawn],z.AtLeast(*roles,q.minimum)))
        cache={}
        # Distinct focus AND offered margin projections, not arbitrary full
        # table completions. Same law can never independently switch arms.
        while _check(law)==z.sat:
            if len(witnesses)>=table_budget:return finish('UNSEARCHED_TABLE_BUDGET')
            m=law.model()
            def counts(t):return tuple((c,m.eval(v).as_long()) for c,v in t.items())
            focus_row=counts(table);offer_rows=tuple(counts(t) for t in offers)
            if focus_row not in cache:
                fixed=tuple(table[c]==n for c,n in focus_row)
                answers=[]
                for solver,goal in solvers:
                    answers.append(_check(solver,*fixed,goal)==z.sat);checks+=1
                cache[focus_row]=tuple(answers)
            witnesses.append(LawWitness(focus_row,offer_rows,cache[focus_row]))
            terms=tuple(v!=n for t,row in zip((table,*offers),(focus_row,*offer_rows)) for c,n in row for v in (t[c],))
            law.add(z.Or(*terms))
    except Held:
        return finish('UNSEARCHED_OWNER_HOLD')
    if not witnesses:raise Inconsistent('no compatible common finite cohort')
    contrasts=[];outcomes=tuple(r.outcomes for r in witnesses)
    for a,b,patterns in _paired_patterns(outcomes,len(labels)):
        improving=(False,True) in patterns;worsening=(True,False) in patterns
        grade=('DIRECTION_DEPENDS_ON_COHORT' if improving and worsening else
               'RIGHT_WEAKLY_DOMINATES_WITH_STRICT_WITNESS' if improving else
               'LEFT_WEAKLY_DOMINATES_WITH_STRICT_WITNESS' if worsening else 'SAME_FEASIBILITY_IN_ALL_COHORTS')
        contrasts.append(Contrast(labels[a],labels[b],patterns,grade))
    edges=set();tested=0
    for a,b in _different_outcome_pairs(outcomes):
        if tested>=pair_budget:return finish('UNSEARCHED_INQUIRY_BUDGET',tuple(contrasts))
        tested+=1
        edge=frozenset(k for k,(x,y) in enumerate(zip(witnesses[a].offer_counts,witnesses[b].offer_counts)) if x!=y)
        if not edge:return finish('COMPLETE_NO_SUFFICIENT_OFFER',tuple(contrasts),(),(a,b))
        edges.add(edge)
    packages=minimal_hits(edges,package_budget)
    if packages is None:return finish('UNSEARCHED_INQUIRY_BUDGET',tuple(contrasts))
    return finish('COMPLETE_BOUNDED_COMMON_COHORT_SUPPORT',tuple(contrasts),
                  tuple(tuple(i.offers[k] for k in sorted(s)) for s in packages))


@dataclass(frozen=True)
class AcquisitionOffer:
    """Independently admitted single member of a discriminating package.

    The source request is explicit and ordered; the package is not an issuer.
    Extra conditioning axes require the supplied independent offer warrant.
    """
    focus: tuple[str, ...]
    request: tuple[str, ...]
    warrant: str


@dataclass(frozen=True)
class AcquisitionReceipt:
    prior: Reading
    offer: AcquisitionOffer
    state: str
    snapshot: object
    panel_ref: object | None
    product_root: object | None
    fresh: int
    grade: str = 'RETAINED_ACQUISITION__NEW_COMPARISON_REQUIRES_ADMISSION'


def receive_offer(study, comparison, expected, offer, *, admitted, issuer=None,
                  jobs=0, **limits):
    """One consequence-directed acquisition through the incumbent Study.

    Recompute the complete prior inquiry before dispatch. Retained evidence
    is preferred. Neither a discriminant nor this adapter grants source
    issuance or automatically admits a revised material/scientific model.
    """
    from mastra.inquiry import Study
    from mastra.rivals import _receive
    from C35_TARGET_FAMILY import capture
    if (type(study) is not Study or type(expected) is not Reading
            or type(comparison) is not Comparison or expected.comparison!=comparison
            or expected not in admitted or type(offer) is not AcquisitionOffer
            or offer not in admitted or not offer.warrant
            or type(jobs) is not int or jobs not in (0,1)
            or (issuer is not None and not callable(issuer))
            or expected.state!='COMPLETE_BOUNDED_COMMON_COHORT_SUPPORT'
            or not expected.packages or not offer.focus
            or not any(offer.focus in p for p in expected.packages)
            or type(offer.request) is not tuple or type(offer.focus) is not tuple
            or not set(offer.focus)<=set(offer.request)):
        raise DiscoveryHold('unadmitted or invalid consequence acquisition offer')
    study._roles(offer.request)
    if offer.request in study.panels:
        raise DiscoveryHold('consequence acquisition already retained')
    from dataclasses import replace
    current=read(study,comparison,admitted=admitted,**limits)
    # A complete bounded law set is independent of the solver's enumeration
    # order. Preserve the actual witness tuples; compare the entire set, not
    # merely the selected package or marginal outcome statuses.
    if (replace(current,witnesses=())!=replace(expected,witnesses=())
            or len(current.witnesses)!=len(expected.witnesses)
            or frozenset(current.witnesses)!=frozenset(expected.witnesses)):
        raise DiscoveryHold('changed consequence inquiry')
    prior=capture(study)
    if prior!=comparison.prepared.intent.snapshot:
        raise DiscoveryHold('changed consequence evidence')
    refs,meanings,positions,basis_ref=dict(study.refs),dict(study.meanings),study.positions,study.basis_ref
    panels=dict(study.panels);calls=study.calls;products=tuple(study.acquired);cold=study.cold
    admission_before=tuple(admitted)
    from mastra.custody import local_transaction
    with local_transaction(study):
        received,fresh=_receive(study,offer.request,issuer if jobs else None,custody_hold=DiscoveryHold)
        # This check is not transaction rollback of external source issuance.
        # Refuse a changed owner, scope, meanings or prior retained panel pins.
        if (study.cold is not cold or study.basis_ref!=basis_ref or study.refs!=refs
                or study.meanings!=meanings or study.positions!=positions
                or any(study.panels.get(k)!=p for k,p in panels.items())
                or study.calls!=calls+fresh or len(study.acquired)!=len(products)+fresh
                or any(p is not q for p,q in zip(products,study.acquired))):
            raise DiscoveryHold('changed Study custody during consequence acquisition')
        after=capture(study)
        if (tuple(admitted)!=admission_before
                or after.basis!=prior.basis or after.axes!=prior.axes
                or after.bounds[:len(prior.bounds)]!=prior.bounds):
            raise DiscoveryHold('changed admitted evidence during consequence acquisition')
        if not received:
            if fresh or after!=prior or study.panels!=panels:
                raise DiscoveryHold('unexpected unreceived consequence evidence')
            return AcquisitionReceipt(expected,offer,'NO_ISSUER_OR_BUDGET',prior,None,None,0)
        panel=study.panels.get(offer.request)
        if (panel is None or set(study.panels)!=set(panels)|{offer.request}
                or after==prior or fresh>jobs):
            raise DiscoveryHold('incomplete consequence acquisition')
        return AcquisitionReceipt(expected,offer,'RETAINED_CONSEQUENCE_EVIDENCE',after,
                                  panel.receipt.ref,panel.product_root,fresh)
