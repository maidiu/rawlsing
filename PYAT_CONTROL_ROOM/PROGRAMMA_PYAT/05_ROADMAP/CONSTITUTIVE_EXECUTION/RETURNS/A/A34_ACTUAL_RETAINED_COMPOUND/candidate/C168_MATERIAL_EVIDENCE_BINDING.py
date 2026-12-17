"""Source-agnostic, explicitly qualified material observation projection.

No identity join, inferred source authority, or automatic observation admission.
C117 remains the material observation/evaluation owner.
"""
from dataclasses import dataclass, asdict
from fractions import Fraction
from json import loads
from math import ceil, floor
import UNIVERSAL_EVIDENCE_INTERFACE as u
from C117_COMPOUND_FORMATION_INQUIRY import MaterialObservation

BINARY = frozenset(('occurrence', 'relation_exercised', 'need_attained'))
KINDS = BINARY | {'closing_stock', 'lifetime_burden'}
DIRECT = frozenset(('OBSERVED', 'DOCUMENTED', 'MEASURED'))


@dataclass(frozen=True)
class Target:
    parent_id: str
    field_scope: tuple
    kind: str
    key: str
    unit: str
    warrant: str


@dataclass(frozen=True)
class Binding:
    target: Target
    bundle_id: str
    observation_id: str
    source: u.Source
    source_unit: str
    scale: tuple  # positive rational numerator, denominator
    warrant: str


@dataclass(frozen=True)
class Plan:
    snapshot: str
    parent_id: str
    field_scope: tuple
    bindings: tuple


@dataclass(frozen=True)
class Row:
    binding: Binding
    state: str
    observation: MaterialObservation | None = None


def _text(x):
    return type(x) is str and bool(x.strip())


def _ratio(x):
    if (type(x) is not tuple or len(x) != 2 or
            any(type(n) is not int or n <= 0 or n.bit_length() > 256 for n in x)):
        raise ValueError('invalid scale')
    return Fraction(*x)


def _number(x):
    if type(x) not in (int, Fraction):
        raise ValueError('not an exact number')
    v = Fraction(x)
    if max(v.numerator.bit_length(), v.denominator.bit_length()) > 4096:
        raise ValueError('number budget')
    return v


def _bounds(o, b):
    if len(o.value_json) > 2048:
        raise ValueError('value budget')
    v = loads(o.value_json, parse_float=Fraction)
    scale = _ratio(b.scale)
    if b.target.kind in BINARY:
        if b.source_unit != b.target.unit or scale != 1:
            raise ValueError('binary conversion')
        if type(v) is bool:
            v = int(v)
    if type(v) is list and len(v) == 2:
        lo, hi = map(_number, v)
    else:
        lo = hi = _number(v)
    if lo > hi or lo < 0 or (b.target.kind in BINARY and hi > 1):
        raise ValueError('outside model domain')
    lo, hi = ceil(lo * scale), floor(hi * scale)
    if lo > hi:
        raise ValueError('no integer support')
    return lo, hi


def project(fabric, plan, *, admitted):
    """Return every binding's disposition; derived records remain unadmitted.

    The independent admitted tuple must include exact source, bundle,
    observation, mapping, target and plan. No cross-source entity aliasing.
    """
    if (type(fabric) is not u.EvidenceFabric or type(plan) is not Plan or
            type(admitted) is not tuple or plan not in admitted or
            plan.snapshot != fabric.snapshot_digest or
            not _text(plan.parent_id) or type(plan.field_scope) is not tuple or
            not plan.field_scope or type(plan.bindings) is not tuple or
            len(plan.bindings) > 128 or any(type(b) is not Binding for b in plan.bindings)):
        raise ValueError('unadmitted or stale projection plan')
    if len(set(plan.bindings)) != len(plan.bindings):
        raise ValueError('duplicate binding')
    rows = []
    for b in plan.bindings:
        t = b.target
        def hold(state):
            rows.append(Row(b, state))
        if (type(t) is not Target or b not in admitted or t not in admitted or
                t.parent_id != plan.parent_id or t.field_scope != plan.field_scope or
                t.kind not in KINDS or not all(map(_text, (t.key, t.unit, t.warrant,
                    b.warrant, b.source_unit, b.bundle_id, b.observation_id))) or
                type(b.source) is not u.Source or b.source not in admitted):
            hold('HELD_CORRESPONDENCE'); continue
        matches = [x for x in fabric.history if x.id == b.bundle_id]
        if len(matches) != 1 or b.bundle_id not in fabric.active or b.bundle_id in fabric.revoked:
            hold('HELD_INACTIVE_OR_AMBIGUOUS_BUNDLE'); continue
        bundle = matches[0]
        if (bundle not in admitted or bundle.source != b.source or
                u.digest(bundle.data()) != bundle.id):
            hold('HELD_BUNDLE_AUTHORITY'); continue
        matches = [o for o in bundle.observations if u.digest(o.data()) == b.observation_id]
        if len(matches) != 1 or matches[0] not in admitted:
            hold('HELD_OBSERVATION_AUTHORITY'); continue
        o = matches[0]
        if o.source != b.source or o.unit != b.source_unit:
            hold('HELD_SOURCE_OR_UNIT'); continue
        if o.mode not in DIRECT or o.status != 'ASSERTED':
            hold('HELD_MODE_OR_STATUS'); continue
        try:
            lo, hi = _bounds(o, b)
        except (ValueError, TypeError, ZeroDivisionError, OverflowError):
            hold('HELD_MODEL_VALUE'); continue
        source = 'universal-evidence:' + bundle.id + ':' + b.observation_id
        correspondence = u.digest(asdict(b))
        rows.append(Row(b, 'DERIVED_REQUIRES_ADMISSION', MaterialObservation(
            t.parent_id, t.kind, t.key, lo, hi, source, correspondence)))
    if fabric.snapshot_digest != plan.snapshot:
        raise ValueError('snapshot changed during projection')
    return tuple(rows)
