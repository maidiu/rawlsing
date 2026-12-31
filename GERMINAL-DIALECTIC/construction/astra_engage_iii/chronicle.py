"""Ordered local inputs. Recompute choices, masks and all derived organization on replay."""
from copy import deepcopy
from dataclasses import asdict, fields
from functools import wraps
from inspect import signature

from germ import View, Result, digest
from .types_p3 import ProductSurface, SituationP3, StrainVector, PrivateTipAct, SomaticEnvelopeP3


_INPUT_TYPES = (View, Result, StrainVector, PrivateTipAct, ProductSurface, SituationP3)


def pack(value):
    if isinstance(value, _INPUT_TYPES):
        # Preserve nested views and products in a recorded situation.
        return [type(value).__name__, pack({f.name: getattr(value, f.name) for f in fields(value)})]
    if isinstance(value, dict):
        return ['map', [[k, pack(v)] for k, v in value.items()]]
    if isinstance(value, (tuple, list)):
        return ['tuple' if isinstance(value, tuple) else 'list', [pack(v) for v in value]]
    return value


def unpack(row):
    if not isinstance(row, list):
        return row
    kind, data = row
    if kind == 'map':
        return {k: unpack(v) for k, v in data}
    if kind in ('tuple', 'list'):
        return (tuple if kind == 'tuple' else list)(map(unpack, data))
    return {t.__name__: t for t in _INPUT_TYPES}[kind](**unpack(data))


def record(fn):
    sig = signature(fn)

    @wraps(fn)
    def apply(self, *args, **kw):
        journal = getattr(self, 'trace', None)
        if journal is None or journal.busy:
            return fn(self, *args, **kw)
        journal.sync()
        data = sig.bind(self, *args, **kw).arguments
        data.pop('self')
        data.update(data.pop('kwargs', {}))
        attempt = data.pop('attempt', None)
        decision = data.pop('decision', None)
        if data.get('somatic') is journal.p.somatic:
            data.pop('somatic')
        if data.get('somatic') is not None:
            raise ValueError('EXTERNAL_ENVELOPE')
        entry = dict(op=fn.__name__, inputs=pack(data))
        if attempt is not None:
            entry.update(
                view=pack(attempt.view),
                proposal=pack(attempt.proposal),
                attempt=digest(asdict(attempt)),
            )
        if decision is not None and not (data.get('episode') or {}).get('available'):
            if decision.bifurcation is not None:
                entry['resolution'] = digest(asdict(decision))
            else:
                entry['surfaces'] = pack(tuple(a.view for a in decision.attempts.values()))
        journal.busy = True
        try:
            result = fn(self, *args, **kw)
        finally:
            journal.busy = False
        journal.rows.append(entry)
        journal.last = asdict(journal.p.somatic)
        return result

    return apply


class Chronicle:
    """Host body changes enter at the boundary before the affected act."""
    def __init__(self, p, legacy=None):
        self.p = p
        self.legacy = legacy
        self.busy = False
        self.rows = []
        self.last = asdict(p.somatic)

    def sync(self):
        now = asdict(self.p.somatic)
        changes = {k: v for k, v in now.items() if self.last[k] != v}
        if changes:
            self.rows.append(dict(op='boundary', inputs=pack(changes)))
            self.last = now

    def export(self):
        self.sync()
        return dict(
            legacy=deepcopy(self.legacy),
            operations=deepcopy(self.rows),
            check=digest([self.p.state(), self.last]),
        )

    def replay(self, rows):
        p = self.p
        allowed = {
            fn.__name__: fn
            for fn in (
                p.settle,
                p.issue_with_mask,
                p.reenter_private_tip,
                p.couple_field_via_bond,
                p.step_power_field_normalization,
                p.step_material_reputational_gravity,
                p.settle_embodied_solidarity_sharing,
                p.sediment_period_p3,
                p.resolve_crossroads,
                p.synthesize_horizon_center,
                p.hold_open_contradiction,
                p.mulch_held_contradiction,
                p.accrue_congealed_work,
                p.apprehend_work_appropriation,
                p.settle_scaffolded_co_achievement,
                p.mediate_constrained_sequence,
                p.germ.link_centers,
                p.germ.apply_hysteresis,
                p.germ.discharge_afterlife,
                p.germ.reactivate_subordinated_exclusion,
            )
        }
        masked = {}
        resolutions = {}
        self.busy = True
        try:
            for row in rows:
                op = row['op']
                data = unpack(row['inputs'])
                if op == 'boundary':
                    p.somatic = SomaticEnvelopeP3(**{**asdict(p.somatic), **data})
                    continue
                if op not in allowed:
                    raise ValueError('UNKNOWN_LOCAL_OPERATION')
                if 'attempt' in row:
                    v, proposal = unpack(row['view']), unpack(row['proposal'])
                    episode = data.get('episode') or {}
                    d = None
                    if 'available' in episode:
                        d = p.engage(p.room_of(episode))
                    elif 'resolution' in row:
                        d = resolutions.get(row['resolution'])
                        if d is None:
                            raise ValueError('UNREPRODUCIBLE_RESOLUTION')
                    elif 'surfaces' in row:
                        d = p.engage(SituationP3(unpack(row['surfaces'])))
                    if d is not None:
                        data['decision'] = d
                    # A mask can close the packet that grounded the original proposal.
                    if op == 'settle' and row['attempt'] in masked:
                        a = masked[row['attempt']]
                    elif d is not None and proposal is None:
                        a = d.attempts[v.place]
                    else:
                        a = p.prepare(v, proposal)
                    if a.view != v or a.proposal != proposal or digest(asdict(a)) != row['attempt']:
                        raise ValueError('UNREPRODUCIBLE_ACT')
                    data['attempt'] = a
                result = allowed[op](**data)
                if op == 'resolve_crossroads':
                    resolutions[digest(asdict(result[0]))] = result[0]
                elif op == 'issue_with_mask' and result[1] is not None:
                    masked[digest(asdict(result[0]))] = result[0]
        finally:
            self.busy = False
        self.rows = deepcopy(rows)
        self.last = asdict(p.somatic)
        return p
