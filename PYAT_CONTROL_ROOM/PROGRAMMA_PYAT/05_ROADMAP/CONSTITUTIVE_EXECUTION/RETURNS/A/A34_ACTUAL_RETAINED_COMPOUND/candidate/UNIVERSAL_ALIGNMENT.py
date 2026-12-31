"""Universal cross-context alignment: entity, attribute, context and time maps.

Correspondences are explicit premises, never inferred identity or pooled
denominators. Only declared EXACT translations are admitted into an aligned
EvidenceFabric; all other observations are retained in a held audit with
reason codes. Source provenance remains attached. Generated architecture only.
"""
from dataclasses import dataclass, field
import json
from UNIVERSAL_EVIDENCE_INTERFACE import (
    Entity, Source, Observation, Bundle, EvidenceFabric, canonical, digest,
)
from UNIVERSAL_CONCEPT_FORMATION import Concept, _scope


_GRADES = ('EXACT', 'NARROWER', 'BROADER', 'CONTEXTUAL', 'UNKNOWN')


def _val(value):
    if type(value) is str and value.startswith('"'):
        try:
            parsed = json.loads(value)
            if type(parsed) is str and canonical(parsed) == value:
                return value
        except ValueError:
            pass
    return canonical(value)


@dataclass(frozen=True)
class EntityTranslation:
    source_kind: str
    source_key: str
    target_entity: Entity
    grade: str = 'EXACT'

    def __post_init__(self):
        if not self.source_kind or not self.source_key or type(self.target_entity) is not Entity:
            raise ValueError('typed source and target entity required')
        if self.grade not in _GRADES:
            raise ValueError('unknown correspondence grade')

    def data(self):
        return {'source_kind': self.source_kind, 'source_key': self.source_key,
                'target_entity': self.target_entity.data(), 'grade': self.grade}


@dataclass(frozen=True)
class AttributeTranslation:
    source_predicate: str
    source_value: str
    target_predicate: str
    target_value: str
    grade: str = 'EXACT'

    def __post_init__(self):
        if not self.source_predicate or not self.target_predicate:
            raise ValueError('source and target predicate required')
        if self.grade not in _GRADES:
            raise ValueError('unknown correspondence grade')
        object.__setattr__(self, 'source_value', _val(self.source_value))
        object.__setattr__(self, 'target_value', _val(self.target_value))

    def data(self):
        return {'source_predicate': self.source_predicate,
                'source_value': self.source_value,
                'target_predicate': self.target_predicate,
                'target_value': self.target_value, 'grade': self.grade}


@dataclass(frozen=True)
class TemporalTranslation:
    source_at: str
    target_at: str
    relation: str = 'EXACT'

    def __post_init__(self):
        if (type(self.source_at) is not str or not self.source_at.strip()
                or type(self.target_at) is not str or not self.target_at.strip()):
            raise ValueError('source and target time must be nonempty strings')
        if self.relation not in ('EXACT', 'WITHIN', 'CONTAINS', 'OVERLAPS', 'UNKNOWN'):
            raise ValueError('unknown temporal relation')

    def data(self):
        return {'source_at': self.source_at, 'target_at': self.target_at,
                'relation': self.relation}


@dataclass(frozen=True)
class ContextTranslation:
    source_key: str
    source_value: str
    target_key: str
    target_value: str
    grade: str = 'EXACT'

    def __post_init__(self):
        if not self.source_key or not self.target_key:
            raise ValueError('source and target context key required')
        if self.grade not in _GRADES:
            raise ValueError('unknown context correspondence grade')
        object.__setattr__(self, 'source_value', _val(self.source_value))
        object.__setattr__(self, 'target_value', _val(self.target_value))

    def data(self):
        return {'source_key': self.source_key, 'source_value': self.source_value,
                'target_key': self.target_key, 'target_value': self.target_value,
                'grade': self.grade}


