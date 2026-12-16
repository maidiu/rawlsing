"""Compose C30 with D10 and actual same-bearer MASTRA reach.

One material history family; explicit hypothetical link for each disclosed
C6 configuration. No empirical cohort allocation, history/person selection,
probability, or scientific revision from a merely prospective failure.
"""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class ProfileBinding:
    request: object  # actual MASTRA Situated, admitted by the caller
    activity: str   # explicitly warranted prospective same-bearer anchor
    source: str


@dataclass(frozen=True)
class _Spec:
    binding: ProfileBinding
    finding: object
    slice_ref: object
    entrance: str
    slot: str
    seed: int
    prefix: tuple
    min_disclosure_cell_n: int
    c6_budget: int
    packet_budget: int | None = None


@dataclass(frozen=True)
class ProfileGrade:
    packet_ref: object
    state: str


@dataclass(frozen=True)
class Intervention:
    withdrawn: tuple
    material: object
    joint_material_capacity: tuple
    profiles: tuple[ProfileGrade, ...]


@dataclass(frozen=True)
class RecipientHistory:
    scope: tuple
    prefix: object
    exposures: tuple
    provision: object
    interventions: tuple[Intervention, ...]


@dataclass(frozen=True)
class RecipientReading:
    root_scope: tuple
    alternatives: tuple[RecipientHistory, ...]
    grade: str = 'SOURCEFREE_HYPOTHETICAL_PROFILE_COURSE_SUPPORT_ONLY'


@dataclass(frozen=True)
class ProfileCourt:
    scope: tuple
    withdrawn: tuple
    packet_ref: object
    disposition: str
    reach: object | None


@dataclass(frozen=True)
class CompoundReading:
    # Keep research-bearing count witnesses apart from the C6-facing view.
    research: object
    courts: tuple[ProfileCourt, ...]
    recipient: RecipientReading


def _validate(study, joined, spec, admitted):
    from mastra import recipient as r
    from mastra.families import Held
    from c6_provisions import _validate_request
    if type(spec) is not _Spec or type(spec.binding) is not ProfileBinding:
        raise Held('explicit same-bearer binding required')
    b = spec.binding
    request, f, model = b.request, joined.field, joined.correspondence
    if (type(request) is not r.Situated or b not in admitted or not b.source
            or request.history_scope != f.scope or not request.role or not request.crosswalk
            or not request.activities or len(set(request.activities)) != len(request.activities)
            or b.activity not in request.activities
            or any(k not in f.rules or f.rules[k].at <= joined.history.record.through
                   for k in request.activities)
            or not any(l.activity == b.activity and l.bearer == request.role for l in model.links)):
        raise Held('unadmitted, past or unlinked same-bearer profile binding')
    _validate_request(spec.entrance, spec.slot, spec.seed,
                      spec.min_disclosure_cell_n, spec.c6_budget, spec.packet_budget)
    axes = tuple(spec.finding.question.axes)
    if len(axes) != 4 or len(set(axes)) != len(axes):
        raise Held('exact C6 source axes required')
    study._roles(tuple(dict.fromkeys((*[a for a,_,_ in model.axes], *axes))))
    _, q = r._resolve(study, spec.finding)
    if request.source_query != q.ref:
        raise Held('recipient source query changed')
    return axes


def _profile_model(study, model, world, binding, finding, packet):
    from mastra import recipient as r
    from mastra.families import Event, Held
    from mastra.participation import Participation
    from rawlsing_next.pre553_c6_seam_contextual_entrances import ENTRY_PARENT, ENTRY_NADIA
    m = packet.material()
    axes = tuple(finding.question.axes)
    cells = m['hypothetical_joint_configuration']
    if (m['entrance'] not in (ENTRY_PARENT, ENTRY_NADIA)
            or m['world_or_actor_issuer'] is not None or m['actor_state_transition'] is not None
            or len(cells) != len(axes) or any(c['source_dimension'] != i or
                 r.exact_ref(c['target_ref']) != study.refs[a] for i,(a,c) in enumerate(zip(axes,cells)))):
        raise Held('unqualified or reordered C6 profile')
    values = tuple(r.canonical_json(c['candidate_state']) for c in cells)
    profile = Event(axes, frozenset((values,)))
    focus = tuple(dict.fromkeys((*[a for a,_,_ in model.axes], *axes)))
    linked = Participation(binding.activity, binding.request.role, profile,
                           'HYPOTHETICAL_C6_SAME_BEARER: '+binding.source)
    # This is a fresh bounded prospective inquiry, never a replacement
    # scientific hypothesis or evidence that this bearer existed.
    return replace(model, scope=world.scope,
                   axes=tuple((a,study.refs[a],study.meanings[a]) for a in focus),
                   links=(*model.links,linked))


