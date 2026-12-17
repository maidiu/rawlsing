"""Prospective target-profile constraints; never an observed C6 packet.

A source-local profile may be transported through C35's explicit mapping
only as an admitted hypothetical same-bearer condition. Membership is a
separate assumption. The original scientific model remains intact.
"""
from dataclasses import dataclass,replace
from C35_TARGET_FAMILY import TargetFamily,Snapshot,lift_event
from mastra.families import Event,Held
from mastra.participation import Participation


@dataclass(frozen=True)
class Condition:
    scope: tuple
    activity: str
    bearer: str
    source: str
    snapshot: Snapshot
    local_profile: Event
    require_source_membership: bool
    warrant: str


def restrict(family,joined,conditions,*,admitted):
    """Construct a stricter prospective model, without admitting its output.

    No local profile is asserted observed here. Actual source/packet guards
    belong to the existing receiver; this uses a separately admitted event.
    """
    conditions,admitted=tuple(conditions),frozenset(admitted)
    f,base=joined.field,joined.correspondence
    if (not isinstance(family,TargetFamily) or family.premise not in admitted
            or base not in admitted or joined.history.record not in admitted
            or not conditions or len(set(conditions))!=len(conditions)):
        raise Held('unadmitted target-profile restriction')
    basis,domains,_=family.evidence()
    if base.basis!=basis or base.scope!=f.scope:
        raise Held('unbound target correspondence')
    sources={s.name:s for s in family.premise.sources}
    links=[]; axes=dict((a,(ref,reading)) for a,ref,reading in base.axes)
    for c in conditions:
        if (type(c) is not Condition or c not in admitted or not c.warrant
                or c.scope!=f.scope or type(c.require_source_membership) is not bool
                or c.activity not in f.rules or f.rules[c.activity].at<=joined.history.record.through
                or not any((l.activity,l.bearer)==(c.activity,c.bearer) for l in base.links)
                or c.source not in sources):
            raise Held('unadmitted or nonprospective profile binding')
        s=sources[c.source]; e=c.local_profile
        if c.snapshot!=s.snapshot or type(e) is not Event:
            raise Held('changed local profile source')
        if not e.axes or not e.cells:
            raise Held('unbound local profile')
        event=lift_event(s,e,require_membership=c.require_source_membership)
        for a in event.axes:
            value=(family.refs[a],family.meanings[a])
            if a in axes and axes[a]!=value:
                raise Held('changed base interpretation')
            axes[a]=value
        links.append(Participation(c.activity,c.bearer,event,
                                   'HYPOTHETICAL_TARGET_PROFILE:'+c.source+':'+c.warrant))
    family._roles(tuple(axes))
    return replace(base,axes=tuple((a,*v) for a,v in axes.items()),links=(*base.links,*links))
