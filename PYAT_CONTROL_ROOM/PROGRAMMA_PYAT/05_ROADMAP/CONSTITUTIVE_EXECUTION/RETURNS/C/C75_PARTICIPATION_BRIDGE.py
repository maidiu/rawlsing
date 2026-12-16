"""Same-bearer scientific participation in learned interpenetrating fields.
No respondent reconstruction, independent profile draw, or source issuance.
"""
from dataclasses import dataclass
from C67_MATERIAL_DISCOVERY import DiscoveryHold, _nat
from C74_INTERPENETRATION import compose
from C35_TARGET_FAMILY import capture


@dataclass(frozen=True)
class ParticipationIntent:
    joined: object
    snapshot: object
    claims: tuple
    links: tuple
    minimum: int
    offers: tuple[tuple[str, ...], ...]
    withdrawals: tuple[tuple[str, ...], ...]
    warrant: str
    derivation: object | None = None


@dataclass(frozen=True)
class Prepared:
    intent: ParticipationIntent
    correspondence: tuple  # joined identity, original scopes, exact derived model
    grade: str = 'DERIVED_SAME_BEARER_MODELS__EXTERNAL_ADMISSION_REQUIRED'


@dataclass(frozen=True)
class CaseRead:
    identity: tuple
    origins: tuple
    scope: tuple
    withdrawn: tuple
    material: tuple
    conclusion: str
    scientific: object


@dataclass(frozen=True)
class Reading:
    prepared: Prepared
    cases: tuple[CaseRead, ...]
    grades: tuple
    grade: str = 'HYPOTHETICAL_COMMON_COHORT_AND_MATERIAL_SUPPORT'
    selected: None = None
    probability: None = None


@dataclass(frozen=True)
class _TerminalCase:
    field: object
    identity: tuple
    origins: tuple


def _prepare(study, intent, admitted, join_limits):
    from mastra.participation import Correspondence, Participation
    from C73_RELATIONAL_POSITIONS import Claim
    if (type(intent) is not ParticipationIntent or intent not in admitted or not intent.warrant
            or intent.snapshot not in admitted or capture(study)!=intent.snapshot
            or not intent.claims or not _nat(intent.minimum) or not 1<=intent.minimum<=len(intent.claims)
            or not intent.links or not intent.withdrawals or () not in intent.withdrawals
            or len({frozenset(w) for w in intent.withdrawals})!=len(intent.withdrawals)
            or len(set(intent.offers))!=len(intent.offers)):
        raise DiscoveryHold('unadmitted or changed participation inquiry')
    if intent.derivation is not None:
        from C97_SITUATED_PARTICIPATION import verify
        verify(study,intent,admitted=admitted,history_limits=join_limits.get("history_limits"),
               lineage_limits=join_limits.get("lineage_limits"))
    if any(type(l) is not Participation or l not in admitted or not l.source for l in intent.links):
        raise DiscoveryHold('unadmitted modeled participation link')
    if (len({c.key for c in intent.claims})!=len(intent.claims) or
            any(type(c) is not Claim or c not in admitted or not c.warrant or not c.key
                or not c.bearer or not c.alternatives or any(not path or len(set(path))!=len(path)
                or not any(l.activity in path and l.bearer==c.bearer for l in intent.links)
                for path in c.alternatives) for c in intent.claims)):
        raise DiscoveryHold('unadmitted claim or missing same-bearer participation requirement')
    axes=tuple(a for a in intent.snapshot.axes if any(a.name in l.profile.axes for l in intent.links))
    if not axes or {a.name for a in axes}!={k for l in intent.links for k in l.profile.axes}:
        raise DiscoveryHold('unbound scientific axes')
    for offer in intent.offers:
        study._roles(offer)
    from C73_RELATIONAL_POSITIONS import TerminalIntent, LineageTerminalIntent
    from C74_INTERPENETRATION import JoinIntent
    if type(intent.joined) is JoinIntent:
        family=compose(intent.joined,admitted=admitted,**join_limits)
        if family.state!='COMPLETE_BOUNDED_INTERPENETRATION':
            raise DiscoveryHold('incomplete interpenetrating field family')
        cases=family.cases
        controls={v for c in cases for a in c.field.rules.values() for v in a.veto}
        # A controller may be absent from all surviving winning coalitions but
        # still explicitly within the independently mapped institutional vocabulary.
        for component in intent.joined.components:
            mapping=dict(component.identities.parties)
            for b in component.terminal.constitution.gates:
                controls.update(mapping[v] for v in b.discovery.premise.actors)
    elif type(intent.joined) in (TerminalIntent,LineageTerminalIntent):
        from C70_CONSTITUTIVE_RECIPIENT import _root_fields
        rows,controls=_root_fields(intent.joined,admitted,join_limits)
        cases=tuple(_TerminalCase(f,(f.scope,),h) for f,_,_,h in rows)
    else:raise DiscoveryHold('unbound participation material root')
    if any(len(set(w))!=len(w) or not set(w)<=controls for w in intent.withdrawals):
        raise DiscoveryHold('unbound controller withdrawal')
    rows=[];pairs=[]
    for c in cases:
        f=c.field
        if (any(l.activity not in f.rules or l.bearer not in f.rules[l.activity].parties for l in intent.links)
                or any(not set(p)<=f.rules.keys() for claim in intent.claims for p in claim.alternatives)):
            raise DiscoveryHold('changed physical activity or bearer identity')
        model=Correspondence(intent.snapshot.basis,f.scope,tuple((a.name,a.ref,a.reading) for a in axes),
                             intent.links,intent.warrant)
        rows.append((c.identity,c.origins,model));pairs.append((c,model))
    if capture(study)!=intent.snapshot:
        raise DiscoveryHold('scientific evidence changed during preparation')
    if intent.derivation is not None:
        from C97_SITUATED_PARTICIPATION import dependencies
        if any(x not in admitted for x in dependencies(intent.derivation)):
            raise DiscoveryHold('situated participation admission changed during preparation')
    return Prepared(intent,tuple(rows)),tuple(pairs)