@dataclass(frozen=True)
class Crosswalk:
    name: str
    entity_map: tuple = ()
    attribute_map: tuple = ()
    temporal_map: tuple = ()
    context_map: tuple = ()
    identity_temporal: tuple = ()
    identity_context_keys: tuple = ()
    valid_times: tuple = ()
    valid_window: tuple | None = None
    required_regime: tuple = ()
    id: str = field(init=False)

    def __post_init__(self):
        if not self.name:
            raise ValueError('crosswalk name required')
        e = {}
        for row in self.entity_map:
            if type(row) is not EntityTranslation:
                raise ValueError('typed entity translations required')
            key = (row.source_kind, row.source_key)
            if key in e and e[key] != row:
                raise ValueError('ambiguous entity correspondence')
            e[key] = row
        a = {}
        for row in self.attribute_map:
            if type(row) is not AttributeTranslation:
                raise ValueError('typed attribute translations required')
            key = (row.source_predicate, row.source_value)
            if key in a and a[key] != row:
                raise ValueError('ambiguous attribute correspondence')
            a[key] = row
        t = {}
        for row in self.temporal_map:
            if type(row) is not TemporalTranslation:
                raise ValueError('typed temporal translations required')
            if row.source_at in t and t[row.source_at] != row:
                raise ValueError('ambiguous temporal correspondence')
            t[row.source_at] = row
        c = {}
        for row in self.context_map:
            if type(row) is not ContextTranslation:
                raise ValueError('typed context translations required')
            key = (row.source_key, row.source_value)
            if key in c and c[key] != row:
                raise ValueError('ambiguous context correspondence')
            c[key] = row
        if (type(self.identity_temporal) not in (tuple, list)
                or any(type(x) is not str or not x.strip() for x in self.identity_temporal)):
            raise ValueError('identity_temporal must be nonempty strings')
        if (type(self.identity_context_keys) not in (tuple, list)
                or any(type(x) is not str or not x.strip() for x in self.identity_context_keys)):
            raise ValueError('identity_context_keys must be nonempty strings')
        id_t = tuple(sorted(set(self.identity_temporal)))
        id_c = tuple(sorted(set(self.identity_context_keys)))

        if type(self.valid_times) not in (tuple, list) or any(type(x) is not str or not x.strip() for x in self.valid_times):
            raise ValueError('valid_times must be nonempty strings')
        v_times = tuple(sorted(set(self.valid_times)))

        v_win = None
        if self.valid_window is not None:
            if (type(self.valid_window) not in (tuple, list) or len(self.valid_window) != 2
                    or any(type(x) is not str or not x.strip() for x in self.valid_window)
                    or self.valid_window[0] > self.valid_window[1]):
                raise ValueError('valid_window requires ordered (start, end) time bounds')
            v_win = (self.valid_window[0], self.valid_window[1])

        if type(self.required_regime) not in (tuple, list):
            raise ValueError('required_regime must be key-value pairs')
        reg_map = {}
        for item in self.required_regime:
            if type(item) not in (tuple, list) or len(item) != 2:
                raise ValueError('required_regime entries must be (key, value) pairs')
            rk, rv = item
            if type(rk) is not str or not rk:
                raise ValueError('required_regime key must be nonempty string')
            cv = _val(rv)
            if rk in reg_map and reg_map[rk] != cv:
                raise ValueError('conflicting required_regime values')
            reg_map[rk] = cv
        reg_tuple = tuple(sorted(reg_map.items()))

        object.__setattr__(self, 'identity_temporal', id_t)
        object.__setattr__(self, 'identity_context_keys', id_c)
        object.__setattr__(self, 'valid_times', v_times)
        object.__setattr__(self, 'valid_window', v_win)
        object.__setattr__(self, 'required_regime', reg_tuple)
        object.__setattr__(self, '_entities', e)
        object.__setattr__(self, '_attributes', a)
        object.__setattr__(self, '_temporal', t)
        object.__setattr__(self, '_contexts', c)
        object.__setattr__(self, '_id_temporal_set', frozenset(id_t))
        object.__setattr__(self, '_id_context_set', frozenset(id_c))
        object.__setattr__(self, '_valid_times_set', frozenset(v_times))
        object.__setattr__(self, '_required_regime_dict', reg_map)
        payload = {
            'name': self.name, 'entity_map': [x.data() for x in self.entity_map],
            'attribute_map': [x.data() for x in self.attribute_map],
            'temporal_map': [x.data() for x in self.temporal_map],
            'context_map': [x.data() for x in self.context_map],
        }
        if id_t:
            payload['identity_temporal'] = list(id_t)
        if id_c:
            payload['identity_context_keys'] = list(id_c)
        if v_times:
            payload['valid_times'] = list(v_times)
        if v_win is not None:
            payload['valid_window'] = list(v_win)
        if reg_tuple:
            payload['required_regime'] = [[k, v] for k, v in reg_tuple]
        object.__setattr__(self, 'id', digest(payload))


