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
_CORE_CHEAP = _REQUIRED | frozenset(('known', 'possible', 'exercised', 'attained',
                                     'case_state', 'withdrawal_present', 'withdrawal_absent'))
_OPTIONAL_OWNER_AXES = frozenset(('route_burdens', 'route_bearers', 'route_cuts_status',
                                  'route_cuts', 'episode_stock', 'episode_relations',
                                  'episode_lineage'))
_AXES = _CORE_CHEAP | _OPTIONAL_OWNER_AXES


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
    require(set(p) == {'id', 'actor', 'field', 'effective_from', 'effective_until'}
            and all(_text(p[k]) for k in ('id', 'actor', 'field')) and p['actor'] in actors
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


def _json_safe_attr(val):
    if val is None or type(val) in (bool, int, float, str):
        return val
    if type(val) in (tuple, list):
        return tuple(_json_safe_attr(x) for x in val)
    if type(val) is dict:
        return {str(k): _json_safe_attr(v) for k, v in sorted(val.items(), key=lambda kv: str(kv[0]))}
    return str(val)


def _intervals_overlap(a_from, a_until, b_from, b_until):
    a_end = float('inf') if a_until is None else a_until
    b_end = float('inf') if b_until is None else b_until
    return max(a_from, b_from) <= min(a_end, b_end)


def _signals(case, course, *, requested_axes=None):
    """Extract material signals; compute optional owner dimensions lazily when requested_axes is bounded."""
    want = _AXES if requested_axes is None else (_CORE_CHEAP | (set(requested_axes) & _OPTIONAL_OWNER_AXES))
    material = tuple(case.material_history)
    recipes = tuple(case.recipe_history)
    require(all(type(r) is tuple and len(r) == 7 and _text(r[4]) for r in material)
            and all(type(r) is tuple and len(r) == 4 and _text(r[3]) for r in recipes),
            'changed C124 challenge history shape')
    out = dict(
        course_state=course.state,
        exhaustive=course.exhaustive,
        historical_uncertainty=case.historical_uncertainty,
        material_challenges=tuple(r[4] for r in material),
        recipe_challenges=tuple(r[3] for r in recipes),
        known=course.known,
        possible=course.possible,
        exercised=course.exercised_in_episode,
        attained=case.attained_in_episode,
        case_state=case.state,
        withdrawal_present=case.withdrawal_present,
        withdrawal_absent=case.withdrawal_absent,
    )
    if 'route_burdens' in want:
        out['route_burdens'] = tuple(
            tuple(_json_safe_attr(b) for b in getattr(r, 'burdens', ()))
            for r in getattr(course, 'routes', ())
        )
    if 'route_bearers' in want:
        bearers = set()
        for r in getattr(course, 'routes', ()):
            for b in getattr(r, 'burdens', ()):
                if isinstance(b, (tuple, list)) and len(b) >= 1 and b[0] is not None:
                    bearers.add(str(b[0]))
            for prac in getattr(r, 'practices', ()):
                for party in getattr(prac, 'parties', ()):
                    if party is not None:
                        bearers.add(str(party))
        out['route_bearers'] = tuple(sorted(bearers))
    if 'route_cuts_status' in want or 'route_cuts' in want:
        cuts_raw = getattr(course, 'cuts', None)
        if 'route_cuts_status' in want:
            out['route_cuts_status'] = (
                'UNKNOWN_CUTS' if cuts_raw is None else
                'EMPTY_CUTS' if len(cuts_raw) == 0 else
                'BOUNDED_CUTS'
            )
        if 'route_cuts' in want:
            out['route_cuts'] = None if cuts_raw is None else tuple(_json_safe_attr(c) for c in cuts_raw)
    if want & {'episode_stock', 'episode_relations', 'episode_lineage'}:
        ep = getattr(case, 'episode', None)
        if 'episode_stock' in want:
            out['episode_stock'] = _json_safe_attr(getattr(ep, 'stock', None)) if ep is not None else None
        if 'episode_relations' in want:
            out['episode_relations'] = _json_safe_attr(getattr(ep, 'relations', None)) if ep is not None else None
        if 'episode_lineage' in want:
            out['episode_lineage'] = _json_safe_attr(getattr(ep, 'lineage', None)) if ep is not None else None
    return out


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
    template_axes = []
    for t in request.templates:
        require(type(t) is Template and t in admitted and _names(t.course) and bool(t.course)
                and t.actor in request.actor_ids and _text(t.operation) and t.location in world['sites']
                and _text(t.warrant) and type(t.bindings) is tuple and 1 <= len(t.bindings) <= 256
                and (t.object_ref is None or _text(t.object_ref))
                and (t.recipient_ref is None or t.recipient_ref in request.actor_ids),
                'unadmitted or invalid fictional world template')
        rules = _json(t.rules_json, list)
        require(1 <= len(rules) <= 128 and all(type(r) is dict and 'source_ref' not in r for r in rules)
                and any(r.get('operation') == t.operation and r.get('location') in (t.location, '*') for r in rules),
                'independent fictional rule for operation required')
        bindings = tuple(_compile(b, request.actor_ids, admitted) for b in t.bindings)
        ids = tuple(p['id'] for p, _ in bindings)
        require(len(set(ids)) == len(ids) and not set(ids) & {r.get('id') for r in rules},
                'duplicate authored position/rule id')
        compiled.append(bindings)
        template_axes.append(frozenset(ax for b in t.bindings for ax in b.axes))
    identities = tuple((t.course, t.actor, t.operation, t.location, t.object_ref, t.recipient_ref)
                       for t in request.templates)
    require(len(set(identities)) == len(identities), 'ambiguous material-conditioned world templates')
    reading = material_read(request.demand, admitted=admitted)
    cases = tuple((episode_id(c.episode), c) for c in reading.cases)
    require(len({k for k, _ in cases}) == len(cases), 'duplicate material case')
    offers = []
    correspondences = []
    for eid, case in cases:
        for t, bindings, req_axes in zip(request.templates, compiled, template_axes):
            courses = tuple(c for c in case.courses if c.activities == t.course)
            require(len(courses) <= 1, 'ambiguous exact material course')
            if not courses:
                offers.append(Offer(eid, t, (), (), 'COURSE_NOT_AVAILABLE_IN_READING', None))
                continue
            signals = _signals(case, courses[0], requested_axes=req_axes)
            selected = []
            rows = []
            missing = False
            ambiguous = False
            for b, (p, table) in zip(t.bindings, bindings):
                values = tuple(canonical(signals[k]) for k in b.axes)
                if values not in table:
                    selected.append((p['id'], values, 'UNMAPPED', None))
                    missing = True
                    continue
                value = table[values]
                selected.append((
                    p['id'],
                    values,
                    'EXPLICIT_OMISSION' if value is None else 'MAPPED_FICTIONAL_VALUE',
                    value,
                ))
                if value is not None:
                    for prior in rows:
                        if (prior['actor'] == p['actor'] and prior['field'] == p['field']
                                and _intervals_overlap(prior['effective_from'], prior['effective_until'],
                                                       p['effective_from'], p['effective_until'])
                                and prior['value'] != value):
                            ambiguous = True
                    rows.append(dict(p, value=value))
            c = None
            if missing:
                state = 'HELD_UNMAPPED_MATERIAL_SIGNAL'
            elif ambiguous:
                state = 'HELD_AMBIGUOUS_MATERIAL_BINDING'
            elif len(correspondences) >= request.preview_budget:
                state = 'UNSEARCHED_WORLD_PREVIEW_BUDGET'
            else:
                state = 'PREPARED_CONDITIONAL_FICTIONAL_CORRESPONDENCE'
                c = Correspondence(eid, t.course, t.actor, t.operation, t.location, canonical(rows),
                                   t.rules_json, t.warrant, None, t.object_ref, t.recipient_ref)
                correspondences.append(c)
            offers.append(Offer(eid, t, tuple(sorted(signals.items())), tuple(selected), state, c))
    require(canonical(world) == before, 'changed base world during preparation')
    world_plan = (WorldPlan(request.demand, request.world_digest, request.actor_ids,
                            tuple(correspondences), request.warrant)
                  if correspondences else None)
    state = ('NO_PREPARED_CORRESPONDENCES' if not correspondences else
             'PARTIAL_CONDITIONAL_WORLD_PREPARATION' if reading.state != 'COMPLETE_BOUNDED_MATERIAL_OFFERS' or
             any(o.correspondence is None for o in offers) else 'COMPLETE_BOUNDED_CONDITIONAL_WORLD_PREPARATION')
    return Prepared(request, reading, tuple(offers), world_plan, state)


def read(world, prepared, *, admitted):
    """Recompute exact material conditions; only separately admitted choices reach C175."""
    require(type(admitted) is tuple and type(prepared) is Prepared and prepared in admitted,
            'unadmitted conditional material world preparation')
    fresh = prepare(world, prepared.request, admitted=admitted)
    require(fresh == prepared, 'stale or changed conditional material world preparation')
    result = None
    if prepared.world_plan is not None:
        plan = prepared.world_plan
        require(plan in admitted and all(c in admitted for c in plan.correspondences),
                'conditional fictional choices require separate admission')
        result = world_preview(world, plan, admitted=admitted)
        require(result['reading'] == fresh.reading
                and tuple(p.correspondence for p in result['previews']) == plan.correspondences,
                'changed material reading or preview census')
    return dict(prepared=fresh, preview=result, selected=None, world_write=None, actor_transition=None,
                issued=None, grade='REPLAYED_MATERIAL_CONDITIONED_FICTIONAL_PREVIEW_NOT_ISSUANCE')


def select_practical_options_from_preview(replayed_bundle, *, episode: str):
    """Rank/filter practical options from C189->C175 gate outcomes without assigning motives (§11.6)."""
    require(type(replayed_bundle) is dict
            and replayed_bundle.get('grade') == 'REPLAYED_MATERIAL_CONDITIONED_FICTIONAL_PREVIEW_NOT_ISSUANCE'
            and _text(episode),
            'valid C189 replayed preview bundle and episode required')
    preview_block = replayed_bundle.get('preview')
    previews = () if preview_block is None else tuple(preview_block.get('previews', ()))
    matching = tuple(p for p in previews if p.correspondence.episode == episode)
    permitted = tuple(
        dict(
            operation=p.correspondence.operation,
            location=p.correspondence.location,
            course=p.correspondence.course,
            actor=p.correspondence.actor,
            gate_state=p.gate_state,
            material_state=p.material_state,
            assigned_motive=None,
            route_probability=None,
        )
        for p in matching
        if p.gate_state == 'PERMITTED_BY_ALL_RULES' and p.material_possible
    )
    blocked_or_held = tuple(
        dict(
            operation=p.correspondence.operation,
            location=p.correspondence.location,
            course=p.correspondence.course,
            actor=p.correspondence.actor,
            gate_state=p.gate_state,
            material_state=p.material_state,
            assigned_motive=None,
            route_probability=None,
        )
        for p in matching
        if not (p.gate_state == 'PERMITTED_BY_ALL_RULES' and p.material_possible)
    )
    return dict(
        episode=episode,
        permitted_practical_options=permitted,
        blocked_or_unresolved_options=blocked_or_held,
        assigned_motive=None,
        route_probability=None,
        world_write=None,
        grade='MATERIAL_PRACTICAL_OPTION_COMPARISON_WITHOUT_MOTIVE_ASSIGNMENT',
    )



def compile_bounded_c189_correspondence_offers(
    demand: Demand,
    templates: tuple[Template, ...],
    *,
    admitted: tuple,
    warrant: str,
) -> dict:
    """Order 8 / T68: Actor-free C189 conditional material offer compiler.

    Evaluates C174 material demand cases against admitted C189 Templates/Bindings
    without invoking C175 world_preview or importing any closed SOROK actor module.
    """
    require(type(demand) is Demand and demand in admitted, "admitted C174 Demand required")
    require(type(warrant) is str and bool(warrant.strip()) and warrant == warrant.strip(), "non-empty unpadded warrant required")
    require(type(templates) is tuple and 1 <= len(templates) <= 16, "1..16 C189 templates required")
    reading = material_read(demand, admitted=admitted)

    offers = []
    for t in templates:
        require(
            type(t) is Template
            and t in admitted
            and _names(t.course)
            and bool(t.course)
            and _text(t.actor)
            and _text(t.operation)
            and _text(t.location)
            and _text(t.warrant)
            and type(t.bindings) is tuple
            and 1 <= len(t.bindings) <= 256
            and (t.object_ref is None or _text(t.object_ref))
            and (t.recipient_ref is None or _text(t.recipient_ref)),
            "admitted valid C189 Template required",
        )
        rules = _json(t.rules_json, list)
        require(
            1 <= len(rules) <= 128
            and all(type(r) is dict and "source_ref" not in r for r in rules)
            and any(r.get("operation") == t.operation and r.get("location") in (t.location, "*") for r in rules),
            "independent fictional rule for operation required",
        )
        allowed_actors = (
            (t.actor,)
            if (t.recipient_ref is None or t.recipient_ref == t.actor)
            else (t.actor, t.recipient_ref)
        )
        compiled_bindings = tuple(_compile(b, allowed_actors, admitted) for b in t.bindings)
        b_ids = tuple(p["id"] for p, _ in compiled_bindings)
        require(
            len(set(b_ids)) == len(b_ids) and not (set(b_ids) & {r.get("id") for r in rules}),
            "duplicate authored position/rule id",
        )
        req_axes = frozenset(ax for b in t.bindings for ax in b.axes)
        for case in reading.cases:
            for course in case.courses:
                if course.activities != t.course:
                    continue
                sig = _signals(case, course, requested_axes=req_axes)
                mapped_pairs = []
                active_rows = []
                blocked = False
                ambiguous = False
                for b, (p, lookup) in zip(t.bindings, compiled_bindings):
                    vec = tuple(canonical(sig[ax]) for ax in b.axes)
                    val = lookup.get(vec)
                    if val is None or val == "excluded":
                        blocked = True
                    else:
                        for prior in active_rows:
                            if (
                                prior["actor"] == p["actor"]
                                and prior["field"] == p["field"]
                                and _intervals_overlap(
                                    prior["effective_from"],
                                    prior["effective_until"],
                                    p["effective_from"],
                                    p["effective_until"],
                                )
                                and prior["value"] != val
                            ):
                                ambiguous = True
                        active_rows.append(dict(p, value=val))
                    mapped_pairs.append((b.position_json, val))
                state = (
                    "INHIBITED_BY_AMBIGUOUS_BINDING"
                    if ambiguous
                    else ("FEASIBLE_LOCAL_OFFER" if not blocked else "INHIBITED_BY_CONDITION")
                )
                ep_id = episode_id(case.episode)
                offers.append(Offer(ep_id, t, tuple((k, canonical(sig[k])) for k in sorted(sig)), tuple(mapped_pairs), state, None))

    digest_payload = [
        {"episode": o.episode, "operation": o.template.operation, "state": o.state, "mapped": list(o.mapped)}
        for o in offers
    ]
    return {
        "warrant": warrant,
        "offer_count": len(offers),
        "feasible_count": sum(1 for o in offers if o.state == "FEASIBLE_LOCAL_OFFER"),
        "inhibited_count": sum(1 for o in offers if o.state != "FEASIBLE_LOCAL_OFFER"),
        "offers": tuple(offers),
        "world_write": None,
        "actor_transition": None,
        "closed_actor_invoked": False,
        "offers_digest": key(digest_payload),
    }
