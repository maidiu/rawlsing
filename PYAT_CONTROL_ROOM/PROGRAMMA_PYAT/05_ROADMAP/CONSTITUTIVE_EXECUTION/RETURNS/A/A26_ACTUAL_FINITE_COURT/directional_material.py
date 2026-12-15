"""Couple C25 descriptive directions to MASTRA staffing under one finite law.

Detached, bounded witness search. Not observations, probabilities over laws,
source authorization, causal attribution or a native replacement solver.
"""
from dataclasses import dataclass, replace
from fractions import Fraction as F
from itertools import product


@dataclass(frozen=True)
class ConditionalCase:
    table: tuple
    profile: tuple
    scope: tuple
    prefix: object
    reach: object


@dataclass(frozen=True)
class CoupledResult:
    basis: object
    focus: tuple
    profile_labels: tuple
    root_scope: tuple
    record: object
    cases: tuple[ConditionalCase, ...]
    projected_laws: int
    historical_prefixes: int
    executed_reach: int
    authority: str = 'HYPOTHETICAL_JOINT_WITNESSES_ONLY'


class _ConditionalStudy:
    """Pass the exact incumbent evidence plus a hypothetical count operand."""
    def __init__(self, study, evidence, extra):
        self._study=study
        basis,domains,bounds=evidence
        self._evidence=(basis,domains,tuple(bounds)+tuple(extra))
    def evidence(self): return self._evidence
    def __getattr__(self,key): return getattr(self._study,key)


def _snapshot(study, axes):
    b,d,bs=study.evidence()
    return ((b,dict((a,tuple(v)) for a,v in d.items()),tuple(bs)),study.calls,
            tuple((a,study.refs[a],study.meanings[a]) for a in axes))


def couple(study, field, record, model, profile, contrast_axes, *, admitted,
           law_budget=128, history_budget=128, test_budget=512,
           cell_budget=65536, reach_budget=128):
    """Exhaust the requested joint projection, or HOLD without a certificate.

    The union projection contains every staffing axis and every contrast axis.
    A row fixes that projection as a hypothetical operand while preserving all
    original evidence constraints. No cross-product of independent witnesses.
    """
    import z3 as z
    from mastra.families import Bound,Event,Held,Inconsistent,_system
    from mastra.participation import _bind,_validate_record,_check,reach
    from mastra.field import Record
    contrast_axes=tuple(contrast_axes)
    if (any(type(n) is not int or n<1 for n in
            (law_budget,history_budget,test_budget,cell_budget,reach_budget))
            or len(contrast_axes)!=len(profile.generator)+2
            or len(set(contrast_axes))!=len(contrast_axes)
            or contrast_axes[:-2]!=tuple(a for a,_ in profile.generator)
            or type(record) is not Record or field.prefix is not None):
        raise Held('unbound contrast/history/budget')
    admitted=frozenset(admitted)
    _validate_record(field,record,admitted)
    focus=tuple(dict.fromkeys((*contrast_axes,*(a for a,_,_ in model.axes))))
    study._roles(focus)
    snapshot=_snapshot(study,focus)
    basis,domains,bounds=snapshot[0]
    if not basis.frame or not set(focus)<=domains.keys():
        raise Held('finite common focus required')
    _bind(study,field,model,basis,domains)
    if (profile.event not in domains[contrast_axes[-2]]
            or any(v not in domains[a] for a,v in profile.generator)
            or set(v for v,_,_ in profile.counts)!=set(domains[contrast_axes[-1]])):
        raise Held('contrast interpretation outside common domain')
    # Exact owner marginal compiler. Exhaust finite projected tables, not
    # arbitrary extensions in dimensions irrelevant to the joint decision.
    constraints,marginal,_,_,_=_system(domains,basis,bounds,
                            (Event(focus,frozenset()),),cell_budget)
    solver=z.Solver(); solver.set(timeout=10000); solver.add(*constraints)
    table=marginal(focus)
    worlds=field.prefixes(record,admitted=admitted,budget=history_budget)
    if not worlds:
        raise Held('no compatible history')
    seen=set()
    for w in worlds:
        if (w.scope==field.scope or w.scope[:3]!=field.scope[:3]
                or w.prefix is None or w.prefix.record!=record or w.scope in seen):
            raise Held('invalid history restriction')
        seen.add(w.scope)
    cases=[]; laws=0; n=basis.frame[1]
    indices=tuple(focus.index(a) for a in contrast_axes)
    while _check(solver)==z.sat:
        if laws>=law_budget or len(cases)+len(worlds)>test_budget:
            raise Held('incomplete joint projection search')
        witness=solver.model()
        counts={c:witness.eval(v).as_long() for c,v in table.items()}
        if any(v<0 for v in counts.values()) or sum(counts.values())!=n:
            raise Held('invalid finite-law witness')
        projected={}
        for c,count in counts.items():
            k=tuple(c[i] for i in indices)
            projected[k]=projected.get(k,0)+count
        # Concrete validates the entire position x lens margin. A change is
        # not a new compatible profile and must not be silently skipped.
        try: direction=profile.concrete(projected)
        except ValueError as e: raise Held('changed directional margin') from e
        extra=tuple(Bound(basis,'HYPOTHETICAL_FOCUS_RESTRICTION',
                    Event(focus,frozenset((c,))),F(count,n),F(count,n))
                    for c,count in counts.items())
        conditional_study=_ConditionalStudy(study,snapshot[0],extra)
        for w in worlds:
            conditional_record=replace(record,scope=w.scope)
            result=reach(conditional_study,w,replace(model,scope=w.scope),{},minimum=0,
                         record=conditional_record,admitted=(conditional_record,),
                         budget=reach_budget,cell_budget=cell_budget)
            # All relevant staffing axes are fixed. A DEPENDS grade here
            # would reveal missing support in the coupling, not uncertainty
            # to conceal with a Cartesian combination.
            if result.conclusion not in ('IMPOSSIBLE','ALL_COHORTS'):
                raise Held('staffing not determined by fixed joint projection')
            cases.append(ConditionalCase(tuple(counts.items()),direction,w.scope,w.prefix,result))
        laws+=1
        solver.add(z.Or(*(v!=counts[c] for c,v in table.items())))
    if not laws: raise Inconsistent('no common finite law')
    if _snapshot(study,focus)!=snapshot:
        raise Held('retained evidence or interpretation changed')
    return CoupledResult(basis,focus,profile.labels,field.scope,record,tuple(cases),
                         laws,len(worlds),len(cases))
