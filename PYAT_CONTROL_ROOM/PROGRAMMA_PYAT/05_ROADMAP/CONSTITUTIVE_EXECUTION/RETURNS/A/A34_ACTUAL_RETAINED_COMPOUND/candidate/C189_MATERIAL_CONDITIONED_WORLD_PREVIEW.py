"""Nonissuing material-condition transmission to the existing C175 world court.

An independently admitted conditional correspondence is compiled against every
C174 material case. The exact compiled packet requires separate admission before
C175 evaluates it. No native rule, source seal, actor grant or world write.
"""
from dataclasses import dataclass
import json
from C115_BECOMING_FORMATIONS import canonical, key, require, episode_id
from C174_MATERIAL_SITUATED_RECIPIENT import Demand, read as material_read
from C175_MATERIAL_WORLD_PREVIEW import Correspondence, Plan as WorldPlan, preview as world_preview


@dataclass(frozen=True)
class Binding:
    position_json: str  # complete independently authored position except value/source_ref
    axes: tuple
    meanings: tuple  # tuple of canonical signal tokens -> nonempty fictional value or None (omit)
    warrant: str


@dataclass(frozen=True)
class Template:
    course: tuple
    actor: str
    operation: str
    location: str
    bindings: tuple
    rules_json: str
    warrant: str
    object_ref: str | None = None
    recipient_ref: str | None = None


@dataclass(frozen=True)
class Request:
    demand: Demand
    world_digest: str
    actor_ids: tuple
    templates: tuple
    warrant: str
    preview_budget: int = 32


@dataclass(frozen=True)
class Offer:
    episode: str
    template: Template
    signals: tuple
    mapped: tuple
    state: str
    correspondence: Correspondence | None


@dataclass(frozen=True)
class Prepared:
    request: Request
    reading: object
    offers: tuple
    world_plan: WorldPlan | None
    state: str
    grade: str = 'MODELED_CONDITIONAL_CORRESPONDENCE_NOT_WORLD_ISSUANCE'


def _text(x):
    return type(x) is str and 0 < len(x.strip()) <= 4096


def _names(x):
    return type(x) is tuple and all(_text(v) for v in x) and len(set(x)) == len(x)


# Mandatory qualification axes are source-reader metadata, not a social ontology.
_REQUIRED = frozenset(('course_state', 'exhaustive', 'historical_uncertainty',
                       'material_challenges', 'recipe_challenges'))
_AXES = _REQUIRED | frozenset(('known', 'possible', 'exercised', 'attained',
                               'case_state', 'withdrawal_present', 'withdrawal_absent'))


def _json(raw, kind):
    require(type(raw) is str and len(raw.encode()) <= 262144, 'bounded exact authored JSON required')
    v = json.loads(raw)
    require(type(v) is kind and canonical(v) == raw, 'noncanonical authored JSON')
    return v


def _token(raw):
    require(type(raw) is str and len(raw.encode()) <= 16384 and canonical(json.loads(raw)) == raw,
            'noncanonical material signal token')
    return raw


def _compile(binding, actors, admitted):
    require(type(binding) is Binding and binding in admitted and _text(binding.warrant)
            and _names(binding.axes) and _REQUIRED <= set(binding.axes) <= _AXES
            and type(binding.meanings) is tuple and 1 <= len(binding.meanings) <= 256,
            'unadmitted or unqualified material-to-position binding')
    p = _json(binding.position_json, dict)
    require(set(p) == {'id','actor','field','effective_from','effective_until'}
            and all(_text(p[k]) for k in ('id','actor','field')) and p['actor'] in actors
            and type(p['effective_from']) is int and p['effective_from'] >= 0
            and (p['effective_until'] is None or type(p['effective_until']) is int
                 and p['effective_until'] >= p['effective_from']), 'invalid authored position template')
    table = {}
    for row in binding.meanings:
        require(type(row) is tuple and len(row) == 2 and type(row[0]) is tuple
                and len(row[0]) == len(binding.axes) and (row[1] is None or _text(row[1])),
                'invalid conditional position meaning')
        k = tuple(_token(v) for v in row[0])
        require(k not in table, 'ambiguous conditional position meaning')
        table[k] = row[1]
    return p, table


def _signals(case, course):
    material = tuple(case.material_history); recipes = tuple(case.recipe_history)
    require(all(type(r) is tuple and len(r) == 7 and _text(r[4]) for r in material)
            and all(type(r) is tuple and len(r) == 4 and _text(r[3]) for r in recipes),
            'changed C124 challenge history shape')
    return dict(course_state=course.state, exhaustive=course.exhaustive,
                historical_uncertainty=case.historical_uncertainty,
                material_challenges=tuple(r[4] for r in material),
                recipe_challenges=tuple(r[3] for r in recipes), known=course.known,
                possible=course.possible, exercised=course.exercised_in_episode,
                attained=case.attained_in_episode, case_state=case.state,
                withdrawal_present=case.withdrawal_present, withdrawal_absent=case.withdrawal_absent)