@dataclass(frozen=True)
class HeldObservation:
    observation: Observation
    reasons: tuple


@dataclass(frozen=True)
class AlignmentResult:
    crosswalk_id: str
    fabric: EvidenceFabric
    accepted: int
    held: tuple


@dataclass(frozen=True)
class QualifiedHeldObservation:
    source_bundle_id: str
    observation: Observation
    reasons: tuple


@dataclass(frozen=True)
class AlignmentLineageRow:
    source_bundle_id: str
    source_observation: Observation
    target_bundle_id: str
    target_observation: Observation
    route_id: str


@dataclass(frozen=True)
class QualifiedAlignmentResult:
    source_snapshot_digest: str
    route_ids: tuple
    fabric: EvidenceFabric
    accepted: int
    held: tuple
    lineage: tuple


def _check_crosswalk_applicability(source_at, target_at, obs_ctx_dict, cw, reasons):
    if cw._valid_times_set:
        if source_at is None or (source_at not in cw._valid_times_set and (target_at is None or target_at not in cw._valid_times_set)):
            reasons.append('CROSSWALK_OUTSIDE_VALID_TIME')
    if cw.valid_window is not None:
        lo, hi = cw.valid_window
        probe = source_at if source_at is not None else target_at
        if probe is None or not (lo <= probe <= hi):
            if 'CROSSWALK_OUTSIDE_VALID_TIME' not in reasons:
                reasons.append('CROSSWALK_OUTSIDE_VALID_TIME')
    if cw._required_regime_dict:
        for rk, rv in cw._required_regime_dict.items():
            if obs_ctx_dict.get(rk) != rv:
                reasons.append('CROSSWALK_OUTSIDE_REGIME_SCOPE')
                break


def _translate_observation(o, cw, held):
    reasons = []
    entity_row = cw._entities.get((o.subject.kind, o.subject.key))
    if entity_row is None:
        reasons.append('ENTITY_UNMAPPED')
    elif entity_row.grade != 'EXACT':
        reasons.append('ENTITY_NOT_EXACT')
    attr_row = cw._attributes.get((o.predicate, o.value_json))
    if attr_row is None:
        reasons.append('ATTRIBUTE_UNMAPPED')
    elif attr_row.grade != 'EXACT':
        reasons.append('ATTRIBUTE_NOT_EXACT')

    target_at = None
    if o.at is not None:
        if o.at in cw._temporal:
            tr = cw._temporal[o.at]
            if tr.relation != 'EXACT':
                reasons.append('TEMPORAL_NOT_EXACT')
            else:
                target_at = tr.target_at
        elif o.at in cw._id_temporal_set:
            target_at = o.at
        else:
            reasons.append('TEMPORAL_UNMAPPED')

    obs_ctx_dict = dict(o.context)
    _check_crosswalk_applicability(o.at, target_at, obs_ctx_dict, cw, reasons)

    context = []
    for key, value in o.context:
        tr = cw._contexts.get((key, value))
        if tr is not None:
            if tr.grade != 'EXACT':
                reasons.append('CONTEXT_NOT_EXACT')
            else:
                context.append((tr.target_key, tr.target_value))
        elif key in cw._id_context_set:
            context.append((key, value))
        else:
            reasons.append('CONTEXT_UNMAPPED')

    if reasons:
        held.append(HeldObservation(o, tuple(sorted(set(reasons)))))
        return None
    context = tuple(sorted(context))
    if len({k for k, _ in context}) != len(context):
        held.append(HeldObservation(o, ('CONTEXT_COLLISION',)))
        return None
    return Observation(attr_row.target_predicate, entity_row.target_entity,
                       attr_row.target_value, o.source, o.locator + '#aligned:' + cw.id[:16],
                       context, at=target_at, unit=o.unit, mode=o.mode, status=o.status)


def align_fabric(fabric, crosswalk):
    if type(fabric) is not EvidenceFabric or type(crosswalk) is not Crosswalk:
        raise ValueError('EvidenceFabric and Crosswalk required')
    held = []
    out = EvidenceFabric.empty()
    accepted = 0
    for bid in fabric.active:
        b = fabric._by_id[bid]
        rows = []
        for o in b.observations:
            translated = _translate_observation(o, crosswalk, held)
            if translated is not None:
                rows.append(translated)
                accepted += 1
        if rows:
            out = out.admit(Bundle('aligned:' + crosswalk.id[:16] + ':' + b.adapter,
                                   b.source, tuple(rows)))
    return AlignmentResult(crosswalk.id, out, accepted, tuple(held))


