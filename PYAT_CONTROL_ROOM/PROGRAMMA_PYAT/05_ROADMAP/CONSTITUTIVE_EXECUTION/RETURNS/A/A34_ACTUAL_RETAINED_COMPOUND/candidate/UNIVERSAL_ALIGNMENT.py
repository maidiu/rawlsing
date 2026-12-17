"""Universal cross-context alignment: entity, attribute, context and time maps.

Correspondences are explicit premises, never inferred identity or pooled
denominators. Only declared EXACT translations are admitted into an aligned
EvidenceFabric; all other observations are retained in a held audit with
reason codes. Source provenance remains attached. Generated architecture only.
"""
from dataclasses import dataclass, field
from UNIVERSAL_EVIDENCE_INTERFACE import (
    Entity, Source, Observation, Bundle, EvidenceFabric, canonical, digest,
)
from UNIVERSAL_CONCEPT_FORMATION import Concept


_GRADES = ('EXACT', 'NARROWER', 'BROADER', 'CONTEXTUAL', 'UNKNOWN')


def _val(value):
    return canonical(value) if not (type(value) is str and value.startswith('"')) else value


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
        object.__setattr__(self, '_entities', e)
        object.__setattr__(self, '_attributes', a)
        object.__setattr__(self, '_temporal', t)
        object.__setattr__(self, '_contexts', c)
        object.__setattr__(self, 'id', digest({
            'name': self.name, 'entity_map': [x.data() for x in self.entity_map],
            'attribute_map': [x.data() for x in self.attribute_map],
            'temporal_map': [x.data() for x in self.temporal_map],
            'context_map': [x.data() for x in self.context_map]}))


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
    target_at = o.at
    if o.at is not None and o.at in cw._temporal:
        tr = cw._temporal[o.at]
        if tr.relation != 'EXACT':
            reasons.append('TEMPORAL_NOT_EXACT')
        else:
            target_at = tr.target_at
    if reasons:
        held.append(HeldObservation(o, tuple(sorted(set(reasons)))))
        return None
    context = []
    used_context_rows = set()
    for key, value in o.context:
        tr = cw._contexts.get((key, value))
        if tr is None:
            context.append((key, value))
            continue
        if tr.grade != 'EXACT':
            reasons.append('CONTEXT_NOT_EXACT')
            break
        used_context_rows.add((key, value, tr.target_key, tr.target_value))
        context.append((tr.target_key, tr.target_value))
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
    at_text = None if at is None else (at if type(at) is str else canonical(at))
    wanted = {k: canonical(v) for k, v in (context or {}).items()}
    rows = {}
    for o in target_fabric.query(status='ASSERTED'):
        if o.subject.kind != target_entity_kind:
            continue
        if at_text is not None and o.at != at_text:
            continue
        if wanted and any(dict(o.context).get(k) != v for k, v in wanted.items()):
            continue
        rows.setdefault(o.subject, set()).add((o.predicate, o.value_json))
    intent_set = set(mapped)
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