def prepare(world, request, *, admitted):
    require(type(admitted) is tuple and type(request) is Request and request in admitted
            and type(request.demand) is Demand and request.demand in admitted
            and type(world) is dict and key(world) == request.world_digest and _text(request.warrant)
            and _names(request.actor_ids) and 1 <= len(request.actor_ids) <= 256
            and type(request.templates) is tuple and 1 <= len(request.templates) <= 32
            and type(request.preview_budget) is int and 1 <= request.preview_budget <= 32,
            'unadmitted or stale material-conditioned world request')
    require(not world.get('structural_history_origin') and not world.get('positioned_material_records')
            and not world.get('institutional_access_rules'), 'unconditioned structural base required')
    before = canonical(world)
    compiled = []
    for t in request.templates:
        require(type(t) is Template and t in admitted and _names(t.course) and bool(t.course)
                and t.actor in request.actor_ids and _text(t.operation) and t.location in world['sites']
                and _text(t.warrant) and type(t.bindings) is tuple and 1 <= len(t.bindings) <= 256
                and (t.object_ref is None or _text(t.object_ref))
                and (t.recipient_ref is None or t.recipient_ref in request.actor_ids),
                'unadmitted or invalid fictional world template')
        rules = _json(t.rules_json, list)
        require(1 <= len(rules) <= 128 and all(type(r) is dict and 'source_ref' not in r for r in rules)
                and any(r.get('operation') == t.operation and r.get('location') in (t.location,'*') for r in rules),
                'independent fictional rule for operation required')
        bindings = tuple(_compile(b, request.actor_ids, admitted) for b in t.bindings)
        ids = tuple(p['id'] for p,_ in bindings)
        require(len(set(ids)) == len(ids) and not set(ids) & {r.get('id') for r in rules}, 'duplicate authored position/rule id')
        compiled.append(bindings)
    identities = tuple((t.course,t.actor,t.operation,t.location,t.object_ref,t.recipient_ref) for t in request.templates)
    require(len(set(identities)) == len(identities), 'ambiguous material-conditioned world templates')
    reading = material_read(request.demand, admitted=admitted)
    cases = tuple((episode_id(c.episode), c) for c in reading.cases)
    require(len({k for k,_ in cases}) == len(cases), 'duplicate material case')
    offers = []; correspondences = []
    for eid, case in cases:
        for t, bindings in zip(request.templates, compiled):
            courses = tuple(c for c in case.courses if c.activities == t.course)
            require(len(courses) <= 1, 'ambiguous exact material course')
            if not courses:
                offers.append(Offer(eid,t,(),(),'COURSE_NOT_AVAILABLE_IN_READING',None)); continue
            signals = _signals(case, courses[0]); selected = []; rows = []; missing = False
            for b,(p,table) in zip(t.bindings, bindings):
                values = tuple(canonical(signals[k]) for k in b.axes)
                if values not in table:
                    selected.append((p['id'],values,'UNMAPPED',None)); missing = True; continue
                value = table[values]
                selected.append((p['id'],values,'EXPLICIT_OMISSION' if value is None else 'MAPPED_FICTIONAL_VALUE',value))
                if value is not None:
                    rows.append(dict(p,value=value))
            c = None
            if missing:
                state = 'HELD_UNMAPPED_MATERIAL_SIGNAL'
            elif len(correspondences) >= request.preview_budget:
                state = 'UNSEARCHED_WORLD_PREVIEW_BUDGET'
            else:
                state = 'PREPARED_CONDITIONAL_FICTIONAL_CORRESPONDENCE'
                c = Correspondence(eid,t.course,t.actor,t.operation,t.location,canonical(rows),t.rules_json,
                                   t.warrant,None,t.object_ref,t.recipient_ref)
                correspondences.append(c)
            offers.append(Offer(eid,t,tuple(sorted(signals.items())),tuple(selected),state,c))
    require(canonical(world) == before, 'changed base world during preparation')
    world_plan = (WorldPlan(request.demand,request.world_digest,request.actor_ids,tuple(correspondences),request.warrant)
                  if correspondences else None)
    state = ('NO_PREPARED_CORRESPONDENCES' if not correspondences else
             'PARTIAL_CONDITIONAL_WORLD_PREPARATION' if reading.state != 'COMPLETE_BOUNDED_MATERIAL_OFFERS' or
             any(o.correspondence is None for o in offers) else 'COMPLETE_BOUNDED_CONDITIONAL_WORLD_PREPARATION')
    return Prepared(request,reading,tuple(offers),world_plan,state)


def read(world, prepared, *, admitted):
    """Recompute exact material conditions; only separately admitted choices reach C175."""
    require(type(admitted) is tuple and type(prepared) is Prepared and prepared in admitted,
            'unadmitted conditional material world preparation')
    fresh = prepare(world,prepared.request,admitted=admitted)
    require(fresh == prepared, 'stale or changed conditional material world preparation')
    result = None
    if prepared.world_plan is not None:
        plan = prepared.world_plan
        require(plan in admitted and all(c in admitted for c in plan.correspondences),
                'conditional fictional choices require separate admission')
        result = world_preview(world,plan,admitted=admitted)
        require(result['reading'] == fresh.reading and tuple(p.correspondence for p in result['previews']) == plan.correspondences,
                'changed material reading or preview census')
    return dict(prepared=fresh,preview=result,selected=None,world_write=None,actor_transition=None,issued=None,
                grade='REPLAYED_MATERIAL_CONDITIONED_FICTIONAL_PREVIEW_NOT_ISSUANCE')