def align_fabric_qualified(fabric, routes):
    """Align an EvidenceFabric across one or more Crosswalk routes with full audit lineage."""
    if type(fabric) is not EvidenceFabric:
        raise ValueError('EvidenceFabric required')
    route_tuple = (routes,) if type(routes) is Crosswalk else tuple(routes) if type(routes) in (tuple, list) else ()
    if not route_tuple or any(type(r) is not Crosswalk for r in route_tuple):
        raise ValueError('nonempty Crosswalk routes required')
    route_ids = tuple(r.id for r in route_tuple)
    if len(set(route_ids)) != len(route_ids):
        raise ValueError('duplicate alignment route')

    out = EvidenceFabric.empty()
    accepted = 0
    q_held = []
    lineage = []

    for bid in fabric.active:
        b = fabric._by_id[bid]
        by_route = {r.id: [] for r in route_tuple}
        for o in b.observations:
            matched_rows = []
            per_route_reasons = []
            for cw in route_tuple:
                local_held = []
                tr_obs = _translate_observation(o, cw, local_held)
                if tr_obs is not None:
                    matched_rows.append((cw, tr_obs))
                elif local_held:
                    per_route_reasons.extend(local_held[0].reasons)
            if len(matched_rows) == 1:
                cw, tr_obs = matched_rows[0]
                by_route[cw.id].append((o, tr_obs))
                accepted += 1
            elif len(matched_rows) > 1:
                q_held.append(QualifiedHeldObservation(bid, o, ('AMBIGUOUS_ALIGNMENT_ROUTE',)))
            else:
                q_held.append(QualifiedHeldObservation(bid, o, tuple(sorted(set(per_route_reasons or ('UNMAPPED',))))))

        for cw in route_tuple:
            pairs = by_route[cw.id]
            if pairs:
                t_bundle = Bundle('aligned:' + cw.id[:16] + ':' + b.adapter,
                                  b.source, tuple(tr_obs for _, tr_obs in pairs))
                out = out.admit(t_bundle)
                for src_obs, tr_obs in pairs:
                    lineage.append(AlignmentLineageRow(bid, src_obs, t_bundle.id, tr_obs, cw.id))

    return QualifiedAlignmentResult(
        fabric.snapshot_digest,
        route_ids,
        out,
        accepted,
        tuple(q_held),
        tuple(lineage),
    )


@dataclass(frozen=True)
class ConceptTransport:
    origin: Concept
    mapped_intent: tuple
    target: Concept | None
    status: str
    detail: str


def _normalize_transport_context(context):
    if context is None:
        return {}
    if isinstance(context, dict):
        return {str(k): _val(v) for k, v in context.items()}
    if isinstance(context, (tuple, list)):
        return {str(k): _val(v) for k, v in context}
    raise ValueError('context must be mapping or key-value sequence')


