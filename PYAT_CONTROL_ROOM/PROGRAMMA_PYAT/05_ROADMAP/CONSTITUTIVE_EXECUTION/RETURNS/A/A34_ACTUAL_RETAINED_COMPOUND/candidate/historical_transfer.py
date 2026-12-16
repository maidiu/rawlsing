"""Condition learned practice explanations on alternative dated material histories."""
from dataclasses import dataclass, replace
from itertools import combinations


@dataclass(frozen=True)
class Endpoint:
    conclusion: str
    witness: object
    grade: str


@dataclass(frozen=True)
class HistoricalRivals:
    scope: tuple
    prefix: object
    endpoints: tuple  # ((strict, permissive), ...) in root rival order


@dataclass(frozen=True)
class MaterialDiscriminant:
    rival: tuple
    endpoint: str
    distinction: str
    differing_pairs: tuple
    observation_sets: tuple | None


@dataclass(frozen=True)
class HistoricalTransfer:
    root: object
    record: object
    histories: tuple
    discriminants: tuple
    executed_reach: int
    next_operation: str
    authority: str = 'CONDITIONAL_MODEL_DISCRIMINANTS_ONLY'
    conditional_inquiries: tuple = ()  # (history, predictors, endpoint, original Reach)


def condition_history(study, field, record, root, *, admitted, root_snapshot,
                      world_budget=128, reach_budget=128, max_tests=256, hit_budget=2048,
                      empirical_offers=()):
    """Consume an in-process actual transfer result; do not admit serialized claims.

    An observed record remains the same record under restriction to a modeled
    prefix. A scope-rebound record is an internal conditional operand, not
    another observed event or an externally issued authority object.
    """
    from mastra.families import Held
    from mastra.field import Record, minimal_hits
    from mastra.participation import reach
    admitted = frozenset(admitted)
    empirical_offers = tuple(dict.fromkeys(map(tuple, empirical_offers)))
    inquiry_args = {"offers": empirical_offers} if empirical_offers else {}
    if (type(record) is not Record or record not in admitted or record.scope != field.scope
            or not record.decisions or field.prefix is not None
            or any(type(n) is not int or n < 1 for n in
                   (world_budget,reach_budget,max_tests,hit_budget))):
        raise Held('unbound dated practice or historical budget')
    if not root.rounds or root.rounds[-1].discovery.record != record:
        raise Held('transfer does not confront this practice record')
    last = root.rounds[-1]
    rivals, tests = last.discovery.rivals, last.tests
    if len(rivals) != len(tests):
        raise Held('unmatched transfer rival endpoints')
    before, calls = study.evidence(), study.calls
    if root_snapshot != (before,calls):
        raise Held("stale root evidence snapshot")
    for rival,(strict,broad) in zip(rivals,tests):
        if (strict.conclusion not in ("IMPOSSIBLE","DEPENDS_ON_COHORT","ALL_COHORTS")
                or broad.conclusion not in ("IMPOSSIBLE","DEPENDS_ON_COHORT","ALL_COHORTS")
                or not rival.unseen.cells and strict.conclusion!=broad.conclusion):
            raise Held("inconsistent root endpoint grades")
        if any(model.scope != field.scope or model.basis != before[0]
               for model in (rival.narrow,rival.broad)):
            raise Held('unbound rival material or empirical basis')
    worlds = field.prefixes(record,admitted=admitted,budget=world_budget)
    if not worlds:
        raise Held('no compatible historical alternatives')
    required = sum((a.conclusion!='IMPOSSIBLE') +
                   (bool(r.unseen.cells) and b.conclusion!='IMPOSSIBLE')
                   for r,(a,b) in zip(rivals,tests)) * len(worlds)
    if required > max_tests:
        raise Held('historical transfer test budget')
    histories, seen, executed = [],set(),0
    order={'IMPOSSIBLE':0,'DEPENDS_ON_COHORT':1,'ALL_COHORTS':2}
    for w in worlds:
        if (w.prefix is None or w.prefix.record != record or w.scope[:3]!=field.scope[:3]
                or w.scope==field.scope or w.scope in seen):
            raise Held('invalid historical restriction')
        seen.add(w.scope)
        conditional=replace(record,scope=w.scope)
        rows=[]
        for rival,(strict,broad) in zip(rivals,tests):
            def test(model, initial):
                nonlocal executed
                if initial.conclusion not in order:
                    raise Held('unknown root reach grade')
                if initial.conclusion=='IMPOSSIBLE':
                    # Restricting the same model cannot create a witness.
                    return Endpoint('IMPOSSIBLE',initial,'INHERITED_ROOT_IMPOSSIBILITY')
                result=reach(study,w,replace(model,scope=w.scope),{},minimum=0,
                             record=conditional,admitted=(conditional,),budget=reach_budget,
                             **inquiry_args)
                executed+=1
                if result.conclusion not in order or order[result.conclusion]>order[initial.conclusion]:
                    raise Held('history restriction widened root support')
                return Endpoint(result.conclusion,result,'CONDITIONAL_OWNER_REACH')
            a=test(rival.narrow,strict)
            b=test(rival.broad,broad) if rival.unseen.cells else a
            if order[a.conclusion]>order[b.conclusion]:
                raise Held('nonmonotone unseen-profile extension')
            rows.append((a,b))
        histories.append(HistoricalRivals(w.scope,w.prefix,tuple(rows)))
    for i,(strict,broad) in enumerate(tests):
        for j,initial in enumerate((strict,broad)):
            if initial.conclusion!="IMPOSSIBLE" and all(h.endpoints[i][j].conclusion=="IMPOSSIBLE" for h in histories):
                raise Held("root witness lost by complete history restriction")
    known=set(dict(record.decisions))
    discriminants=[]
    for i,rival in enumerate(rivals):
        for j,label in enumerate(('strict','permissive')):
            if j and not rival.unseen.cells:
                continue
            for distinction,predicate in (
                ('POSSIBLE_VS_IMPOSSIBLE',lambda x:x!='IMPOSSIBLE'),
                ('ALL_COHORTS_VS_NOT_ALL',lambda x:x=='ALL_COHORTS')):
                opposing=[]
                for a,b in combinations(histories,2):
                    if predicate(a.endpoints[i][j].conclusion)==predicate(b.endpoints[i][j].conclusion):
                        continue
                    difference=(a.prefix.occurred ^ b.prefix.occurred)-known
                    if not difference:
                        raise Held('opposing histories lack a differing dated activity')
                    opposing.append((a.scope,b.scope,frozenset(difference)))
                if opposing:
                    hits=minimal_hits([x[2] for x in opposing],hit_budget)
                    discriminants.append(MaterialDiscriminant(tuple(rival.predictors),label,
                                         distinction,tuple(opposing),hits))
    # A label about ALL versus DEPENDS or IMPOSSIBLE cannot encode the
    # empirical question that would distinguish feasible from failing laws
    # within one particular historical restriction. Retain original Reach
    # objects and their exact packages/counterexamples, never pool them.
    inquiries = tuple((h.scope,tuple(r.predictors),label,h.endpoints[i][j].witness)
                      for h in histories for i,r in enumerate(rivals)
                      for j,label in enumerate(('strict','permissive'))
                      if (not j or r.unseen.cells)
                      and h.endpoints[i][j].conclusion=='DEPENDS_ON_COHORT')
    if study.calls!=calls or study.evidence()!=before:
        raise Held('retained evidence changed during historical transfer')
    if not rivals:
        next_op='RECONSIDER_VOCABULARY_OR_THRESHOLD'
    elif (all(b.conclusion=='IMPOSSIBLE' for _,b in tests)
          and getattr(last.discovery,'refinement_status','NOT_REQUESTED')=='PARTIAL'):
        next_op='CONTINUE_BOUNDED_PROFILE_REFINEMENT'
    elif all(b.conclusion=='IMPOSSIBLE' for _,b in tests):
        next_op='REOPEN_ANALOGY_REPORTING_SELECTION_AND_MATERIAL_PREMISES'
    elif any(x.observation_sets for x in discriminants):
        next_op='OFFER_INDEPENDENT_DATED_MATERIAL_OBSERVATION'
    elif discriminants:
        next_op='RETAIN_DISCRIMINANT_SEARCH_HOLD'
    elif any(getattr(x[3],'packages',()) for x in inquiries):
        next_op='OFFER_HISTORY_CONDITIONED_EMPIRICAL_MEASUREMENT'
    elif inquiries and empirical_offers:
        next_op='RETAIN_UNRESOLVED_HISTORY_CONDITIONED_LAWS'
    else:
        next_op='NO_HISTORY_DISCRIMINANT_AT_THIS_SCOPE'
    return HistoricalTransfer(root,record,tuple(histories),tuple(discriminants),executed,next_op,
                              conditional_inquiries=inquiries)


def investigate_history(source, study, field, analogy, record, *, admitted,
                        min_excluded, offers, jobs=0, issuer=None, refinement_budget=0, **limits):
    """Actual A22 producer followed by the historical conditional consumer."""
    from mastra_transfer_reader import transfer_and_project
    admitted=tuple(admitted)
    offers=tuple(dict.fromkeys(map(tuple,offers)))
    if type(refinement_budget) is not int or refinement_budget<0:
        raise ValueError('nonnegative refinement budget required')
    refine_args = {'refinement_budget':refinement_budget} if refinement_budget else {}
    root=transfer_and_project(source,study,field,analogy,record,admitted=admitted,
                              min_excluded=min_excluded,offers=offers,jobs=jobs,issuer=issuer,**refine_args)
    snapshot=(study.evidence(),study.calls)
    return condition_history(study,field,record,root,admitted=admitted,root_snapshot=snapshot,
                             empirical_offers=offers,**limits)
