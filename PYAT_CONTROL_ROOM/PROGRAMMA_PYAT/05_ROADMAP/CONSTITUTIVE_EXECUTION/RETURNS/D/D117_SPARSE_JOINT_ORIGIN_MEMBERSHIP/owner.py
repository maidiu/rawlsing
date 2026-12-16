"""Compose historically learned fields on explicit common material identities.
Distinct offices are not distinct physical worlds. Reuse actual Field solver.
"""
from dataclasses import dataclass
from itertools import product
from C67_MATERIAL_DISCOVERY import DiscoveryHold, _nat
from C73_RELATIONAL_POSITIONS import TerminalIntent, LineageTerminalIntent, fields


@dataclass(frozen=True)
class IdentityMap:
    component: str
    resources: tuple[tuple[str,str], ...]
    activities: tuple[tuple[str,str], ...]
    parties: tuple[tuple[str,str], ...]
    burdens: tuple[tuple[str,str], ...]
    warrant: str  # independent identity, unit and clock correspondence


@dataclass(frozen=True)
class Component:
    terminal: TerminalIntent | LineageTerminalIntent
    identities: IdentityMap


@dataclass(frozen=True)
class SharedAuthority:
    activity: str
    components: tuple[str, ...]
    warrant: str  # independent conjunction of obligations, not shared law identity


@dataclass(frozen=True)
class OriginChoice:
    scope: tuple
    lineage: tuple | None  # None denotes the single-history root
    terminal_state: object


@dataclass(frozen=True)
class JointOrigin:
    choices: tuple[OriginChoice, ...]  # in exact component order


@dataclass(frozen=True)
class HistoricalCompatibility:
    rows: tuple[JointOrigin, ...]
    warrant: str  # exhaustive modeled joint terminal support, not synchronized actual paths
    derivation: object | None = None  # exact C89 independently admitted inverse discovery


@dataclass(frozen=True)
class JoinIntent:
    site: str
    edition: str
    as_of: int
    components: tuple[Component, ...]
    compatibility: tuple[tuple[tuple, ...], ...] | None
    warrant: str  # explicit exhaustive compatibility or bounded product premise
    conjunctions: tuple[SharedAuthority, ...] = ()
    historical_compatibility: HistoricalCompatibility | None = None


@dataclass(frozen=True)
class JoinedCase:
    field: object
    origins: tuple  # original field scopes and supported terminal histories
    identity: tuple


@dataclass(frozen=True)
class Joined:
    intent: JoinIntent
    cases: tuple[JoinedCase, ...]
    state: str


def _map(pairs, keys, name):
    d=dict(pairs)
    if (len(d)!=len(pairs) or set(d)!=set(keys) or len(set(d.values()))!=len(d)
            or any(type(v) is not str or not v or v.startswith('@C74:') for v in d.values())):
        raise DiscoveryHold('incomplete, aliasing or reserved '+name+' identity')
    return d


def _normalized(f, component):
    from mastra.field import Activity
    m=component.identities;c=component.terminal.constitution
    # Every ordinary identity explicitly mapped. Generated authorization
    # standing and grant identities are internal, never equated by spelling.
    resources={r.key for r in c.material.premise.resources}
    activities={a.key for a in c.schedule.opportunities}
    parties={v for a in c.schedule.opportunities for v in (*a.parties,*a.veto)}
    parties|={v for b in c.gates for v in (*b.discovery.premise.actors,b.office)}
    burdens={v for a in c.schedule.opportunities for v,_ in a.burdens}
    burdens.update(v for m in c.filings for f in m.filings for v,_ in f.burdens)
    burdens.update(v for q in c.reforms for v,_ in q.filing.burdens)
    rm=_map(m.resources,resources,'resource');am=_map(m.activities,activities,'activity')
    pm=_map(m.parties,parties,'party');bm=_map(m.burdens,burdens,'burden')
    # Bind gross resource units for common accounts, never add duplicated stocks.
    units={rm[r.key]:r.unit for r in c.material.premise.resources}
    prefix='@C74:'+str(len(m.component))+':'+m.component+':'
    for k in set(f.initial)-resources:
        if not k.startswith('@C69:'):raise DiscoveryHold('unbound generated resource')
        rm[k]=prefix+k;units[rm[k]]='internal-authorization-standing'
    for k in set(f.rules)-activities:
        if not k.startswith('@C69:'):raise DiscoveryHold('unbound generated activity')
        am[k]=prefix+k
    def counts(x,d):return {d[k]:v for k,v in x.items()}
    rows=[]
    for a in f.rules.values():
        rows.append(Activity(am[a.key],a.at,tuple(sorted(pm[v] for v in a.parties)),a.source,
            uses=counts(a.uses,rm),yields=counts(a.yields,rm),requires=counts(a.requires,rm),
            burdens=counts(a.burdens,bm),veto=tuple(sorted(pm[v] for v in a.veto)),
            admitted=a.admitted,admission_known_at=a.admission_known_at,
            excludes=tuple(sorted(am[v] for v in a.excludes))))
    return counts(f.initial,rm),units,tuple(rows),tuple(am[k] for k in f.obligations)


def _conjoin(rows, as_of):
    """One physical act, conjunctive institutional restrictions. Preserve all
    distinct internal standing requirements, vetoes and exclusions. Unresolved
    direct admission remains conditional; a known denial blocks the act.
    """
    from dataclasses import replace
    first=rows[0]
    def physical(a):
        return (a.key,a.at,a.parties,a.uses,{k:v for k,v in a.yields.items() if not k.startswith('@C74:')},a.burdens,
                {k:v for k,v in a.requires.items() if not k.startswith('@C74:')})
    if any(physical(a)!=physical(first) for a in rows):
        raise DiscoveryHold('conjunctive authorities disagree on shared physical act')
    from C107_JOINED_ACCESS import direct_admission
    admitted,known_at=direct_admission(rows,as_of)
    requires={}
    for a in rows:
        for k,n in a.requires.items():
            if k in requires and requires[k]!=n:
                raise DiscoveryHold('conflicting requirement on shared account')
            requires[k]=n
    yields=dict(first.yields)
    for a in rows:
        for k,v in a.yields.items():
            if k in yields and yields[k]!=v:raise DiscoveryHold('conflicting output on shared account')
            yields[k]=v
    return replace(first,source='',requires=requires,yields=yields,
                   veto=tuple(sorted({v for a in rows for v in a.veto})),
                   excludes=tuple(sorted({v for a in rows for v in a.excludes})),
                   admitted=admitted,admission_known_at=known_at)


