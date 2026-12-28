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
        if not self.source_at or not self.target_at:
            raise ValueError('source and target time required')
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
        id_t = tuple(sorted({str(x) for x in self.identity_temporal}))
        id_c = tuple(sorted({str(x) for x in self.identity_context_keys}))
        if any(not x for x in id_t) or any(not x for x in id_c):
            raise ValueError('identity temporal and context keys must be nonempty strings')
        object.__setattr__(self, 'identity_temporal', id_t)
        object.__setattr__(self, 'identity_context_keys', id_c)
        object.__setattr__(self, '_entities', e)
        object.__setattr__(self, '_attributes', a)
        object.__setattr__(self, '_temporal', t)
        object.__setattr__(self, '_contexts', c)
        object.__setattr__(self, '_id_temporal_set', frozenset(id_t))
        object.__setattr__(self, '_id_context_set', frozenset(id_c))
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


def translate_concept(origin, crosswalk, target_fabric, target_entity_kind, *,
                      at=None, context=None):
    if type(origin) is not Concept or type(crosswalk) is not Crosswalk or type(target_fabric) is not EvidenceFabric:
        raise ValueError('Concept, Crosswalk and EvidenceFabric required')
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
