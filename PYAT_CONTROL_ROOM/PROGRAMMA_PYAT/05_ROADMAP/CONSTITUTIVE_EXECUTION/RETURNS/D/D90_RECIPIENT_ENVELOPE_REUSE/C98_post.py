"""Read every derived situated course through the incumbent retained recipient.
No course/person selection, route probability or empirical acquisition.
"""
from dataclasses import dataclass
from C67_MATERIAL_DISCOVERY import DiscoveryHold,_nat
from C94_SITUATED_REPRODUCTION import Prepared as Courses,dependencies as course_dependencies,verify as verify_courses
from C70_CONSTITUTIVE_RECIPIENT import RecipientIntent,C6Intent,prepare_many as owner_prepare_many,read as owner_read,_read as owner_read_family


@dataclass(frozen=True)
class Search:
    courses: Courses
    claim: str
    source_query: object
    source_receipt: object
    position: tuple
    crosswalk: str  # independently warranted source-to-bearer/course correspondence
    slice_ref: object
    prefix: tuple
    withdrawals: tuple[tuple[str,...],...]
    warrant: str


@dataclass(frozen=True)
class Prepared:
    search: Search
    intents: tuple[RecipientIntent,...]
    request_budget: int
    state: str
    grade: str='DERIVED_COMPLETE_BOUNDED_RETAINED_COURSE_FAMILY__EXTERNAL_ADMISSION_REQUIRED'


@dataclass(frozen=True)
class Bound:
    prepared: Prepared
    recipients: tuple  # exact incumbent C70 preparations


@dataclass(frozen=True)
class Entrance:
    entrance: str
    slot: str
    seed: int
    min_disclosure_cell_n: int=2
    budget: int=128
    packet_budget: int | None=None


@dataclass(frozen=True)
class Reading:
    bound: Bound
    results: tuple  # (exact course, withdrawal, C70 Reading)
    state: str
    grade: str='CONDITIONAL_RETAINED_SOURCE_AND_COMPLETE_BOUNDED_COURSE_SUPPORT'
    selection: None=None
    route_probability: None=None
    actor_state_transition: None=None


def source_dependencies(s):return (s,*course_dependencies(s.courses))


def dependencies(p):return (p,*source_dependencies(p.search),*p.intents)


def bound_dependencies(b):return (b,*dependencies(b.prepared),*b.recipients)


def prepare(s,*,admitted,history_limits=None,lineage_limits=None,request_budget=4096):
    if (type(s) is not Search or s not in admitted or type(s.courses) is not Courses or not s.crosswalk or not s.warrant
            or type(s.position) is not tuple or type(s.prefix) is not tuple or not s.withdrawals or () not in s.withdrawals
            or len({frozenset(w) for w in s.withdrawals})!=len(s.withdrawals) or any(len(set(w))!=len(w) for w in s.withdrawals)
            or not _nat(request_budget) or not request_budget or any(x not in admitted for x in source_dependencies(s))):
        raise DiscoveryHold('unadmitted situated retained course search')
    p=s.courses;root=p.search.root
    verify_courses(p,root,p.claims,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)
    matches=tuple(c for c in p.claims if c.key==s.claim)
    if len(matches)!=1:raise DiscoveryHold('unbound situated retained claim')
    claim=matches[0]
    if not claim.alternatives:return Prepared(s,(),request_budget,'ABSENT_BOUNDED_COURSE')
    if len(claim.alternatives)*len(s.withdrawals)>request_budget:return Prepared(s,(),request_budget,'UNSEARCHED')
    intents=tuple(RecipientIntent(root,claim.bearer,s.source_query,s.source_receipt,s.position,path,s.crosswalk,
                    s.slice_ref,s.prefix,w,s.warrant+': '+claim.warrant) for path in claim.alternatives for w in s.withdrawals)
    if any(x not in admitted for x in source_dependencies(s)):raise DiscoveryHold('situated retained course admission changed')
    return Prepared(s,intents,request_budget,'COMPLETE_BOUNDED_RETAINED_COURSES')


def bind(study,finding,p,*,admitted,**limits):
    if (type(p) is not Prepared or p.state not in ('COMPLETE_BOUNDED_RETAINED_COURSES','ABSENT_BOUNDED_COURSE')
            or any(x not in admitted for x in dependencies(p)) or prepare(p.search,admitted=admitted,
                history_limits=limits.get('history_limits'),lineage_limits=limits.get('lineage_limits'),request_budget=p.request_budget)!=p):
        raise DiscoveryHold('unadmitted or changed retained course derivation')
    calls=study.calls
    recipients=owner_prepare_many(study,finding,p.intents,admitted=admitted,**limits)
    if study.calls!=calls or any(x not in admitted for x in dependencies(p)):
        raise DiscoveryHold('retained course source acquisition or admission changed')
    return Bound(p,recipients)


def entrances(b,e,*,admitted):
    if (type(b) is not Bound or b not in admitted or type(e) is not Entrance or e not in admitted or not e.entrance or not e.slot
            or not _nat(e.seed) or not _nat(e.min_disclosure_cell_n) or not e.min_disclosure_cell_n
            or not _nat(e.budget) or not e.budget or (e.packet_budget is not None and (not _nat(e.packet_budget) or not e.packet_budget))):
        raise DiscoveryHold('unadmitted retained course entrance specification')
    return tuple(C6Intent(p,e.entrance,e.slot,e.seed,e.min_disclosure_cell_n,e.budget,e.packet_budget) for p in b.recipients)


def read(study,finding,b,*,admitted,entrance=None,c6=(),**limits):
    if (type(b) is not Bound or any(x not in admitted for x in bound_dependencies(b))
            or bind(study,finding,b.prepared,admitted=admitted,**limits)!=b):
        raise DiscoveryHold('unadmitted or changed retained course binding')
    specs=(None,)*len(b.recipients)
    if entrance is not None:
        if entrances(b,entrance,admitted=admitted)!=c6 or any(x not in admitted for x in c6):
            raise DiscoveryHold('unadmitted or changed full retained course entrance family')
        specs=c6
    elif c6:raise DiscoveryHold('unbound retained course entrance family')
    family_envelope=None
    if entrance is not None:
        from c6_provisions import _FamilyEnvelope
        family_envelope=_FamilyEnvelope()
    calls=study.calls;results=[];source=None;origins=None
    for p,spec in zip(b.recipients,specs):
        x=(owner_read(study,finding,p,admitted=admitted,c6=spec,**limits)
           if family_envelope is None else owner_read_family(study,finding,p,admitted=admitted,
                c6=spec,limits=limits,family_envelope=family_envelope))
        if x.selected is not None or x.route_probability is not None or x.actor_state_transition is not None or not x.cases:
            raise DiscoveryHold('issuing or incomplete retained course reading')
        current=tuple((c.empirical_state,c.empirical_source,c.law) for c in x.cases)
        current_origins=tuple((c.field_scope,c.origins,c.recipes,c.rules) for c in x.cases)
        if source is None:source=current;origins=current_origins
        if source!=current or origins!=current_origins:
            raise DiscoveryHold('course or withdrawal changed independent source or historical support')
        results.append((p.intent.activities,p.intent.withdrawn,x))
    # Recheck original source after the whole non-atomic family read, not merely each branch.
    if (study.calls!=calls or bind(study,finding,b.prepared,admitted=admitted,**limits)!=b
            or any(x not in admitted for x in bound_dependencies(b))
            or (entrance is not None and (entrance not in admitted or any(x not in admitted for x in c6)))):
        raise DiscoveryHold('retained course family source or admission changed during reading')
    return Reading(b,tuple(results),b.prepared.state)
