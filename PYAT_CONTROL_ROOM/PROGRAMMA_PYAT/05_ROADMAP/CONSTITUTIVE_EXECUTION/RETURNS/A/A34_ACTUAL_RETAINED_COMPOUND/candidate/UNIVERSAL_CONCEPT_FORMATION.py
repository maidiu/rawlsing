"""Universal concept formation and transformation over retained observations.

A formal concept is an exact pair of observed-intent attributes and the
entities sharing them. Entity kinds, attributes, values and contexts are data;
missing attributes are not treated as negative facts. No fixed ontology.
"""
from collections import defaultdict, deque
from dataclasses import dataclass, field
from UNIVERSAL_EVIDENCE_INTERFACE import Entity, EvidenceFabric, canonical, digest


_SCOPES = ('contemporaneous', 'ever')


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


def _normalize_scope(scope):
    if scope is None:
        return 'contemporaneous'
    if type(scope) is not str or scope not in _SCOPES:
        raise ValueError('scope must be contemporaneous or ever')
    return scope


def _scope(fabric, entity_kind, at, context, scope='contemporaneous'):
    mode = _normalize_scope(scope)
    at_text = None if at is None else (at if type(at) is str else canonical(at))
    wanted = {k: canonical(v) for k, v in (context or {}).items()}
    asserted_by_slice = defaultdict(set)
    denied_by_slice = defaultdict(set)
    denied_timeless_by_entity = defaultdict(set)
    denied_by_entity = defaultdict(set)
    distinct_times = set()

    for o in fabric.observations():
        if o.subject.kind != entity_kind:
            continue
        if at_text is not None and o.at != at_text:
            continue
        if wanted and any(dict(o.context).get(k) != v for k, v in wanted.items()):
            continue
        pair = (o.predicate, o.value_json)
        slice_time = None if mode == 'ever' else o.at
        if o.status == 'DENIED':
            denied_by_entity[o.subject].add(pair)
            if slice_time is None:
                denied_timeless_by_entity[o.subject].add(pair)
            else:
                denied_by_slice[(o.subject, slice_time)].add(pair)
        elif o.status == 'ASSERTED':
            if slice_time is not None:
                distinct_times.add(slice_time)
            asserted_by_slice[(o.subject, slice_time)].add(pair)

    rows_by_slice = {}
    conflicted_by_entity = defaultdict(set)
    for (subj, slice_time), attrs in asserted_by_slice.items():
        if mode == 'ever' or slice_time is None:
            applicable_denials = set(denied_by_entity.get(subj, set()))
        else:
            applicable_denials = (
                denied_timeless_by_entity.get(subj, set())
                | denied_by_slice.get((subj, slice_time), set())
            )
        conflicts = attrs & applicable_denials
        if conflicts:
            conflicted_by_entity[subj].update(conflicts)
        clean = frozenset(attrs - conflicts)
        if clean:
            rows_by_slice[(subj, slice_time)] = clean

    return rows_by_slice, denied_by_entity, conflicted_by_entity, distinct_times, at_text, mode


