"""Query-relative symbolic support for directional/material classes.

Uses incumbent finite law compiler, assignment and Hall counterexample
mechanisms. Exhausts decision classes, not all laws. One witness per class
cannot replace the full A27 joint projection for measurement design.
"""
from dataclasses import dataclass, replace
from fractions import Fraction as F
from directional_material import ConditionalCase,_snapshot,_ConditionalStudy


@dataclass(frozen=True)
class SymbolicSupport:
    basis: object
    focus: tuple
    profile_labels: tuple
    root_scope: tuple
    record: object
    cases: tuple[ConditionalCase,...]
    historical_prefixes: int
    verified_witnesses: int
    hall_schedules: int
    authority: str = 'QUERY_RELATIVE_HYPOTHETICAL_CLASS_SUPPORT_ONLY'


def symbolic_couple(study,field,record,model,profile,contrast_axes,*,admitted,
                    profile_budget=128,history_budget=128,cell_budget=65536,
                    hall_budget=128,reach_budget=128):
    """Exact positive and negative profile-class support on common evidence.

    Positive staffing uses actual assignment; negative staffing uses the
    incumbent _Failures universal schedule-refutation search. Each returned
    class has an independently rechecked fixed-table reach witness. A hold
    anywhere precludes a completeness result. No empirical or causal issuance.
    """
    import z3 as z
    from mastra.field import Record
    from mastra.families import Bound,Event,Held,Inconsistent,_system
    from mastra.participation import (_bind,_validate_record,_slots,_assignment,
                                       _Failures,_check,reach)
    contrast_axes=tuple(contrast_axes)
    if (any(type(n) is not int or n<1 for n in
            (profile_budget,history_budget,cell_budget,hall_budget,reach_budget))
            or type(record) is not Record or field.prefix is not None
            or len(contrast_axes)!=len(profile.generator)+2
            or len(set(contrast_axes))!=len(contrast_axes)
            or contrast_axes[:-2]!=tuple(a for a,_ in profile.generator)):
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
    rules,marginal,_,_,_=_system(domains,basis,bounds,
                          (Event(focus,frozenset()),),cell_budget)
    table,projection=marginal(focus),marginal(contrast_axes)
    def solver(*constraints):
        s=z.Solver(); s.set(timeout=10000); s.add(*constraints); return s
    # Prove the fixed denominators across ALL laws before symbolic coding.
    law=solver(*rules)
    if _check(law)==z.unsat:
        raise Inconsistent('no common finite law')
    g=tuple(v for _,v in profile.generator)
    deviations=[]
    for lens,o,i in profile.counts:
        for inside,expected in ((False,o),(True,i)):
            mass=z.Sum([v for c,v in projection.items()
                       if c[-1]==lens and (c[:-2]==g)==inside])
            deviations.append(mass!=expected)
    if _check(law,z.Or(*deviations))==z.sat:
        raise Held('changed directional margin')
    code=profile.code(projection)
    worlds=field.prefixes(record,admitted=admitted,budget=history_budget)
    if not worlds:
        raise Held('no compatible history')
    cases=[]; scopes=set(); schedules=0; n=basis.frame[1]
    for w in worlds:
        if (w.scope==field.scope or w.scope[:3]!=field.scope[:3]
                or w.prefix is None or w.prefix.record!=record or w.scope in scopes):
            raise Held('invalid history restriction')
        scopes.add(w.scope)
        scoped_model=replace(model,scope=w.scope)
        scoped_record=replace(record,scope=w.scope)
        _validate_record(w,scoped_record,(scoped_record,))
        slots=_slots(w,scoped_model,focus,table)
        if len(slots)*len(table)>cell_budget:
            raise Held('cohort assignment exceeds budget')
        material=list(w.solver.assertions())
        material.extend(w.choices[k]==v for k,v in scoped_record.decisions)
        if _check(solver(*material))==z.unsat:
            raise Held('inconsistent conditional history')
        guarded={r:[(k,cells,True) for k,cells in links] for r,links in slots.items()}
        _,usage=_assignment(material,w.choices,guarded,table)
        staffed=(*rules,*material,*(usage[c]<=table[c] for c in table))
        positive=solver(*staffed)
        negative=solver(*rules)
        inner=solver(*staffed)
        failure=_Failures(negative,inner,table,slots,w.choices,hall_budget)
        # Enumerate only class codes. Negative search reuses learned Hall
        # deficiencies across all excluded codes for this one history.
        for search,owner,grade in ((positive,positive,'ALL_COHORTS'),
                                    (failure,negative,'IMPOSSIBLE')):
            while (_check(search) if search is positive else search.check())==z.sat:
                if len(cases)>=profile_budget:
                    raise Held('incomplete symbolic class search')
                witness=search.model()
                counts={c:witness.eval(v).as_long() for c,v in table.items()}
                if any(v<0 for v in counts.values()) or sum(counts.values())!=n:
                    raise Held('invalid finite-law witness')
                directional=profile.concrete({c:witness.eval(v).as_long() for c,v in projection.items()})
                actual_code=witness.eval(code).as_long()
                if actual_code!=sum((v+1)*3**j for j,v in enumerate(directional)):
                    raise Held('symbolic and concrete profile disagree')
                extra=tuple(Bound(basis,'HYPOTHETICAL_FOCUS_RESTRICTION',
                            Event(focus,frozenset((c,))),F(count,n),F(count,n))
                            for c,count in counts.items())
                restricted=_ConditionalStudy(study,snapshot[0],extra)
                actual=reach(restricted,w,scoped_model,{},minimum=0,
                             record=scoped_record,admitted=(scoped_record,),
                             budget=reach_budget,cell_budget=cell_budget)
                if actual.conclusion!=grade:
                    raise Held('symbolic class witness failed owner reach')
                cases.append(ConditionalCase(tuple(counts.items()),directional,w.scope,w.prefix,actual))
                owner.add(code!=actual_code)
        schedules+=failure.schedules
    if _snapshot(study,focus)!=snapshot:
        raise Held('retained evidence or interpretation changed')
    return SymbolicSupport(basis,focus,profile.labels,field.scope,record,tuple(cases),
                           len(worlds),len(cases),schedules)
