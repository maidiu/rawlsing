"""Hypothetical finite target laws with partial and overlapping source coverage.

No respondent join or source issuance. Membership indicators are latent
modeled axes, not reconstructed identities. Reuse MASTRA's law compiler.
"""
from dataclasses import dataclass, asdict
from fractions import Fraction as F
from types import MappingProxyType
import sys
from mastra.families import Basis, Bound, Event, Held, match


@dataclass(frozen=True)
class Axis:
    name: str
    ref: object
    reading: object
    states: tuple


@dataclass(frozen=True)
class Map:
    source: str
    target: str
    values: tuple
    warrant: str


@dataclass(frozen=True)
class Snapshot:
    basis: Basis
    axes: tuple[Axis,...]
    bounds: tuple[Bound,...]


def capture(study):
    basis,domains,bounds=study.evidence()
    study._roles(tuple(domains))
    return Snapshot(basis,tuple(Axis(k,study.refs[k],study.meanings[k],tuple(v))
                                for k,v in sorted(domains.items())),tuple(bounds))


@dataclass(frozen=True)
class Clock:
    source_time: str
    target_time: str
    warrant: str


@dataclass(frozen=True)
class Source:
    name: str
    snapshot: Snapshot
    member_axis: str
    maps: tuple[Map,...]
    coverage_warrant: str
    clock: Clock | None = None


@dataclass(frozen=True)
class Premise:
    basis: Basis
    axes: tuple[Axis,...]
    sources: tuple[Source,...]
    constraints: tuple[Bound,...]
    warrant: str


def lift_event(source,event,*,require_membership=False):
    """Exact local-to-target recoding; membership is never silently added."""
    old={a.name:a.states for a in source.snapshot.axes}
    maps={m.source:m for m in source.maps}
    if (type(event) is not Event or type(require_membership) is not bool
            or len(set(event.axes))!=len(event.axes) or not set(event.axes)<=maps.keys()):
        raise Held('unbound source event')
    mm=tuple(maps[k] for k in event.axes)
    if any(len(c)!=len(mm) or any(v not in old[k] for k,v in zip(event.axes,c)) for c in event.cells):
        raise Held('invalid source cell')
    axes=tuple(m.target for m in mm)
    cells=frozenset(tuple(dict(m.values)[v] for m,v in zip(mm,c)) for c in event.cells)
    if require_membership:
        axes=(*axes,source.member_axis); cells=frozenset((*c,1) for c in cells)
    return Event(axes,cells)