def induce_concepts(fabric, entity_kind, *, at=None, context=None,
                    max_attributes=128, max_concepts=256, scope=None):
    if type(fabric) is not EvidenceFabric:
        raise ValueError('EvidenceFabric required')
    if type(entity_kind) is not str or not entity_kind:
        raise ValueError('entity kind required')
    if type(max_attributes) is not int or not 1 <= max_attributes <= 256:
        raise ValueError('max_attributes must be 1..256')
    if type(max_concepts) is not int or not 1 <= max_concepts <= 4096:
        raise ValueError('max_concepts must be 1..4096')

    rows_by_slice, _, _, distinct_times, at_text, mode = _scope(
        fabric, entity_kind, at, context, scope=scope
    )
    context_filter = tuple(sorted((str(k), canonical(v)) for k, v in (context or {}).items()))

    # When contemporaneous scope spans multiple distinct timestamps without at=...,
    # close within each timestamp separately so non-contemporaneous attributes
    # from different epochs never silently fuse into one false simultaneous intent.
    multi_epoch_unpinned = (at_text is None and mode == 'contemporaneous' and len(distinct_times) > 1)

    all_entities = tuple(sorted({subj for (subj, _) in rows_by_slice}, key=lambda e: (e.kind, e.key)))
    attributes = tuple(sorted({a for attrs in rows_by_slice.values() for a in attrs}))
    if len(attributes) > max_attributes:
        raise ValueError('attribute boundary exceeded; no unsearched closure claimed')
    if not all_entities:
        return ConceptLattice(entity_kind, at_text, context_filter,
                              fabric.snapshot_digest, (), (), True, 'EMPTY_SCOPE')

    if not multi_epoch_unpinned:
        attrs_by_entity = defaultdict(set)
        for (subj, _), attrs in rows_by_slice.items():
            attrs_by_entity[subj].update(attrs)
        attrs_by_entity = {e: frozenset(v) for e, v in attrs_by_entity.items()}
        slices_to_close = [(all_entities, attrs_by_entity)]
    else:
        by_time = defaultdict(dict)
        for (subj, t_val), attrs in rows_by_slice.items():
            prev = by_time[t_val].get(subj, frozenset())
            by_time[t_val][subj] = prev | attrs
        slices_to_close = [
            (tuple(sorted(m, key=lambda e: (e.kind, e.key))), m)
            for _, m in sorted(by_time.items(), key=lambda kv: '' if kv[0] is None else str(kv[0]))
        ]

    concepts_by_id = {}
    complete = True
    reason = 'CLOSED' if mode == 'contemporaneous' else 'CLOSED_EVER_SCOPE'
    steps = 0

    for universe, attrs_by_entity in slices_to_close:
        slice_attrs = tuple(sorted({a for attrs in attrs_by_entity.values() for a in attrs}))

        def close(seed, _u=universe, _m=attrs_by_entity):
            extent = tuple(e for e in _u if seed <= _m[e])
            if not extent:
                return None
            intent = frozenset.intersection(*(_m[e] for e in extent))
            return extent, intent

        start = close(frozenset())
        if start is None:
            continue
        queue = deque([start[1]])
        seen = {start[1]}
        c0 = Concept(tuple(sorted(start[1])), start[0], len(start[0]))
        concepts_by_id.setdefault(c0.id, c0)

        while queue:
            intent = queue.popleft()
            for attr in slice_attrs:
                if attr in intent:
                    continue
                steps += 1
                if len(concepts_by_id) >= max_concepts or steps > max_concepts * max(1, len(attributes)) * 4:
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
                cn = Concept(tuple(sorted(new_intent)), extent, len(extent))
                concepts_by_id.setdefault(cn.id, cn)
                queue.append(new_intent)
            if not complete:
                break
        if not complete:
            break

    concepts = list(concepts_by_id.values())
    concepts.sort(key=lambda c: (-c.support, len(c.intent), c.id))
    return ConceptLattice(entity_kind, at_text, context_filter, fabric.snapshot_digest,
                          attributes, tuple(concepts), complete, reason)


