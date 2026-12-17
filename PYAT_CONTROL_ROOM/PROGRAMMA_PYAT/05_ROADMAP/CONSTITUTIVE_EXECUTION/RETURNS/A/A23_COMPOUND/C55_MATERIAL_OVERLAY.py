"""Restrict an admitted future Field without replacing the independent past.

A supplied material overlay is a modeled premise, not a native world issuer.
Only admission conjunctions and additional integral resource charges are
supported; historical rules, stocks, parties and obligations are unchanged.
"""
from dataclasses import dataclass, replace
from hashlib import sha256
from mastra.families import Held
from mastra.field import Field


@dataclass(frozen=True)
class FutureChange:
    activity: str
    permits: bool
    extra_uses: tuple[tuple[str, int], ...]
    source: str


@dataclass(frozen=True)
class FutureOverlay:
    scope: tuple
    through: int
    changes: tuple[FutureChange, ...]
    warrant: str
    origin: str | None = None  # live selected-world derivative, not a free modeled premise


def validate_overlay(field, record, overlay, admitted, *, world_qualified=False):
    if (type(overlay) is not FutureOverlay or overlay not in admitted
            or overlay.scope != field.scope or record.scope != field.scope
            or type(overlay.through) is not int or overlay.through != record.through
            or (overlay.origin is not None and not world_qualified)
            or not overlay.warrant or type(overlay.changes) is not tuple
            or not overlay.changes or field.prefix is not None):
        raise Held('unadmitted prospective material overlay')
    seen=set()
    for c in overlay.changes:
        if (type(c) is not FutureChange or c.activity in seen
                or c.activity not in field.rules or field.rules[c.activity].at<=record.through
                or type(c.permits) is not bool or not c.source or type(c.extra_uses) is not tuple
                or any(type(row) is not tuple or len(row)!=2 for row in c.extra_uses)
                or len(dict(c.extra_uses))!=len(c.extra_uses)
                or any(k not in field.initial or type(v) is not int or v<0 for k,v in c.extra_uses)):
            raise Held('unbound future material change')
        seen.add(c.activity)
    return overlay


def restrict_prefix(field, prefix, overlay):
    """Internal: caller already validated overlay and actual owner's prefix.

    Compile the changed future using the owner Field constructor. Pin every
    original past bit by commitments and prohibitions, not a newly issued
    Record. If a future obligation is now impossible, return no continuation.
    """
    if (type(field) is not Field or type(prefix) is not Field or prefix.prefix is None
            or prefix.prefix.record.scope!=field.scope
            or overlay.scope!=field.scope or overlay.through!=prefix.prefix.record.through):
        raise Held('unmatched material overlay historical prefix')
    changes={c.activity:c for c in overlay.changes}
    rules=[]
    for k,a in field.rules.items():
        # Owner Field freezes mappings; its constructor takes ordinary maps.
        maps={n:dict(getattr(a,n)) for n in ('uses','yields','requires','burdens')}
        c=changes.get(k)
        if c is not None:
            for r,n in c.extra_uses: maps['uses'][r]=maps['uses'].get(r,0)+n
            a=replace(a,admitted=a.admitted if c.permits else False,
                      source=a.source+' | modeled future restriction: '+c.source)
        rules.append(replace(a,**maps))
    occurred=prefix.prefix.occurred
    absent=frozenset(k for k,a in field.rules.items() if a.at<=overlay.through and k not in occurred)
    committed=field.obligations|occurred
    if absent & committed: raise Held('conflicting historical obligation')
    # This edition is a deterministic research derivative, not native identity.
    edition=field.scope[1]+':overlay:'+sha256(repr(overlay).encode()).hexdigest()
    try:
        derived=Field(field.scope[0],edition,field.scope[2],dict(field.initial),rules,committed=committed)
    except ValueError as e:
        if str(e)=='inconsistent supplied history': return None,absent
        raise
    if derived.unknown: raise Held('unresolved prospective material overlay')
    return derived,absent
