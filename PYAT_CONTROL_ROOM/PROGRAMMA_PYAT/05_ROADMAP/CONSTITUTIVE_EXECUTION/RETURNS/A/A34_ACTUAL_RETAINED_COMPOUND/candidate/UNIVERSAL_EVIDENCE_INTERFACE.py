"""Universal source-agnostic evidence interface, retention and inquiry primitives.

Source-native decoders map their own records into immutable observations here.
The core knows no fixed population, field, instrument, period or ontology.
All demonstration records are generated test premises, not original evidence.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from hashlib import sha256
from json import dumps, loads
from typing import Any, Iterable, Mapping

MODES = ('OBSERVED', 'DOCUMENTED', 'MEASURED', 'REPORTED', 'RULED', 'MODELED')
STATUSES = ('ASSERTED', 'DENIED', 'MISSING', 'UNKNOWN')
MISSING_SENTINEL = object()


def canonical(value: Any) -> str:
    try:
        return dumps(value, ensure_ascii=False, sort_keys=True,
                     separators=(',', ':'), allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise ValueError('canonical JSON-compatible evidence value required') from exc


@dataclass(frozen=True)
class CanonicalValue:
    """Explicit canonical JSON carrier for cross-layer values."""
    text: str

    def __post_init__(self):
        if type(self.text) is not str or canonical(loads(self.text)) != self.text:
            raise ValueError('canonical evidence JSON required')


def digest(value: Any) -> str:
    return sha256(canonical(value).encode('utf-8')).hexdigest()


def _text(value: Any) -> str:
    return value if type(value) is str else canonical(value)


def _nonempty(value: Any, message: str) -> str:
    if type(value) is not str or not value.strip():
        raise ValueError(message)
    return value


@dataclass(frozen=True)
class Entity:
    kind: str
    key: str

    def __post_init__(self):
        _nonempty(self.kind, 'entity kind required')
        _nonempty(self.key, 'entity key required')

    def data(self):
        return {'kind': self.kind, 'key': self.key}


@dataclass(frozen=True)
class Source:
    kind: str
    edition: str
    locator: str
    pin: str
    authority: str

    def __post_init__(self):
        for name in ('kind', 'edition', 'locator', 'pin', 'authority'):
            _nonempty(getattr(self, name), 'qualified source ' + name + ' required')

    def data(self):
        return {'kind': self.kind, 'edition': self.edition,
                'locator': self.locator, 'pin': self.pin,
                'authority': self.authority}


@dataclass(frozen=True)
class Observation:
    predicate: str
    subject: Entity
    value_json: str
    source: Source
    locator: str
    context: tuple = ()
    at: str | None = None
    unit: str = ''
    mode: str = 'OBSERVED'
    status: str = 'ASSERTED'

    def __post_init__(self):
        _nonempty(self.predicate, 'predicate required')
        if type(self.subject) is not Entity or type(self.source) is not Source:
            raise ValueError('typed entity and source required')
        _nonempty(self.locator, 'observation locator required')
        if self.mode not in MODES:
            raise ValueError('unknown evidence mode')
        if self.status not in STATUSES:
            raise ValueError('unknown evidence status')
        if type(self.unit) is not str:
            raise ValueError('unit must be text')
        if self.at is not None and (type(self.at) is not str or not self.at.strip()):
            raise ValueError('time coordinate must be nonempty text or None')
        try:
            value = loads(self.value_json)
        except Exception as exc:
            raise ValueError('observation value must be canonical JSON') from exc
        object.__setattr__(self, 'value_json', canonical(value))
        if type(self.context) is not tuple:
            raise ValueError('context must be an immutable tuple of named values')
        rows = []
        for pair in self.context:
            if type(pair) is not tuple or len(pair) != 2:
                raise ValueError('context entry must be a name/value pair')
            name, raw = pair
            _nonempty(name, 'context name required')
            try:
                parsed = loads(raw)
            except Exception as exc:
                raise ValueError('context value must be canonical JSON') from exc
            rows.append((name, canonical(parsed)))
        if len({name for name, _ in rows}) != len(rows):
            raise ValueError('duplicate context name')
        object.__setattr__(self, 'context', tuple(sorted(rows)))

    def data(self):
        return {'predicate': self.predicate, 'subject': self.subject.data(),
                'value': loads(self.value_json), 'source': self.source.data(),
                'locator': self.locator, 'context': [[k, loads(v)] for k, v in self.context],
                'at': self.at, 'unit': self.unit, 'mode': self.mode, 'status': self.status}

    def identity(self):
        return (self.predicate, self.subject.kind, self.subject.key, self.value_json,
                self.context, self.at or '', self.unit, self.mode, self.status,
                self.source.kind, self.source.edition, self.source.locator,
                self.source.pin, self.source.authority, self.locator)

    def value(self):
        return loads(self.value_json)

    def context_value(self, name):
        return dict(self.context).get(name)


def observe(predicate, subject, value, source, locator, *, context=None,
            at=None, unit='', mode='OBSERVED', status='ASSERTED'):
    if type(subject) is not Entity:
        raise ValueError('subject must be an Entity')
    if type(source) is not Source:
        raise ValueError('source must be a Source')
    if context is None:
        context = ()
    if isinstance(context, Mapping):
        context = tuple((str(k), canonical(v)) for k, v in context.items())
    elif type(context) is not tuple:
        context = tuple(context)
    return Observation(predicate, subject, canonical(value), source, locator,
                       context=context, at=_text(at) if at is not None else None,
                       unit=unit, mode=mode, status=status)


def _bundle_payload(adapter, source, observations):
    return {'adapter': adapter, 'source': source.data(),
            'observations': [o.data() for o in observations]}


@dataclass(frozen=True)
class Bundle:
    adapter: str
    source: Source
    observations: tuple = field(default=())
    id: str = field(init=False)

    def __post_init__(self):
        _nonempty(self.adapter, 'adapter name required')
        if type(self.source) is not Source:
            raise ValueError('typed source required')
        rows = tuple(self.observations)
        if not rows:
            raise ValueError('evidence bundle requires at least one observation')
        if any(type(o) is not Observation or o.source != self.source for o in rows):
            raise ValueError('bundle observations must share the declared source')
        rows = tuple(sorted(rows, key=lambda o: o.identity()))
        object.__setattr__(self, 'observations', rows)
        object.__setattr__(self, 'id', digest(_bundle_payload(self.adapter, self.source, rows)))

    def data(self):
        return _bundle_payload(self.adapter, self.source, self.observations)


@dataclass(frozen=True)
class ValueMap:
    predicate: str
    path: str
    mode: str = 'DOCUMENTED'
    unit: str = ''
    status: str = 'ASSERTED'
    missing: str = 'SKIP'
    context: tuple = ()

    def __post_init__(self):
        _nonempty(self.predicate, 'mapped predicate required')
        if type(self.path) is not str:
            raise ValueError('value path must be text')
        if self.mode not in MODES or self.status not in STATUSES:
            raise ValueError('unsupported evidence mode or status')
        if self.missing not in ('SKIP', 'MISSING', 'ERROR'):
            raise ValueError('unsupported missing-field policy')
        if type(self.context) is not tuple:
            raise ValueError('mapped context must be tuple')


@dataclass(frozen=True)
class RecordMapping:
    entity_kind: str
    entity_path: str
    values: tuple
    context: tuple = ()
    time_path: str | None = None
    locator_path: str | None = None

    def __post_init__(self):
        _nonempty(self.entity_kind, 'entity kind required')
        if type(self.entity_path) is not str or not self.entity_path:
            raise ValueError('entity path required')
        if type(self.values) is not tuple or not self.values:
            raise ValueError('at least one mapped value required')
        if any(type(v) is not ValueMap for v in self.values):
            raise ValueError('typed value mappings required')
        if type(self.context) is not tuple:
            raise ValueError('mapping context must be tuple')


def _read_path(record, path):
    if path == '':
        return record
    value = record
    for part in path.split('.'):
        if not isinstance(value, Mapping) or part not in value:
            return MISSING_SENTINEL
        value = value[part]
    return value


def map_records(records: Iterable[Mapping], mapping: RecordMapping, *,
                source: Source, adapter: str) -> Bundle:
    if type(mapping) is not RecordMapping or type(source) is not Source:
        raise ValueError('typed mapping and source required')
    out = []
    for index, record in enumerate(records):
        if not isinstance(record, Mapping):
            raise ValueError('record mapping requires object inputs')
        key = _read_path(record, mapping.entity_path)
        if key is MISSING_SENTINEL or key is None or key == '':
            raise ValueError('record lacks declared entity identity')
        subject = Entity(mapping.entity_kind, _text(key))
        if mapping.time_path is None:
            at = None
        else:
            raw_time = _read_path(record, mapping.time_path)
            at = None if raw_time is MISSING_SENTINEL or raw_time is None else _text(raw_time)
        base_context = {}
        for name, path in mapping.context:
            raw = _read_path(record, path)
            if raw is MISSING_SENTINEL:
                raise ValueError('declared context field missing from record')
            base_context[name] = canonical(raw)
        base_locator = (str(_read_path(record, mapping.locator_path))
                        if mapping.locator_path and _read_path(record, mapping.locator_path) is not MISSING_SENTINEL
                        else source.locator + '#record=' + str(index))
        for vm in mapping.values:
            raw = _read_path(record, vm.path)
            if raw is MISSING_SENTINEL:
                if vm.missing == 'SKIP':
                    continue
                if vm.missing == 'ERROR':
                    raise ValueError('required mapped field missing: ' + vm.path)
                value = None
                status = 'MISSING'
            else:
                value = raw
                status = vm.status
            context = dict(base_context)
            for name, context_path in vm.context:
                cval = _read_path(record, context_path)
                if cval is MISSING_SENTINEL:
                    raise ValueError('declared value context field missing: ' + context_path)
                if name in context:
                    raise ValueError('duplicate mapped context name: ' + name)
                context[name] = canonical(cval)
            out.append(Observation(vm.predicate, subject, canonical(value),
                                   source, base_locator, tuple(context.items()), at=at,
                                   unit=vm.unit, mode=vm.mode, status=status))
    return Bundle(adapter, source, tuple(out))


@dataclass(frozen=True)
class Conflict:
    predicate: str
    subject: Entity
    context: tuple
    at: str | None
    unit: str
    observations: tuple


@dataclass(frozen=True)
class OpenRelation:
    subject: Entity
    at: str | None
    context: tuple
    observed: tuple
    missing: tuple


@dataclass(frozen=True)
class ContrastCell:
    context_value: str
    value_json: str
    count: int


class EvidenceFabric:
    def __init__(self, history=(), active=(), revoked=()):
        hist = tuple(history)
        if any(type(b) is not Bundle for b in hist):
            raise ValueError('fabric history contains non-bundles')
        if len({b.id for b in hist}) != len(hist):
            raise ValueError('duplicate bundle identity in retained history')
        by_id = {b.id: b for b in hist}
        act = tuple(sorted(set(active)))
        if any(i not in by_id for i in act):
            raise ValueError('active bundle absent from retained history')
        rev = frozenset(revoked)
        if any(i not in by_id for i in rev):
            raise ValueError('revoked bundle absent from retained history')
        if set(act) & rev:
            raise ValueError('revoked bundle cannot remain active')
        self.history = hist
        self._by_id = by_id
        self.active = act
        self.revoked = rev

    @classmethod
    def empty(cls):
        return cls()

    @property
    def snapshot_digest(self):
        return digest({'history': [b.id for b in self.history],
                       'active': list(self.active), 'revoked': sorted(self.revoked)})

    def admit(self, bundle):
        if type(bundle) is not Bundle:
            raise ValueError('only bundles may be admitted')
        if bundle.id in self._by_id:
            if self._by_id[bundle.id] != bundle:
                raise ValueError('bundle identity collision')
            return self
        return EvidenceFabric(self.history + (bundle,), self.active + (bundle.id,), self.revoked)

    def supersede(self, old_id, bundle):
        if old_id not in self.active:
            raise ValueError('only an active bundle can be superseded')
        if type(bundle) is not Bundle or bundle.id in self._by_id:
            raise ValueError('new superseding bundle required')
        active = tuple(i for i in self.active if i != old_id) + (bundle.id,)
        return EvidenceFabric(self.history + (bundle,), active, self.revoked)

    def revoke(self, bundle_id):
        if bundle_id not in self.active:
            raise ValueError('only an active bundle can be revoked')
        active = tuple(i for i in self.active if i != bundle_id)
        return EvidenceFabric(self.history, active, self.revoked | {bundle_id})

    def observations(self):
        rows = [o for bid in self.active for o in self._by_id[bid].observations]
        return tuple(sorted(rows, key=lambda o: o.identity()))

    def query(self, *, subject=None, predicate=None, context=None, at=None,
              unit=None, mode=None, status=None):
        out = []
        for o in self.observations():
            if subject is not None and o.subject != subject:
                continue
            if predicate is not None and o.predicate != predicate:
                continue
            if at is not None and o.at != _text(at):
                continue
            if unit is not None and o.unit != unit:
                continue
            if mode is not None and o.mode != mode:
                continue
            if status is not None and o.status != status:
                continue
            if context:
                wanted = {k: canonical(v) for k, v in context.items()}
                have = dict(o.context)
                if any(have.get(k) != v for k, v in wanted.items()):
                    continue
            out.append(o)
        return tuple(out)

    def conflicts(self, functional_predicates):
        allowed = set(functional_predicates)
        groups = defaultdict(list)
        for o in self.query(status='ASSERTED'):
            if o.predicate not in allowed:
                continue
            key = (o.predicate, o.subject, o.context, o.at, o.unit)
            groups[key].append(o)
        out = []
        for (predicate, subject, context, at, unit), rows in sorted(groups.items(), key=lambda kv: str(kv[0])):
            if len({o.value_json for o in rows}) > 1:
                out.append(Conflict(predicate, subject, context, at, unit,
                                    tuple(sorted(rows, key=lambda o: o.identity()))))
        return tuple(out)

    def missing_links(self, predicates, *, entity_kind, context_keys=(), at_scope=True, limit=128):
        wanted = tuple(dict.fromkeys(predicates))
        if not wanted or type(entity_kind) is not str or not entity_kind:
            raise ValueError('declared relation set and entity kind required')
        keys = tuple(context_keys)
        observed = defaultdict(set)
        slot_context = {}
        for o in self.query(status='ASSERTED'):
            if o.subject.kind != entity_kind or o.predicate not in wanted:
                continue
            ctx = dict(o.context)
            if any(k not in ctx for k in keys):
                continue
            context = tuple((k, ctx[k]) for k in sorted(keys))
            slot = (o.subject, o.at if at_scope else None, context)
            observed[slot].add(o.predicate)
            slot_context[slot] = context
        rows = []
        for slot, seen in sorted(observed.items(), key=lambda kv: (kv[0][0].kind, kv[0][0].key, kv[0][1] or '', kv[0][2])):
            missing = tuple(p for p in wanted if p not in seen)
            if missing:
                subject, at, context = slot
                rows.append(OpenRelation(subject, at, context,
                                         tuple(p for p in wanted if p in seen), missing))
                if len(rows) >= limit:
                    break
        return tuple(rows)

    def contrast(self, predicate, *, context_key):
        if type(context_key) is not str or not context_key:
            raise ValueError('context key required')
        counts = Counter()
        for o in self.query(predicate=predicate, status='ASSERTED'):
            ctx = o.context_value(context_key)
            if ctx is None:
                continue
            counts[(ctx, o.value_json)] += 1
        return tuple(ContrastCell(ctx, value, count)
                     for (ctx, value), count in sorted(counts.items()))

    def export_graph(self):
        bundles = []
        for bid in self.active:
            b = self._by_id[bid]
            bundles.append({'id': b.id, 'adapter': b.adapter, 'source': b.source.data(),
                            'observations': [o.data() for o in b.observations]})
        return {'schema': 'UNIVERSAL_EVIDENCE_GRAPH@1',
                'snapshot_digest': self.snapshot_digest,
                'history_ids': [b.id for b in self.history],
                'revoked_ids': sorted(self.revoked),
                'bundles': bundles}