def prepare(study,intent,*,admitted,**join_limits):
    return _prepare(study,intent,admitted,join_limits)[0]


def read(study,prepared,*,admitted,join_limits=None,case_budget=4096,reach_budget=128,cell_budget=65536):
    from mastra.participation import reach
    if (type(prepared) is not Prepared or prepared not in admitted
            or not all(_nat(n) and n for n in (case_budget,reach_budget,cell_budget))):
        raise DiscoveryHold('unadmitted prepared participation family or invalid budgets')
    i=prepared.intent
    actual,pairs=_prepare(study,i,admitted,join_limits or {})
    if actual!=prepared or any(m not in admitted for _,m in pairs):
        raise DiscoveryHold('changed or unadmitted derived correspondence')
    if len(pairs)*len(i.withdrawals)>case_budget:
        return Reading(prepared,(),tuple((w,'UNSEARCHED') for w in i.withdrawals))
    ds={c.key:c.alternatives for c in i.claims}
    results=[]
    for case,model in pairs:
        for w in i.withdrawals:
            f=case.field
            capacity=f.capacity(ds,withdrawn=w)
            answer=reach(study,f,model,ds,minimum=i.minimum,offers=i.offers,
                         withdrawn=w,budget=reach_budget,cell_budget=cell_budget)
            if (answer.conclusion not in ('IMPOSSIBLE','ALL_COHORTS','DEPENDS_ON_COHORT')
                    or (capacity[1]<i.minimum and answer.conclusion!='IMPOSSIBLE')
                    or (capacity[0]<i.minimum and answer.conclusion=='ALL_COHORTS')):
                raise DiscoveryHold('inconsistent scientific/material consequence')
            results.append(CaseRead(case.identity,case.origins,f.scope,w,capacity,answer.conclusion,answer))
    # Rebuild and revalidate every controlling input; no captured solver or
    # source snapshot serves as a persistent authorization cache.
    if prepared not in admitted or _prepare(study,i,admitted,join_limits or {})[0]!=prepared or any(m not in admitted for _,m in pairs):
        raise DiscoveryHold('changed admission during participation read')
    grades=[]
    for w in i.withdrawals:
        v={r.conclusion for r in results if r.withdrawn==w}
        grades.append((w,'ALL_CONSTITUTIONS_ALL_COHORTS' if v=={'ALL_COHORTS'}
                       else 'IMPOSSIBLE_IN_ALL_CONSTITUTIONS' if v=={'IMPOSSIBLE'}
                       else 'DEPENDS_ON_CONSTITUTION_OR_COHORT'))
    return Reading(prepared,tuple(results),tuple(grades))
