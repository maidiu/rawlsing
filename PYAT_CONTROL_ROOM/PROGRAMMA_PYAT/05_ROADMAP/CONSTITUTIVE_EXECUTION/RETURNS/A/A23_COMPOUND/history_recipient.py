"""Detached historical recipient. No source, world, or actor issuance.
D10 guarded history-to-C6 composition with B26 and actual staffing reach.
"""
from dataclasses import dataclass, replace
from exposure import validate_exposures, exposure_signature


@dataclass(frozen=True)
class HistoricalAlternative:
    scope: tuple
    prefix: object
    exposure: tuple
    received: dict


@dataclass(frozen=True)
class HistoricalReading:
    root_scope: tuple
    record: object
    claims: tuple
    empirical: tuple
    alternatives: tuple
    events: tuple
    authority: str = 'HYPOTHETICAL_CONDITIONAL_SUPPORT_ONLY'


@dataclass(frozen=True)
class _EntranceSpec:
    entrance: str
    slot: str
    seed: int
    min_disclosure_cell_n: int
    budget: int
    packet_budget: int | None = None


@dataclass(frozen=True)
class _StaffingSpec:
    model: object
    offers: tuple
    budget: int
    cell_budget: int


@dataclass(frozen=True)
class HistoricalProvisionAlternative:
    scope: tuple
    prefix: object
    exposure: tuple
    provision: object
    staffing_grade: str | None = None


@dataclass(frozen=True)
class HistoricalProvisionReading:
    root_scope: tuple
    record: object
    claims: tuple
    alternatives: tuple
    authority: str = 'SOURCEFREE_C6_HYPOTHETICAL_SUPPORT_ONLY'


@dataclass(frozen=True)
class StaffingWitness:
    scope: tuple
    prefix: object
    reach: object


@dataclass(frozen=True)
class CoupledProvisionReading:
    # Only this member may be passed to the existing C6-facing consumer.
    entrance: HistoricalProvisionReading
    # Research-facing; compatible count-table and assignment witnesses are
    # not sampled profiles, actors, or an individual C6 packet's feasibility.
    research: tuple[StaffingWitness, ...]
    authority: str = 'CONDITIONAL_MODELED_LINKS_ONLY__NO_PERSON_SELECTION'


def _validate_staffing(study, field, request, spec, admitted):
    from mastra.families import Held
    from mastra.participation import Correspondence
    if (type(spec) is not _StaffingSpec or type(spec.model) is not Correspondence
            or spec.model not in admitted or spec.model.scope != field.scope
            or any(type(n) is not int or n<1 for n in (spec.budget,spec.cell_budget))):
        raise Held('unadmitted or unbound derived staffing correspondence')
    links={(l.activity,l.bearer) for l in spec.model.links}
    if any(request.role not in field.rules[k].parties or (k,request.role) not in links
           for k in request.activities):
        raise Held('request has no admitted modeled participant condition')
    return tuple((a,study.refs[a],study.meanings[a]) for a,_,_ in spec.model.axes)