class TargetFamily:
    grade='HYPOTHETICAL_PARTIAL_COVERAGE_TARGET_LAW'

    def __init__(self,studies,premise,*,admitted):
        if type(premise) is not Premise or premise not in admitted:
            raise Held('unadmitted target-law premise')
        self.premise=premise
        self._studies=MappingProxyType(dict(studies))
        self.refs=MappingProxyType({a.name:a.ref for a in premise.axes})
        self.meanings=MappingProxyType({a.name:a.reading for a in premise.axes})
        self.evidence()

    def _roles(self,axes):
        if not axes or len(set(axes))!=len(axes) or not set(axes)<=self.refs.keys():
            raise Held('unbound target role')

    def _check_source_authority(self):
        # Native Study instances have already loaded their owning module.
        # Avoid importing optional native dependencies for detached model courts.
        native=getattr(sys.modules.get("mastra.inquiry"),"Study",None)
        if native is not None and any(isinstance(s,native) for s in self._studies.values()):
            raise Held("native retained sources require current I07 relation binding")

    def evidence(self):
        self._check_source_authority()
        p=self.premise
        b=p.basis
        dom={a.name:a.states for a in p.axes}
        sources=p.sources
        if (not b.frame or not p.warrant or len(dom)!=len(p.axes)
                or any(not a.name or not a.ref or not a.reading or not a.states
                       or len(set(a.states))!=len(a.states) for a in p.axes)
                or len(set(self.refs.values()))!=len(dom)
                or len(sources)<2 or len({s.name for s in sources})!=len(sources)
                or set(self._studies)!={s.name for s in sources}
                or len({s.member_axis for s in sources})!=len(sources)):
            raise Held('unqualified hypothetical target family')
        membership={s.member_axis for s in sources}
        if any(dom.get(k)!=(0,1) for k in membership):
            raise Held('explicit binary membership axis required')
        result=list(p.constraints)
        if any(v.basis!=b or not v.source for v in result):
            raise Held('unbound target constraint')
        frames=set()
        for s in sources:
            if capture(self._studies[s.name])!=s.snapshot:
                raise Held('changed source evidence or interpretation')
            local=s.snapshot.basis
            if (not s.name or not s.coverage_warrant or not local.frame
                    or local.frame[1]>b.frame[1]
                    or local.frame[0]==b.frame[0] or local.frame[0] in frames):
                raise Held('unbound subset frame or time; same-frame route separate')
            if s.clock is not None:
                if (type(s.clock) is not Clock or s.clock.source_time!=local.time
                        or s.clock.target_time!=b.time or not s.clock.warrant):
                    raise Held('unbound measurement clock')
            elif local.time!=b.time:
                raise Held('distinct releases require explicit clock correspondence')
            frames.add(local.frame[0])
            old={a.name:a.states for a in s.snapshot.axes}
            maps={m.source:m for m in s.maps}
            if (set(maps)!=set(old) or len(maps)!=len(s.maps)
                    or len({m.target for m in s.maps})!=len(maps)
                    or any(not m.warrant or m.target not in dom or m.target in membership
                           for m in s.maps)):
                raise Held('incomplete or circular source mapping')
            for k,m in maps.items():
                code=dict(m.values)
                if (len(code)!=len(m.values) or set(code)!=set(old[k])
                        or len(set(code.values()))!=len(code) or set(code.values())!=set(dom[m.target])):
                    raise Held('explicit bijective response coding required')
            member=match(**{s.member_axis:1})
            mass=F(local.frame[1],b.frame[1])
            result.append(Bound(b,s.name+':'+s.coverage_warrant,member,mass,mass))
            for v in s.snapshot.bounds:
                if v.basis!=local or not v.source:
                    raise Held('unbound local bound')
                e,g=lift_event(s,v.event),lift_event(s,v.given)
                given=Event((*g.axes,s.member_axis),frozenset((*c,1) for c in g.cells))
                result.append(Bound(b,s.name+':'+v.source,e,v.lo,v.hi,given))
        self._check_source_authority()
        return b,dom,tuple(result)


def bind_native(studies,premise,*,admitted,resolver,source_refs,semantic_ref,overlap_ref,composition_ref,
                effective_scope,composition_operation):
    """Required route for native sources; actual I07 guard precedes revalidation.

    resolver is a caller-supplied current resolver supplier, not an immutable
    historical registry. Recheck before and after each source evidence read.
    This is an API admission guard, not a sandbox for hostile Python code.
    No native authorization issued here.
    """
    from rawlsing_next.pre553_empirical_objects import exact_ref,semantic_hash
    from rawlsing_next.pre553_source_relations import guard_estimand_composition,SourceRelationResolver
    if type(premise) is not Premise or premise not in admitted:
        raise Held('unadmitted target-law premise')
    refs=tuple(exact_ref(r) for r in source_refs)
    if len(refs)!=len(premise.sources) or tuple(semantic_hash(r.as_dict()) for r in refs)!=tuple(
            s.snapshot.basis.target for s in premise.sources):
        raise Held('source universe identity mismatch')
    if not callable(resolver):
        raise Held("current I07 resolver supplier required")
    guard=dict(source_universe_refs=refs,operation_scope=asdict(premise),
               target_use='HYPOTHETICAL_PARTIAL_COVERAGE_TARGET_LAW',effective_scope=effective_scope,
               semantic_equivalence_ref=semantic_ref,overlap_nonduplication_ref=overlap_ref,
               estimand_composition_ref=composition_ref,composition_authority_operation=composition_operation)
    def current():
        resolved=resolver()
        if not isinstance(resolved,SourceRelationResolver):
            raise Held("current I07 resolver required")
        return guard_estimand_composition(resolver=resolved,**guard)
    receipt=current()
    class LiveGuarded(TargetFamily):
        def _check_source_authority(self):
            if current()!=receipt:
                raise Held("changed native source relation")
    return LiveGuarded(studies,premise,admitted=admitted),receipt
