"""Universal concept formation and transformation over retained observations.

A formal concept is an exact pair of observed-intent attributes and the
entities sharing them. Entity kinds, attributes, values and contexts are data;
missing attributes are not treated as negative facts. No fixed ontology.
"""
from collections import defaultdict, deque
from dataclasses import dataclass, field
from UNIVERSAL_EVIDENCE_INTERFACE import Entity, EvidenceFabric, canonical, digest


@dataclass(frozen=True)
class Concept:
    intent: tuple
    extent: tuple
    support: int
    id: str = field(init=False)

    def __post_init__(self):
        if type(self.intent) is not tuple:
            raise ValueError('concept intent must be tuple')
        rows = tuple(sorted(set(self.intent)))
        if any(type(a) is not tuple or len(a) != 2 or type(a[0]) is not str
               or not a[0] or type(a[1]) is not str for a in rows):
            raise ValueError('concept attributes must be (name, canonical value) pairs')
        if type(self.extent) is not tuple or any(type(e) is not Entity for e in self.extent):
            raise ValueError('concept extent must be Entity tuple')
        extent = tuple(sorted(set(self.extent), key=lambda e: (e.kind, e.key)))
        if len(extent) != self.support:
            raise ValueError('support must equal distinct extent size')
        object.__setattr__(self, 'intent', rows)
        object.__setattr__(self, 'extent', extent)
        object.__setattr__(self, 'id', digest({'intent': rows,
                                               'extent': [e.data() for e in extent]}))


@dataclass(frozen=True)
class ConceptLattice:
    entity_kind: str
    at: str | None
    context_filter: tuple
    snapshot_digest: str
    attributes: tuple
    concepts: tuple
    complete: bool
    reason: str


@dataclass(frozen=True)
class ConceptTrace:
    origin: Concept
    current: Concept | None
    status: str
    extent_gained: tuple
    extent_lost: tuple
    intent_gained: tuple
    intent_lost: tuple


def _scope(fabric, entity_kind, at, context):
    at_text = None if at is None else (at if type(at) is str else canonical(at))
    wanted = {k: canonical(v) for k, v in (context or {}).items()}
    rows = defaultdict(set)
    for o in fabric.query(status='ASSERTED'):
        if o.subject.kind != entity_kind:
            continue
        if at_text is not None and o.at != at_text:
            continue
        if wanted and any(dict(o.context).get(k) != v for k, v in wanted.items()):
            continue
        rows[o.subject].add((o.predicate, o.value_json))
    return {e: frozenset(a) for e, a in rows.items()}, at_text


