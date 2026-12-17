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


def origin_domains(components,choices):
    domains=[]
    for component,m in zip(components,choices):
        points=[]
        for scope,(_,hist) in m.items():
            if type(component.terminal) is LineageTerminalIntent:
                points.extend(OriginChoice(scope,o.lineage,s) for o in hist for s in o.terminal_states)
            else:points.extend(OriginChoice(scope,None,s) for s in hist)
        if len(set(points))!=len(points):raise DiscoveryHold('aliased local historical origin')
        domains.append(tuple(points))
    return tuple(domains)


def _origin_membership_domains(domains,rows):
    """Exact local acceleration of large, ordinary immutable origin menus.

    Preserve the tuple census and ordered cold comparisons for any foreign
    shape. The index is only a representation of this call's actual domains,
    never a derived admission, a search shortcut or a historical selection.
    """
    if (type(rows) is not tuple or len(rows)<32 or len(rows)>65536
            or sum(len(p) for p in domains)>131072
            or not any(len(p)>=32 for p in domains)):
        return domains
    from dataclasses import fields as record_fields, is_dataclass
    from types import FunctionType
    from C72_HISTORICAL_FORMATION import State
    from C67_MATERIAL_DISCOVERY import Recipe
    from C69_CONTROL_CONSTITUTION import GateRule
    shapes={}
    for cls in (JointOrigin,OriginChoice,State,Recipe,GateRule):
        if (type(cls) is not type or cls.__bases__!=(object,)
                or cls.__getattribute__ is not object.__getattribute__
                or hasattr(cls,'__getattr__') or '__class__' in vars(cls)
                or not is_dataclass(cls) or not cls.__dataclass_params__.frozen
                or not cls.__dataclass_params__.eq):return domains
        for name in ('__eq__','__hash__'):
            fn=vars(cls).get(name)
            if (type(fn) is not FunctionType or fn.__code__.co_filename!='<string>'
                    or fn.__qualname__!=cls.__qualname__+'.'+name):return domains
        names=tuple(f.name for f in record_fields(cls))
        if any(hasattr(type(vars(cls).get(k)),'__get__') for k in names):return domains
        shapes[id(cls)]=(cls,names)
    # The guard reads only exact native records, exact tuples and primitives.
    # Share its positive graph traversal, not an equality or authority result.
    memo={}
    def ordinary(x):
        cls=type(x)
        if x is None or cls is str or cls is int or cls is bool:return True
        key=id(x)
        if memo.get(key) is x:return True
        if cls is tuple:
            if not all(ordinary(v) for v in x):return False
        else:
            shape=shapes.get(id(cls))
            if shape is None or shape[0] is not cls:return False
            data=vars(x)
            if type(data) is not dict or any(k not in data or not ordinary(data[k]) for k in shape[1]):return False
        if len(memo)<32768:memo[key]=x
        return True
    try:
        if not ordinary(domains) or not ordinary(rows):return domains
    except RecursionError:
        return domains
    return tuple(frozenset(p) if len(p)>=32 else p for p in domains)