def trace_concept(origin, new_fabric, entity_kind, *, at=None, context=None, scope=None):
    if type(origin) is not Concept or type(new_fabric) is not EvidenceFabric:
        raise ValueError('concept and EvidenceFabric required')
    rows_by_slice, denied_by_entity, conflicted_by_entity, distinct_times, at_text, mode = _scope(
        new_fabric, entity_kind, at, context, scope=scope
    )
    old_extent = set(origin.extent)
    seed = frozenset(origin.intent)

    # Direct contemporaneous (or ever-scoped) assertion/denial conflict on origin intent attributes
    has_conflict = any(bool(seed & conflicted_by_entity.get(e, set())) for e in old_extent)

    if at_text is None and mode == 'contemporaneous' and len(distinct_times) > 1:
        realizing_slices = [
            ((subj, t_val), attrs)
            for (subj, t_val), attrs in rows_by_slice.items()
            if seed <= attrs
        ]
        extent = tuple(sorted({subj for (subj, _), _ in realizing_slices}, key=lambda e: (e.kind, e.key)))
        if not extent:
            status = 'CONFLICTED' if has_conflict else 'EXTINGUISHED'
            return ConceptTrace(origin, None, status, (), tuple(origin.extent), (), origin.intent)
        new_intent = tuple(sorted(set.intersection(*(set(attrs) for _, attrs in realizing_slices))))
    else:
        attrs_by_entity = defaultdict(set)
        for (subj, _), attrs in rows_by_slice.items():
            attrs_by_entity[subj].update(attrs)
        universe = tuple(sorted(attrs_by_entity, key=lambda e: (e.kind, e.key)))
        extent = tuple(e for e in universe if seed <= attrs_by_entity[e])
        if not extent:
            status = 'CONFLICTED' if has_conflict else 'EXTINGUISHED'
            return ConceptTrace(origin, None, status, (), tuple(origin.extent), (), origin.intent)
        new_intent = tuple(sorted(set.intersection(*(set(attrs_by_entity[e]) for e in extent))))
    current = Concept(new_intent, extent, len(extent))
    old_intent = set(origin.intent)
    new_intent_set = set(new_intent)
    new_extent = set(extent)
    gained = tuple(sorted(new_extent - old_extent, key=lambda e: (e.kind, e.key)))
    lost = tuple(sorted(old_extent - new_extent, key=lambda e: (e.kind, e.key)))
    intent_gained = tuple(sorted(new_intent_set - old_intent))
    intent_lost = tuple(sorted(old_intent - new_intent_set))

    if has_conflict:
        status = 'CONFLICTED'
    elif new_extent == old_extent and new_intent_set == old_intent:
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



_LIFECYCLE_ACTIONS = ('CREATE', 'SPLIT', 'REVISE', 'NEGATE', 'RETIRE')


@dataclass(frozen=True)
class ConceptLifecycleDecision:
    action: str
    origin_concept_id: str | None
    resulting_concepts: tuple
    retired_concept_ids: tuple
    trace_status: str
    snapshot_digest: str
    dependent_claim_ids_invalidated: tuple
    id: str = field(init=False)

    def __post_init__(self):
        if self.action not in _LIFECYCLE_ACTIONS:
            raise ValueError('unsupported concept lifecycle action')
        if self.origin_concept_id is not None and (type(self.origin_concept_id) is not str or not self.origin_concept_id):
            raise ValueError('origin_concept_id must be non-empty str or None')
        if type(self.resulting_concepts) is not tuple or any(type(c) is not Concept for c in self.resulting_concepts):
            raise ValueError('resulting_concepts must be Concept tuple')
        if type(self.retired_concept_ids) is not tuple or any(type(x) is not str or not x for x in self.retired_concept_ids):
            raise ValueError('retired_concept_ids must be str tuple')
        if type(self.dependent_claim_ids_invalidated) is not tuple or any(type(x) is not str or not x for x in self.dependent_claim_ids_invalidated):
            raise ValueError('dependent_claim_ids_invalidated must be str tuple')
        object.__setattr__(self, 'id', digest({
            'action': self.action,
            'origin': self.origin_concept_id,
            'resulting': [c.id for c in self.resulting_concepts],
            'retired': list(self.retired_concept_ids),
            'trace_status': self.trace_status,
            'snapshot': self.snapshot_digest,
            'invalidated': list(self.dependent_claim_ids_invalidated),
        }))