def _provide(study, joined, demands, minimum, interventions, reach_kw,
             worlds, research, spec):
    from mastra import recipient as r
    from mastra.families import Held
    from mastra.participation import reach
    from c6_provisions import _from_refined
    request = spec.binding.request
    cases = tuple((w,replace(request,history_scope=w.scope)) for w in worlds)
    answers = r.refine_many(study,spec.finding,cases,slice_ref=spec.slice_ref,prefix=spec.prefix)
    provisions = _from_refined(study,spec.finding,cases,answers,entrance=spec.entrance,
                               slot=spec.slot,seed=spec.seed,prefix=spec.prefix,
                               min_disclosure_cell_n=spec.min_disclosure_cell_n,budget=spec.c6_budget,
                               packet_budget=spec.packet_budget)
    if len(provisions)!=len(worlds) or len(research.alternatives)!=len(worlds):
        raise Held('lost compound material history')
    # minimum >= 1 in C30. Adding the same mandatory recipient course to
    # every original role alternative implements the conjunction, not a
    # second independent capacity test or a threshold that could omit it.
    joint = {k:tuple(tuple(dict.fromkeys((*path,*request.activities))) for path in paths)
             for k,paths in demands.items()}
    rows, courts = [], []
    for world, row, provision in zip(worlds,research.alternatives,provisions):
        if row.scope!=world.scope or row.prefix!=world.prefix or provision.material.scope!=world.scope:
            raise Held('compound history scope changed')
        models = tuple((packet, _profile_model(study,joined.correspondence,world,spec.binding,
                                             spec.finding,packet)) for packet,_ in provision.entrances)
        interventions_out = []
        for w in interventions:
            material = provision.material if not w else world.options(request.activities,withdrawn=w)
            if material.scope!=world.scope:
                raise Held('recipient material scope changed')
            capacity = world.capacity(joint,withdrawn=w)
            if any(n is None for n in capacity):
                raise Held('inconsistent compound withdrawal')
            grades = []
            for packet,model in models:
                actual = None
                if capacity[1] < minimum:
                    state = 'JOINT_MATERIAL_BLOCKED'
                elif row.historical_support.conclusion == 'IMPOSSIBLE':
                    state = 'HISTORICAL_MODEL_IMPOSSIBLE'
                elif dict(row.prospective)[w].conclusion == 'IMPOSSIBLE':
                    state = 'INHERITED_PROSPECTIVE_IMPOSSIBILITY'
                else:
                    actual = reach(study,world,model,joint,minimum=minimum,withdrawn=w,**reach_kw)
                    state = actual.conclusion
                grades.append(ProfileGrade(packet.ref,state))
                courts.append(ProfileCourt(world.scope,w,packet.ref,state,actual))
            interventions_out.append(Intervention(w,material,capacity,tuple(grades)))
        # Role-specific recipient exposure; C30 research conserves other roles.
        role_exposures = {c.key for c in joined.history.exposures if c.role==request.role}
        rows.append(RecipientHistory(world.scope,world.prefix,
                    tuple(k for k in row.exposures if k in role_exposures),provision,tuple(interventions_out)))
    r._resolve(study,spec.finding)
    return CompoundReading(research,tuple(courts),RecipientReading(joined.field.scope,tuple(rows)))


def read_compound(study,joined,demands,*,minimum,admitted,binding,finding,slice_ref,
                  entrance,slot,seed,prefix=(),min_disclosure_cell_n=2,c6_budget=128,packet_budget=None,
                  offers=(),interventions=((),),history_budget=128,budget=128,cell_budget=65536):
    """One C30 enumeration with plural C6 and same-bearer course support.

    The admitted binding explicitly states the hypothetical prospective
    relation, not a rule inferred from survey codes. C6 disclosure and world
    holds remain operative. Only actual recorded-practice failures may
    reopen C30 scientific hypotheses. Profile-specific failures never do.
    """
    from C30_JOINED_READER import read
    spec = _Spec(binding,finding,slice_ref,entrance,slot,seed,prefix,min_disclosure_cell_n,c6_budget,packet_budget)
    return read(study,joined,demands,minimum=minimum,admitted=admitted,offers=offers,
                interventions=interventions,history_budget=history_budget,budget=budget,
                cell_budget=cell_budget,_recipient=spec)
