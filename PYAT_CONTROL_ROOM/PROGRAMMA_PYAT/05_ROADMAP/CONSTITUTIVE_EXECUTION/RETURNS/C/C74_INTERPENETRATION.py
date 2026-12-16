"""Compose historically learned fields on explicit common material identities.
Distinct offices are not distinct physical worlds. Reuse actual Field solver.
"""
from dataclasses import dataclass
from itertools import product
from C67_MATERIAL_DISCOVERY import DiscoveryHold, _nat
from C73_RELATIONAL_POSITIONS import TerminalIntent, fields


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
    terminal: TerminalIntent
    identities: IdentityMap


@dataclass(frozen=True)
class JoinIntent:
    site: str
    edition: str
    as_of: int
    components: tuple[Component, ...]
    compatibility: tuple[tuple[tuple, ...], ...] | None
    warrant: str  # explicit exhaustive compatibility or bounded product premise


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


def compose(intent, *, admitted, history_limits=None, constitution_limits=None, budget=4096):
    from dataclasses import replace
    from mastra.field import Field
    if (type(intent) is not JoinIntent or intent not in admitted or not intent.site or not intent.edition
            or type(intent.as_of) is not int or not intent.warrant or len(intent.components)<2
            or not _nat(budget) or not budget):
        raise DiscoveryHold('unadmitted cross-field composition')
    choices=[];names=set()
    for c in intent.components:
        if (type(c) is not Component or c not in admitted or type(c.identities) is not IdentityMap
                or c.identities not in admitted or not c.identities.warrant or not c.identities.component
                or c.identities.component in names):
            raise DiscoveryHold('unadmitted or duplicate component identity')
        names.add(c.identities.component)
        rows=fields(c.terminal,admitted=admitted,history_limits=history_limits,constitution_limits=constitution_limits)
        if any(x.field.scope[2]!=intent.as_of or x.field.prefix is not None for x,_ in rows):
            raise DiscoveryHold('incompatible field clocks or actual past prefix')
        choices.append({x.field.scope:(x,h) for x,h in rows})
    if intent.compatibility is None:
        n=1
        for m in choices:n*=len(m)
        if n>budget:return Joined(intent,(),'UNSEARCHED')
        combinations=product(*(tuple(m) for m in choices))
    else:
        if (len(set(intent.compatibility))!=len(intent.compatibility) or any(len(row)!=len(choices)
                or any(k not in m for k,m in zip(row,choices)) for row in intent.compatibility)):
            raise DiscoveryHold('unbound cross-field compatibility relation')
        if len(intent.compatibility)>budget:return Joined(intent,(),'UNSEARCHED')
        combinations=iter(intent.compatibility)
    out=[]
    for combination in combinations:
        stock={};units={};acts={};origins=[];sources={};committed=set()
        for k,m,c in zip(combination,choices,intent.components):
            case,hist=m[k];f=case.field;origins.append((k,hist))
            st,us,rows,required=_normalized(f,c)
            for key,value in st.items():
                if key in stock and (stock[key]!=value or units[key]!=us[key]):
                    raise DiscoveryHold('contradictory shared physical opening or unit')
                stock[key]=value;units[key]=us[key]
            for a in rows:
                # A shared concrete act occurs once, only with independently
                # admitted identity and exact operational agreement. Otherwise
                # an explicit constitutive reconciliation is necessary.
                key=a.key; bare=replace(a,source='')
                if key in acts and acts[key]!=bare:
                    raise DiscoveryHold('conflicting shared activity definition')
                acts[key]=bare;sources.setdefault(key,[]).append(a.source)
            committed.update(required)
        joined=Field(intent.site,intent.edition,intent.as_of,stock,
            tuple(replace(a,source='|'.join(sorted(set(sources[k])))) for k,a in sorted(acts.items())),
            committed=tuple(sorted(committed)))
        out.append(JoinedCase(joined,tuple(origins),tuple(combination)))
    return Joined(intent,tuple(out),'COMPLETE_BOUNDED_INTERPENETRATION' if out else 'NO_COMPATIBLE_JOINT_CONSTITUTION')