def translate_concept(origin, crosswalk, target_fabric, target_entity_kind, *,
                      at=None, context=None, source_at=None, source_regime=None):
    if type(origin) is not Concept or type(crosswalk) is not Crosswalk or type(target_fabric) is not EvidenceFabric:
        raise ValueError('Concept, Crosswalk and EvidenceFabric required')
    if at is not None and (type(at) is not str or not at.strip()):
        raise ValueError('at must be nonempty string when provided')
    if source_at is not None and (type(source_at) is not str or not source_at.strip()):
        raise ValueError('source_at must be nonempty string when provided')
    mapped = []
    unmapped = []
    for predicate, value in origin.intent:
        row = crosswalk._attributes.get((predicate, value))
        if row is None or row.grade != 'EXACT':
            unmapped.append((predicate, value))
        else:
            mapped.append((row.target_predicate, row.target_value))
    if unmapped:
        return ConceptTransport(origin, tuple(sorted(mapped)), None,
                                'HELD_UNMAPPED_ATTRIBUTES', canonical(unmapped))

    if crosswalk._valid_times_set or crosswalk.valid_window is not None:
        supplied_times = tuple(t for t in (source_at, at) if t is not None)
        outside_time = not supplied_times
        if not outside_time and crosswalk._valid_times_set:
            if any(t not in crosswalk._valid_times_set for t in supplied_times):
                outside_time = True
        if not outside_time and crosswalk.valid_window is not None:
            lo, hi = crosswalk.valid_window
            if any(not (lo <= t <= hi) for t in supplied_times):
                outside_time = True
        if outside_time:
            return ConceptTransport(origin, tuple(sorted(set(mapped))), None,
                                    'HELD_OUTSIDE_VALID_TIME',
                                    canonical({'at': at, 'source_at': source_at}))

    if crosswalk._required_regime_dict:
        reg_ctx = _normalize_transport_context(source_regime if source_regime is not None else context)
        for rk, rv in crosswalk._required_regime_dict.items():
            if reg_ctx.get(rk) != rv:
                return ConceptTransport(origin, tuple(sorted(set(mapped))), None,
                                        'HELD_OUTSIDE_REGIME_SCOPE',
                                        canonical({'required_key': rk}))
        if source_regime is not None and context is not None:
            tgt_ctx = _normalize_transport_context(context)
            for rk, rv in crosswalk._required_regime_dict.items():
                tr_ctx = crosswalk._contexts.get((rk, rv))
                if tr_ctx is not None and tr_ctx.grade == 'EXACT':
                    if tr_ctx.target_key in tgt_ctx and tgt_ctx[tr_ctx.target_key] != tr_ctx.target_value:
                        return ConceptTransport(origin, tuple(sorted(set(mapped))), None,
                                                'HELD_OUTSIDE_REGIME_SCOPE',
                                                canonical({'required_key': tr_ctx.target_key}))
                elif rk in tgt_ctx and tgt_ctx[rk] != rv:
                    return ConceptTransport(origin, tuple(sorted(set(mapped))), None,
                                            'HELD_OUTSIDE_REGIME_SCOPE',
                                            canonical({'required_key': rk}))

    rows_by_slice, _, conflicted_by_entity, distinct_times, at_text, _ = _scope(
        target_fabric, target_entity_kind, at, context, scope='contemporaneous'
    )
    intent_set = frozenset(mapped)
    mapped_targets = {
        row.target_entity
        for e in origin.extent
        if (row := crosswalk._entities.get((e.kind, e.key))) is not None and row.grade == 'EXACT'
    }
    check_targets = mapped_targets | set(conflicted_by_entity.keys())
    if any(bool(intent_set & conflicted_by_entity.get(te, set())) for te in check_targets):
        return ConceptTransport(
            origin, tuple(sorted(intent_set)), None,
            'CONFLICTED', 'target evidence contains assertion/denial contradiction on mapped intent',
        )

    if at_text is None and len(distinct_times) > 1:
        realizing_slices = [
            ((subj, t_val), attrs)
            for (subj, t_val), attrs in rows_by_slice.items()
            if intent_set <= attrs
        ]
        extent = tuple(sorted({subj for (subj, _), _ in realizing_slices}, key=lambda e: (e.kind, e.key)))
        if not extent:
            return ConceptTransport(origin, tuple(sorted(intent_set)), None,
                                    'EXTINGUISHED', 'no target entity realizes mapped intent')
        common = tuple(sorted(set.intersection(*(set(attrs) for _, attrs in realizing_slices))))
    else:
        rows = {}
        for (subj, _), attrs in rows_by_slice.items():
            rows.setdefault(subj, set()).update(attrs)
        extent = tuple(sorted((e for e, attrs in rows.items() if intent_set <= attrs),
                              key=lambda e: (e.kind, e.key)))
        if not extent:
            return ConceptTransport(origin, tuple(sorted(intent_set)), None,
                                    'EXTINGUISHED', 'no target entity realizes mapped intent')
        common = tuple(sorted(set.intersection(*(rows[e] for e in extent))))
    target = Concept(common, extent, len(extent))
    mapped_origin = []
    missing_entities = []
    for e in origin.extent:
        row = crosswalk._entities.get((e.kind, e.key))
        if row is None or row.grade != 'EXACT':
            missing_entities.append((e.kind, e.key))
        else:
            mapped_origin.append(row.target_entity)
    if missing_entities:
        return ConceptTransport(origin, tuple(sorted(intent_set)), target,
                                'HELD_UNMAPPED_ENTITIES', canonical(missing_entities))
    if set(mapped_origin) == set(extent):
        return ConceptTransport(origin, tuple(sorted(intent_set)), target,
                                'TRANSPORTED', 'exact mapped extent')
    return ConceptTransport(origin, tuple(sorted(intent_set)), target,
                            'TRANSFORMED', 'mapped extent differs in target evidence')