def induce_concepts(fabric, entity_kind, *, at=None, context=None,
                    max_attributes=128, max_concepts=256):
    if type(fabric) is not EvidenceFabric:
        raise ValueError('EvidenceFabric required')
    if type(entity_kind) is not str or not entity_kind:
        raise ValueError('entity kind required')
    if type(max_attributes) is not int or not 1 <= max_attributes <= 256:
        raise ValueError('max_attributes must be 1..256')
    if type(max_concepts) is not int or not 1 <= max_concepts <= 4096:
        raise ValueError('max_concepts must be 1..4096')
    attrs_by_entity, at_text = _scope(fabric, entity_kind, at, context)
    universe = tuple(sorted(attrs_by_entity, key=lambda e: (e.kind, e.key)))
    attributes = tuple(sorted({a for attrs in attrs_by_entity.values() for a in attrs}))
    if len(attributes) > max_attributes:
        raise ValueError('attribute boundary exceeded; no unsearched closure claimed')
    if not universe:
        return ConceptLattice(entity_kind, at_text,
                              tuple(sorted((str(k), canonical(v)) for k, v in (context or {}).items())),
                              fabric.snapshot_digest, (), (), True, 'EMPTY_SCOPE')

    def close(seed):
        extent = tuple(e for e in universe if seed <= attrs_by_entity[e])
        if not extent:
            return None
        intent = frozenset.intersection(*(attrs_by_entity[e] for e in extent))
        return extent, intent

    start = close(frozenset())
    if start is None:
        return ConceptLattice(entity_kind, at_text,
                              tuple(sorted((str(k), canonical(v)) for k, v in (context or {}).items())),
                              fabric.snapshot_digest, attributes, (), True, 'NO_OBSERVED_ENTITY')
    queue = deque([start[1]])
    seen = {start[1]}
    concepts = [Concept(tuple(sorted(start[1])), start[0], len(start[0]))]
    complete = True
    reason = 'CLOSED'
    steps = 0
    while queue:
        intent = queue.popleft()
        for attr in attributes:
            if attr in intent:
                continue
            steps += 1
            if len(concepts) >= max_concepts or steps > max_concepts * len(attributes) * 4:
                complete = False
                reason = 'BOUNDED_SEARCH_LIMIT'
                break
            result = close(intent | {attr})
            if result is None:
                continue
            extent, new_intent = result
            if new_intent in seen:
                continue
            seen.add(new_intent)
            concepts.append(Concept(tuple(sorted(new_intent)), extent, len(extent)))
            queue.append(new_intent)
        if not complete:
            break
    concepts.sort(key=lambda c: (-c.support, len(c.intent), c.id))
    context_filter = tuple(sorted((str(k), canonical(v)) for k, v in (context or {}).items()))
    return ConceptLattice(entity_kind, at_text, context_filter, fabric.snapshot_digest,
                          attributes, tuple(concepts), complete, reason)


def trace_concept(origin, new_fabric, entity_kind, *, at=None, context=None):
    if type(origin) is not Concept or type(new_fabric) is not EvidenceFabric:
        raise ValueError('concept and EvidenceFabric required')
    attrs_by_entity, _ = _scope(new_fabric, entity_kind, at, context)
    universe = tuple(sorted(attrs_by_entity, key=lambda e: (e.kind, e.key)))
    old_extent = set(origin.extent)
    seed = frozenset(origin.intent)
    extent = tuple(e for e in universe if seed <= attrs_by_entity[e])
    if not extent:
        return ConceptTrace(origin, None, 'EXTINGUISHED', (), tuple(origin.extent), (), origin.intent)
    new_intent = tuple(sorted(frozenset.intersection(*(attrs_by_entity[e] for e in extent))))
    current = Concept(new_intent, extent, len(extent))
    old_intent = set(origin.intent)
    new_intent_set = set(new_intent)
    new_extent = set(extent)
    gained = tuple(sorted(new_extent - old_extent, key=lambda e: (e.kind, e.key)))
    lost = tuple(sorted(old_extent - new_extent, key=lambda e: (e.kind, e.key)))
    intent_gained = tuple(sorted(new_intent_set - old_intent))
    intent_lost = tuple(sorted(old_intent - new_intent_set))
    if new_extent == old_extent and new_intent_set == old_intent:
        status = 'STABLE'
    elif new_extent == old_extent and new_intent_set > old_intent:
        status = 'INTENT_REFINED'
    elif new_extent == old_extent and new_intent_set < old_intent:
        status = 'INTENT_GENERALIZED'
    elif new_intent_set == old_intent and new_extent > old_extent:
        status = 'EXTENT_EXPANDED'
    elif new_intent_set == old_intent and new_extent < old_extent:
        status = 'EXTENT_CONTRACTED'
    elif new_extent.isdisjoint(old_extent):
        status = 'DISJOINT'
    elif new_intent_set > old_intent and new_extent <= old_extent:
        status = 'REFINED'
    elif new_intent_set < old_intent and new_extent >= old_extent:
        status = 'GENERALIZED'
    else:
        status = 'TRANSFORMED'
    return ConceptTrace(origin, current, status, gained, lost, intent_gained, intent_lost)
