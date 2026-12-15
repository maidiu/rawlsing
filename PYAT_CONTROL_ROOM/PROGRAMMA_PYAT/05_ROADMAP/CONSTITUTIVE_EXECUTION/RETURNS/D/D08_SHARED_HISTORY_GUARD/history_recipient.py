"""Detached historical recipient. No source, world, or actor issuance."""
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


def read_history(study, finding, field, record, claims, request, *,
                 admitted, slice_ref, prefix=(), proposed=None, withdrawn=(),
                 event_queries=(), budget=128, batch=False):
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
    if study.calls != calls or _freeze_evidence(study.evidence()) != before:
        raise Held('retained evidence changed during historical reading')
    return HistoricalReading(field.scope, record, claims, empirical,
                             tuple(alternatives), events)
