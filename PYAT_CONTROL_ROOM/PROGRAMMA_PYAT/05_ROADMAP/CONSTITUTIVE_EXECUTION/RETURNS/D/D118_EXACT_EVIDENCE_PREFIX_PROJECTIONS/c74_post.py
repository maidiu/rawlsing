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
