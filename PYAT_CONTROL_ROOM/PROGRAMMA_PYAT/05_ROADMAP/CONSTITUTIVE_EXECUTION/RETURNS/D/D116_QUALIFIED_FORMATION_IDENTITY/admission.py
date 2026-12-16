def _admission_contains(admitted):
    """Exact local membership routing, never a new admission set.

    The audited native dataclasses' generated equality is class-strict.
    For a native query skip only other such classes; preserve all foreign
    entries and same-class comparisons in incumbent order. No hash, digest,
    prior positive result or authority is used to answer membership.
    """
    if type(admitted) is not tuple or not 64<=len(admitted)<=131072:
        return lambda value:value in admitted
    from sys import modules
    from types import FunctionType
    classes={};groups={};foreign=[];merged={};ready=False;used=0
    def ordinary(cls):
        if type(cls) is not type:return False
        if cls not in classes:
            eq=vars(cls).get('__eq__')
            safe=(cls.__bases__==(object,)
                and cls.__getattribute__ is object.__getattribute__ and not hasattr(cls,'__getattr__')
                and '__class__' not in vars(cls)
                and cls.__name__ in _DIGEST_RECORDS.get(cls.__module__,())
                and cls.__module__ in modules and vars(modules[cls.__module__]).get(cls.__name__) is cls
                and is_dataclass(cls) and cls.__dataclass_params__.frozen and cls.__dataclass_params__.eq
                and type(eq) is FunctionType and eq.__code__.co_filename=='<string>'
                and eq.__qualname__==cls.__qualname__+'.__eq__')
            classes[cls]=safe
        return classes[cls]
    def contains(value):
        nonlocal ready,used
        cls=type(value)
        if not ordinary(cls):return value in admitted
        if not ready:
            for i,item in enumerate(admitted):
                if ordinary(type(item)):groups.setdefault(type(item),[]).append((i,item))
                else:foreign.append((i,item))
            ready=True
        rows=merged.get(cls)
        if rows is None:
            local=groups.get(cls,())
            if not foreign:rows=tuple(x for _,x in local)
            else:rows=tuple(x for _,x in sorted((*local,*foreign),key=lambda pair:pair[0]))
            if len(merged)<128 and used+len(rows)<=262144:
                merged[cls]=rows;used+=len(rows)
        return value in rows
    return contains