def read_history(study, finding, field, record, claims, request, *,
                 admitted, slice_ref, prefix=(), proposed=None, withdrawn=(),
                 event_queries=(), budget=128, batch=False, _entrance=None, _staffing=None):
    """Full bounded prefix enumeration, then the incumbent recipient per world.

    Do not group on stocks or exposure signature: either can hide a different
    future route. No frequencies over possible histories. Empirical event
    answers remain separate from material and exposure witnesses.
    """
    from mastra.recipient import refine, Situated
    from mastra.families import Held
    from event_batch import _freeze_evidence, _answer_frozen
    claims, admitted, withdrawn = tuple(claims), frozenset(admitted), tuple(withdrawn)
    if (type(request) is not Situated or request.history_scope != field.scope
            or not request.role or not request.crosswalk
            or not request.activities or not set(request.activities) <= field.rules.keys()):
        raise Held('unbound historical recipient')
    if type(batch) is not bool:
        raise ValueError("explicit batch mode required")
    if _entrance is not None:
        from c6_provisions import _validate_request
        if type(_entrance) is not _EntranceSpec or proposed is not None or tuple(event_queries):
            raise Held('plural C6 provision cannot carry selected or private event output')
        _validate_request(_entrance.entrance,_entrance.slot,_entrance.seed,
                          _entrance.min_disclosure_cell_n,_entrance.budget,_entrance.packet_budget)
    readings=None
    if _staffing is not None:
        if _entrance is None or not batch:
            raise Held('coupled staffing requires the live plural C6 route')
        readings=_validate_staffing(study,field,request,_staffing,admitted)
    validate_exposures(field, record, claims, admitted, budget)
    if any(c.role != request.role for c in claims):
        raise Held('exposure belongs to another recipient')
    before = _freeze_evidence(study.evidence())
    calls = study.calls
    # Full prefixes: C23's query-relative one-witness grouping is insufficient
    # for downstream material route, burden or dependency enumeration.
    worlds = field.prefixes(record, admitted=admitted, budget=budget)
    if not worlds:
        raise Held('no complete historical alternatives')
    events = _answer_frozen(before, event_queries)
    cases = []
    seen = set()
    for world in worlds:
        past = world.prefix
        if (past is None or past.record != record or world.scope[:3] != field.scope[:3]
                or world.scope in seen or world.scope == field.scope):
            raise Held('unbound or duplicate derived history')
        seen.add(world.scope)
        bound = replace(request, history_scope=world.scope)
        cases.append((world, bound))
    if batch:
        from mastra.recipient import refine_many
        answers = refine_many(study, finding, cases, slice_ref=slice_ref,
                              prefix=prefix, proposed=proposed, withdrawn=withdrawn)
    else:
        answers = tuple(refine(study, finding, world, bound, slice_ref=slice_ref,
                               prefix=prefix, proposed=proposed, withdrawn=withdrawn)
                        for world, bound in cases)
    if len(answers) != len(cases):
        raise Held('recipient lost historical alternatives')
    alternatives = []
    witnesses=[]
    empirical = None
    for (world, bound), answer in zip(cases, answers):
        past = world.prefix
        current = tuple(answer[k] for k in ('source','base','prefix','empirical_state',
                                            'source_full_case_law'))
        if empirical is None:
            empirical = current
        if (empirical != current or answer['request'] != bound
                or answer['material'].scope != world.scope
                or answer['selection'] is not None or answer['route_probability'] is not None):
            raise Held('recipient source or material scope changed')
        alternatives.append(HistoricalAlternative(world.scope, past,
                            exposure_signature(claims, past.occurred), answer))
        if _staffing is not None:
            # The actual child Field already binds *all* past decisions.
            # Do not pass record alongside a hypothetical withdrawal: the
            # incumbent correctly rejects that combination in reach().
            from mastra.participation import reach
            scoped=replace(_staffing.model,scope=world.scope)
            result=reach(study,world,scoped,{bound.role:(tuple(bound.activities),)},
                         minimum=1,offers=_staffing.offers,withdrawn=withdrawn,
                         budget=_staffing.budget,cell_budget=_staffing.cell_budget)
            if (result.conclusion not in ('IMPOSSIBLE','DEPENDS_ON_COHORT','ALL_COHORTS')
                    or answer['material'].state=='BLOCKED_IN_MODEL' and result.conclusion!='IMPOSSIBLE'):
                raise Held('staffing and material scope disagree')
            witnesses.append(StaffingWitness(world.scope,past,result))
    if _entrance is None:
        result=HistoricalReading(field.scope, record, claims, empirical,
                                 tuple(alternatives), events)
    else:
        from c6_provisions import _from_refined
        provision=_from_refined(study,finding,cases,answers,entrance=_entrance.entrance,
            slot=_entrance.slot,seed=_entrance.seed,prefix=prefix,
            min_disclosure_cell_n=_entrance.min_disclosure_cell_n,budget=_entrance.budget,
            packet_budget=_entrance.packet_budget)
        if len(provision)!=len(alternatives):
            raise Held('C6 lost historical alternatives')
        published=[]
        for i,(a,p) in enumerate(zip(alternatives,provision)):
            if p.request!=a.received['request'] or p.material.scope!=a.scope:
                raise Held('C6 historical scope changed')
            grade=None if _staffing is None else witnesses[i].reach.conclusion
            published.append(HistoricalProvisionAlternative(a.scope,a.prefix,a.exposure,p,grade))
        # No private conditional law, event-answer or reach witness objects
        # cross this boundary. The grade pertains to modeled staffing of the
        # practice, not to any specific C6 packet or to unmodeled parties.
        result=HistoricalProvisionReading(field.scope,record,claims,tuple(published))
        if _staffing is not None:
            result=CoupledProvisionReading(result,tuple(witnesses))
    if (study.calls != calls or _freeze_evidence(study.evidence()) != before
            or readings is not None and readings!=_validate_staffing(study,field,request,_staffing,admitted)):
        raise Held('retained evidence changed during historical reading')
    return result


def read_historical_provisions(study,finding,field,record,claims,request,*,admitted,slice_ref,
                               entrance,slot,seed,prefix=(),withdrawn=(),budget=128,
                               min_disclosure_cell_n=2,c6_budget=128,packet_budget=None):
    """One guarded sourcefree history-to-plural-C6 read, not a life selection.

    Material histories remain distinct even when their disclosed C6 packet
    set agrees. No raw source law or private event output is returned.
    Requires the actual same-request refine_many owner path.
    """
    spec=_EntranceSpec(entrance,slot,seed,min_disclosure_cell_n,c6_budget,packet_budget)
    return read_history(study,finding,field,record,claims,request,admitted=admitted,
                        slice_ref=slice_ref,prefix=prefix,withdrawn=withdrawn,budget=budget,
                        batch=True,_entrance=spec)


def read_coupled_provisions(study,finding,field,record,claims,request,model,*,admitted,slice_ref,
                            entrance,slot,seed,prefix=(),withdrawn=(),budget=128,
                            min_disclosure_cell_n=2,c6_budget=128,packet_budget=None,
                            offers=(),reach_budget=128,cell_budget=65536):
    """Same actual material alternatives and source, plus actual modeled reach.

    The caller separately admits the derived material record, meanings and
    correspondence. No receipt, grade or hypothetical assignment selects a
    particular person or connects a private staffing witness to a C6 cell.
    """
    spec=_EntranceSpec(entrance,slot,seed,min_disclosure_cell_n,c6_budget,packet_budget)
    staffing=_StaffingSpec(model,tuple(dict.fromkeys(map(tuple,offers))),reach_budget,cell_budget)
    return read_history(study,finding,field,record,claims,request,admitted=admitted,
                        slice_ref=slice_ref,prefix=prefix,withdrawn=withdrawn,budget=budget,
                        batch=True,_entrance=spec,_staffing=staffing)