def replace_regime_empty(cw):
    return Crosswalk(
        cw.name, cw.entity_map, cw.attribute_map, cw.temporal_map, cw.context_map,
        identity_temporal=cw.identity_temporal, identity_context_keys=cw.identity_context_keys,
        valid_times=cw.valid_times, valid_window=cw.valid_window, required_regime=(),
    )


@dataclass(frozen=True)
class OrthogonalSpaceProjection:
    structural_space_digest: str
    orientation_cloud_digest: str | None
    active_coordinate_sources: tuple[str, ...]
    alignment_grade: str
    spaces_kept_orthogonal: bool
    volition_or_assent_inferred: bool


def verify_orthogonal_space_separation(
    *,
    structural_coordinates: tuple[tuple[str, str, object], ...],
    orientation_cloud: tuple[tuple[str, object], ...] | None = None,
    alignment_grade: str = 'EXACT',
    requested_use_scope: str = 'BOUND_CONTEXT',
    bootstrap_from_person_orientation: bool = False,
    infer_volition_or_assent: bool = False,
) -> OrthogonalSpaceProjection:
    """Verify structural coordinate space remains algebraically independent of orientation clouds."""
    if type(bootstrap_from_person_orientation) is not bool or bootstrap_from_person_orientation:
        raise ValueError('person-orientation to structural-coordinate bootstrap is forbidden')
    if type(infer_volition_or_assent) is not bool or infer_volition_or_assent:
        raise ValueError('volition or assent inference from structural position is forbidden')
    if type(alignment_grade) is not str or alignment_grade in ('WORD_ONLY', 'LEXICAL_ONLY', ''):
        raise ValueError('word-only lexical crosswalk cannot align structural coordinates')
    if alignment_grade not in ('EXACT', 'NARROWER', 'BROADER'):
        raise ValueError('qualified alignment grade required')
    if type(requested_use_scope) is not str or requested_use_scope == 'BARE_CONTEXT' or requested_use_scope != 'BOUND_CONTEXT':
        raise ValueError('bound context use required; bare context or use widening rejected')
    if type(structural_coordinates) is not tuple or not structural_coordinates:
        raise ValueError('non-empty tuple of structural coordinates required')

    norm_coords = []
    sources = []
    structural_axes = set()
    for item in structural_coordinates:
        if type(item) is not tuple or len(item) != 3:
            raise ValueError('each structural coordinate must be (source_id, axis_name, value)')
        src_id, axis_name, val = item
        if type(src_id) is not str or not src_id.strip() or type(axis_name) is not str or not axis_name.strip():
            raise ValueError('coordinate source_id and axis_name must be non-empty strings')
        if type(val) is bool or val is None:
            raise ValueError('structural coordinate value cannot be bool or None')
        structural_axes.add(axis_name.strip().lower())
        norm_coords.append((src_id.strip(), axis_name.strip(), canonical(val)))
        if src_id.strip() not in sources:
            sources.append(src_id.strip())
    norm_coords.sort()
    struct_digest = digest(canonical(norm_coords))

    cloud_digest = None
    if orientation_cloud is not None:
        if type(orientation_cloud) is not tuple or not orientation_cloud:
            raise ValueError('orientation_cloud must be a non-empty tuple when provided')
        norm_cloud = []
        for entry in orientation_cloud:
            if type(entry) is not tuple or len(entry) != 2:
                raise ValueError('each orientation_cloud entry must be a (key, value) 2-tuple')
            k, v = entry
            if type(k) is not str or not k.strip():
                raise ValueError('orientation_cloud key must be a non-empty string')
            if type(v) is bool:
                raise ValueError('orientation_cloud value cannot be bool')
            if k.strip().lower() in structural_axes:
                raise ValueError(f'structural and orientation axes must be strictly disjoint: {k.strip()}')
            norm_cloud.append((k.strip(), canonical(v)))
        norm_cloud.sort()
        cloud_digest = digest(canonical(norm_cloud))

    return OrthogonalSpaceProjection(
        structural_space_digest=struct_digest,
        orientation_cloud_digest=cloud_digest,
        active_coordinate_sources=tuple(sorted(sources)),
        alignment_grade=alignment_grade,
        spaces_kept_orthogonal=True,
        volition_or_assent_inferred=False,
    )