def evaluate_concept_lifecycle_transition(
    origin: Concept | None,
    new_fabric: EvidenceFabric,
    entity_kind: str,
    *,
    requested_action: str | None = None,
    candidate_intent: tuple = (),
    dependent_claim_ids: tuple = (),
    at: str | None = None,
    context: tuple = (),
    scope: str = 'contemporaneous',
) -> ConceptLifecycleDecision:
    """Derive an evidence-bound formal concept lifecycle transition (CREATE, SPLIT,
    REVISE, NEGATE, or RETIRE) over an EvidenceFabric without preset ontology privileges.
    """
    if origin is not None and type(origin) is not Concept:
        raise ValueError('origin must be Concept or None')
    if type(new_fabric) is not EvidenceFabric:
        raise ValueError('EvidenceFabric required')
    if requested_action is not None and requested_action not in _LIFECYCLE_ACTIONS:
        raise ValueError('invalid requested_action')
    if (
        type(dependent_claim_ids) is not tuple
        or any(type(c) is not str or not c or c != c.strip() for c in dependent_claim_ids)
        or len(set(dependent_claim_ids)) != len(dependent_claim_ids)
    ):
        raise ValueError('dependent_claim_ids must be tuple of distinct non-empty unpadded str')

    lattice = induce_concepts(new_fabric, entity_kind, at=at, context=context, scope=scope)
    non_empty = tuple(c for c in lattice.concepts if c.intent and c.support > 0)

    if origin is None:
        if requested_action is not None and requested_action not in ('CREATE', 'NEGATE'):
            raise ValueError('origin=None only supports CREATE or NEGATE')
        if not candidate_intent:
            raise ValueError('CREATE transition requires non-empty candidate_intent when origin is None')
        want = tuple(sorted(set(candidate_intent)))
        matches = tuple(c for c in non_empty if want and set(want).issubset(set(c.intent)))
        if not matches:
            return ConceptLifecycleDecision(
                action='NEGATE',
                origin_concept_id=None,
                resulting_concepts=(),
                retired_concept_ids=(),
                trace_status='UNINSTANTIATED',
                snapshot_digest=lattice.snapshot_digest,
                dependent_claim_ids_invalidated=dependent_claim_ids,
            )
        best = sorted(matches, key=lambda c: (len(c.intent), -c.support, c.id))[0]
        return ConceptLifecycleDecision(
            action='CREATE',
            origin_concept_id=None,
            resulting_concepts=(best,),
            retired_concept_ids=(),
            trace_status='CREATED',
            snapshot_digest=lattice.snapshot_digest,
            dependent_claim_ids_invalidated=(),
        )

    if requested_action == 'CREATE':
        raise ValueError("requested_action='CREATE' requires origin=None")

    tr = trace_concept(origin, new_fabric, entity_kind, at=at, context=context, scope=scope)
    old_intent = set(origin.intent)
    old_extent = set(origin.extent)

    if tr.current is None or tr.status == 'DISJOINT':
        if requested_action in ('SPLIT', 'REVISE'):
            raise ValueError(f"requested_action={requested_action!r} cannot be satisfied on disjoint/extinct concept")
        act = 'NEGATE' if requested_action == 'NEGATE' else 'RETIRE'
        return ConceptLifecycleDecision(
            action=act,
            origin_concept_id=origin.id,
            resulting_concepts=(),
            retired_concept_ids=(origin.id,),
            trace_status=tr.status,
            snapshot_digest=lattice.snapshot_digest,
            dependent_claim_ids_invalidated=dependent_claim_ids,
        )

    if requested_action in ('NEGATE', 'RETIRE'):
        raise ValueError(f"requested_action={requested_action!r} contradicted by surviving concept support")

    # Check if counterevidence partitioned the original extent into >=2 finer sub-concepts (SPLIT)
    refined_children = tuple(
        c for c in non_empty
        if old_intent < set(c.intent) and 0 < len(set(c.extent) & old_extent) < len(old_extent)
    )
    if requested_action == 'SPLIT' and len(refined_children) < 2:
        raise ValueError("requested_action='SPLIT' requires >=2 counterevidence-partitioned sub-concepts")
    if len(refined_children) >= 2:
        chosen = tuple(sorted(refined_children, key=lambda c: (-c.support, c.id))[:4])
        return ConceptLifecycleDecision(
            action='SPLIT',
            origin_concept_id=origin.id,
            resulting_concepts=chosen,
            retired_concept_ids=(origin.id,),
            trace_status='SPLIT_BY_COUNTEREXAMPLE',
            snapshot_digest=lattice.snapshot_digest,
            dependent_claim_ids_invalidated=dependent_claim_ids,
        )

    return ConceptLifecycleDecision(
        action='REVISE',
        origin_concept_id=origin.id,
        resulting_concepts=(tr.current,),
        retired_concept_ids=() if tr.current.id == origin.id else (origin.id,),
        trace_status=tr.status,
        snapshot_digest=lattice.snapshot_digest,
        dependent_claim_ids_invalidated=() if tr.status == 'IDENTICAL' else dependent_claim_ids,
    )
