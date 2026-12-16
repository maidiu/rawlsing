@dataclass(frozen=True)
class Advance:
    state: str
    episodes: tuple
    visited: int
    held: tuple = ()
    selected: None = None
    probability: None = None

def advance(parent, field, proposals, *, admitted, schedule_budget=4096):
    """Enumerate the actual owner feasibility surface; never silently truncate."""
    from mastra.families import Held
    require(integer(schedule_budget) and schedule_budget>0,'positive schedule budget')
    proposals=tuple(proposals)
    require(2<=len(proposals)<=8 and len({p.packet for p in proposals})==len(proposals),
            'plural distinct modeled alternatives required')
    result,held,visited=[],[],0
    for p in proposals:
        f,claims,relations,lineage=compile_field(parent,field,p,admitted=admitted)
        if f is None:
            held.append((key(p.packet),'TRIGGER_NOT_SATISFIED'));continue
        keys=tuple(f.rules)
        # Bounded exact enumeration, using the incumbent solver for each assignment.
        for bits in product((False,True),repeat=len(keys)):
            if visited>=schedule_budget:
                return Advance('UNSEARCHED_SCHEDULE_BUDGET',(),visited,tuple(held))
            visited+=1
            try:
                feasible=f._sat(*(f.choices[k]==b for k,b in zip(keys,bits)))
            except Held:
                return Advance('UNSEARCHED_OWNER_HOLD',(),visited,tuple(held))
            if feasible:
                chosen=tuple(k for k,b in zip(keys,bits) if b)
                from C120_FORMATION_LIFECYCLE import lifecycle
                life,roster,_,_,_,_,_=lifecycle(parent,field,decode(p.packet))
                e=_episode(f,chosen,parent.origins,parent.history,parent.assumption_ids+(key(p.packet),),
                           claims,relations,lineage,roster,life)
                result.append((e,f))
    require(parent in admitted and all(p in admitted for p in proposals),'proposal admission revoked')
    return Advance('COMPLETE_BOUNDED_MODELED_SUCCESSORS',tuple(result),visited,tuple(held))