def compose(intent, *, admitted, history_limits=None, constitution_limits=None, budget=4096,
            lineage_limits=None, historical_budget=65536):
    from dataclasses import replace
    from mastra.field import Field
    if (type(intent) is not JoinIntent or intent not in admitted or not intent.site or not intent.edition
            or type(intent.as_of) is not int or not intent.warrant or len(intent.components)<2
            or not _nat(budget) or not budget or not _nat(historical_budget) or not historical_budget):
        raise DiscoveryHold('unadmitted cross-field composition')
    choices=[];names=set();plural=any(type(c.terminal) is LineageTerminalIntent for c in intent.components)
    relation=intent.historical_compatibility
    if plural and relation is None:raise DiscoveryHold('explicit joint historical compatibility required for plural lineage fields')
    if relation is not None and (type(relation) is not HistoricalCompatibility or relation not in admitted or not relation.warrant):
        raise DiscoveryHold('unadmitted joint historical compatibility')
    if lineage_limits is not None and not plural:raise DiscoveryHold('lineage limits require plural lineage fields')
    for c in intent.components:
        if (type(c) is not Component or c not in admitted or type(c.identities) is not IdentityMap
                or c.identities not in admitted or not c.identities.warrant or not c.identities.component
                or c.identities.component in names):
            raise DiscoveryHold('unadmitted or duplicate component identity')
        names.add(c.identities.component)
        rows=fields(c.terminal,admitted=admitted,history_limits=history_limits,constitution_limits=constitution_limits,
                    lineage_limits=lineage_limits if type(c.terminal) is LineageTerminalIntent else None)
        if any(x.field.scope[2]!=intent.as_of or x.field.prefix is not None for x,_ in rows):
            raise DiscoveryHold('incompatible field clocks or actual past prefix')
        choices.append({x.field.scope:(x,h) for x,h in rows})
    conjunctions={q.activity:q for q in intent.conjunctions}
    if (len(conjunctions)!=len(intent.conjunctions) or any(type(q) is not SharedAuthority
            or q not in admitted or not q.warrant or not q.activity or q.activity.startswith('@C74:')
            or len(q.components)<2 or len(set(q.components))!=len(q.components)
            or not set(q.components)<=names for q in intent.conjunctions)):
        raise DiscoveryHold('unadmitted or ambiguous shared authority conjunction')
    # The independent identity maps establish exactly which local scopes
    # contribute the shared physical act, before examining any alternative.
    for q in intent.conjunctions:
        actual={c.identities.component for c in intent.components
                if q.activity in dict(c.identities.activities).values()}
        if actual!=set(q.components):
            raise DiscoveryHold('incomplete shared authority conjunction')
    allowed=intent.compatibility
    if allowed is not None and (len(set(allowed))!=len(allowed) or any(len(row)!=len(choices)
            or any(k not in m for k,m in zip(row,choices)) for row in allowed)):
        raise DiscoveryHold('unbound cross-field compatibility relation')
    joint_support={}
    if relation is not None:
        if len(relation.rows)>historical_budget:return Joined(intent,(),'UNSEARCHED')
        domains=origin_domains(intent.components,choices)
        if relation.derivation is not None:
            from C89_JOINT_HISTORY_DISCOVERY import verify
            verify(relation,intent.components,domains,admitted=admitted)
        if len(set(relation.rows))!=len(relation.rows):
            raise DiscoveryHold('unbound or duplicate joint historical origin')
        membership_domains=_origin_membership_domains(domains,relation.rows)
        if any(type(row) is not JointOrigin
                or len(row.choices)!=len(choices) or any(type(q) is not OriginChoice or q not in points
                for q,points in zip(row.choices,membership_domains)) for row in relation.rows):
            raise DiscoveryHold('unbound or duplicate joint historical origin')
        for row in relation.rows:
            scopes=tuple(q.scope for q in row.choices)
            joint_support.setdefault(scopes,[]).append(row)
        if allowed is not None and set(allowed)!=set(joint_support):
            raise DiscoveryHold('physical compatibility differs from explicit joint historical projection')
        if len(joint_support)>budget:return Joined(intent,(),'UNSEARCHED')
        combinations=iter(joint_support)
    elif allowed is None:
        n=1
        for m in choices:n*=len(m)
        if n>budget:return Joined(intent,(),'UNSEARCHED')
        combinations=product(*(tuple(m) for m in choices))
    else:
        if len(allowed)>budget:return Joined(intent,(),'UNSEARCHED')
        combinations=iter(allowed)
    # Each component choice is already admitted and constructed in this
    # invocation. Normalize lazily once per component/local field identity;
    # never share solver state or cache across requests. Keep original failure
    # order for compatibility subsets and unvisited combinations.
    normalized=[{} for _ in choices]
    out=[]
    for combination in combinations:
        stock={};units={};acts={};origins=[];sources={};committed=set();shared={}
        for k,m,c,cache in zip(combination,choices,intent.components,normalized):
            case,hist=m[k];f=case.field;origins.append((k,hist))
            if k not in cache:
                st,us,rows,required=_normalized(f,c)
                cache[k]=(st,us,tuple((a,replace(a,source='')) for a in rows),required)
            st,us,rows,required=cache[k]
            for key,value in st.items():
                if key in stock and (stock[key]!=value or units[key]!=us[key]):
                    raise DiscoveryHold('contradictory shared physical opening or unit')
                stock[key]=value;units[key]=us[key]
            for a,bare in rows:
                # A shared concrete act occurs once, only with independently
                # admitted identity and exact operational agreement. Otherwise
                # an explicit constitutive reconciliation is necessary.
                key=a.key
                if key in conjunctions:
                    shared.setdefault(key,[]).append(bare)
                else:
                    if key in acts and acts[key]!=bare:
                        raise DiscoveryHold('conflicting shared activity definition')
                    if key in acts and (a.admitted is None or a.admission_known_at>intent.as_of):
                        raise DiscoveryHold('unresolved shared permission requires explicit conjunction')
                    acts[key]=bare
                sources.setdefault(key,[]).append(a.source)
            committed.update(required)
        for k,q in conjunctions.items():
            if len(shared.get(k,()))!=len(q.components):
                raise DiscoveryHold('lost shared authorization contributor')
            acts[k]=_conjoin(shared[k],intent.as_of)
            sources[k].append('explicit conjunctive authority: '+q.warrant)
        joined=Field(intent.site,intent.edition,intent.as_of,stock,
            tuple(replace(a,source='|'.join(sorted(set(sources[k])))) for k,a in sorted(acts.items())),
            committed=tuple(sorted(committed)))
        out.append(JoinedCase(joined,tuple(joint_support[combination]) if relation is not None else tuple(origins),tuple(combination)))
    if relation is not None:
        from C89_JOINT_HISTORY_DISCOVERY import relation_dependencies
        if any(x not in admitted for x in relation_dependencies(relation)):
            raise DiscoveryHold('joint historical compatibility admission changed during composition')
    return Joined(intent,tuple(out),'COMPLETE_BOUNDED_INTERPENETRATION' if out else 'NO_COMPATIBLE_JOINT_CONSTITUTION')
