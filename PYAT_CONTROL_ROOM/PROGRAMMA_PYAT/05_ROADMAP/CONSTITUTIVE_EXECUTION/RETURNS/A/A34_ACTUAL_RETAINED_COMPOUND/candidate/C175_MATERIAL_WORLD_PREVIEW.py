"""Compare C174 conditional material offers with authored SOROK world rules.

The source and world courts remain separate. This is a detached preview via
R36's real authoring/admission/evaluation owners, not a ledger or issuer.
Only explicit fictional world premises cross the boundary; raw evidence and
internal historical observations remain in the PYAT-side reading.
"""
from dataclasses import dataclass
from copy import deepcopy
import json
from C115_BECOMING_FORMATIONS import require, episode_id, canonical, key
from C174_MATERIAL_SITUATED_RECIPIENT import Demand, read


@dataclass(frozen=True)
class Correspondence:
    episode: str
    course: tuple
    actor: str
    operation: str
    location: str
    positions_json: str
    rules_json: str
    warrant: str
    # Separately authored prediction of the world gate, not inferred from Field.
    expected_gate: str | None = None
    object_ref: str | None = None
    recipient_ref: str | None = None


@dataclass(frozen=True)
class Plan:
    demand: Demand
    world_digest: str
    actor_ids: tuple
    correspondences: tuple
    warrant: str


@dataclass(frozen=True)
class Preview:
    correspondence: Correspondence
    material_state: str
    material_exhaustive: bool
    material_known: bool
    material_possible: bool
    gate_state: str
    gate_challenge: str
    authored_packet_json: str
    world_digest: str
    gate_evaluation_json: str
    grade: str = 'DETACHED_FICTIONAL_WORLD_PREVIEW_NOT_ISSUANCE'


def _text(x):
    return type(x) is str and bool(x.strip())


def _rows(raw):
    require(type(raw) is str and len(raw.encode()) <= 262144, 'bounded authored rows required')
    rows = json.loads(raw)
    require(type(rows) is list and canonical(rows) == raw and
            all(type(r) is dict and 'source_ref' not in r for r in rows),
            'exact independent authored rows required')
    return rows


def preview(world, plan, *, admitted):
    from authored_world_handoff import _prepare
    from um_sorok_organism.material_conjunction import (
        admit_authored_structural_history, evaluate_material_conjunction)
    require(type(admitted) is tuple and type(plan) is Plan and plan in admitted
            and type(plan.demand) is Demand and plan.demand in admitted
            and type(world) is dict and key(world) == plan.world_digest and _text(plan.warrant)
            and type(plan.actor_ids) is tuple and 1 <= len(plan.actor_ids) <= 256
            and all(_text(x) for x in plan.actor_ids) and len(set(plan.actor_ids)) == len(plan.actor_ids)
            and type(plan.correspondences) is tuple and 1 <= len(plan.correspondences) <= 32
            and all(type(c) is Correspondence and c in admitted for c in plan.correspondences),
            'unadmitted or stale material world preview')
    # R36 can append rules to an existing world; this comparison deliberately
    # uses one unconditioned structural base, so siblings cannot inherit gates.
    require(not world.get('structural_history_origin') and not world.get('positioned_material_records')
            and not world.get('institutional_access_rules'), 'unconditioned structural base required')
    before = canonical(world)
    reading = read(plan.demand, admitted=admitted)
    cases = {episode_id(c.episode): c for c in reading.cases}
    require(len(cases) == len(reading.cases), 'ambiguous material episode census')
    identities = tuple((c.episode,c.course,c.actor,c.operation,c.location,c.object_ref,c.recipient_ref)
                       for c in plan.correspondences)
    require(len(set(identities)) == len(identities), 'duplicate world comparison')
    states = ('NO_ADDITIONAL_RULE','BLOCKED','UNRESOLVED','PERMITTED_BY_ALL_RULES')
    rows = []
    for c in plan.correspondences:
        require(_text(c.warrant) and c.episode in cases and c.actor in plan.actor_ids
                and _text(c.operation) and c.location in world['sites']
                and (c.expected_gate is None or c.expected_gate in states)
                and (c.recipient_ref is None or c.recipient_ref in plan.actor_ids),
                'unbound world correspondence')
        case = cases[c.episode]
        courses = tuple(x for x in case.courses if x.activities == c.course)
        require(len(courses) == 1, 'unbound or ambiguous material course')
        course = courses[0]
        # Unknown search is not a negative material result or a warrant for a gate.
        # An explicit world conjecture can still be compared; neither court is promoted.
        positions, rules = _rows(c.positions_json), _rows(c.rules_json)
        require(bool(rules) and any(r.get('operation') == c.operation and
                r.get('location') in (c.location,'*') for r in rules),
                'authored rule for requested operation required')
        # Only content identities, not native records, route descriptions, source
        # payloads or historical observation values, enter the fictional sidecar.
        evidence = dict(grade='MODELED_MATERIAL_PREVIEW_REFERENCE_ONLY',
                        episode=c.episode, course_digest=key(c.course),
                        demand_digest=key([plan.demand.bearer, plan.demand.need, plan.demand.activities]),
                        correspondence_digest=key([c.episode,c.course,c.actor,c.operation,c.location,
                                                  c.positions_json,c.rules_json,c.warrant,c.expected_gate,
                                                  c.object_ref,c.recipient_ref]))
        packet = _prepare(evidence, scenario_id='material-preview:'+evidence['correspondence_digest'],
                          rationale=c.warrant, positions=positions, rules=rules)
        candidate = deepcopy(world)
        admit_authored_structural_history(candidate,set(plan.actor_ids),packet['authored_structural_history'])
        evaluation = evaluate_material_conjunction(candidate,c.actor,c.location,c.operation,
                                                  object_ref=c.object_ref,recipient_ref=c.recipient_ref)
        gate = evaluation['decision']
        require(gate in states, 'unrecognized incumbent world gate result')
        status = ('NO_INDEPENDENT_GATE_PREDICTION' if c.expected_gate is None else
                  'GATE_PREDICTION_MATCHED' if gate == c.expected_gate else
                  'GATE_PREDICTION_DIFFERED')
        rows.append(Preview(c,course.state,course.exhaustive,course.known,course.possible,
                            gate,status,canonical(packet),key(candidate),canonical(evaluation)))
    require(canonical(world) == before and key(world) == plan.world_digest,
            'base world changed during preview')
    return dict(reading=reading, previews=tuple(rows),
                unrequested_episodes=tuple(eid for eid in cases if eid not in {c.episode for c in plan.correspondences}),
                selected=None, world_write=None, actor_transition=None,
                grade='INTERNAL_COUNTERFACTUAL_WORLD_COMPARISON')
