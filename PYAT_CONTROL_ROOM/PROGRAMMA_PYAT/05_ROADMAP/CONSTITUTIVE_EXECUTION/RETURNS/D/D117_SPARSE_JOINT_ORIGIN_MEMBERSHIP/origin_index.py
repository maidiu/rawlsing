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


