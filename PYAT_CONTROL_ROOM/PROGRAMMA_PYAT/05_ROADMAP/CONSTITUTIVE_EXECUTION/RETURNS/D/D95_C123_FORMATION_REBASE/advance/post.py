@dataclass(frozen=True)
class Advance:
    state: str
    episodes: tuple
    visited: int
    held: tuple = ()
    selected: None = None
    probability: None = None

def _visit_schedules(f,keys,visited,budget,emit):
    """Incumbent lexical Boolean leaves, with exact charged UNSAT blocks.

    Only a definitive owner UNSAT on a partial assignment excludes its
    completions. An unresolved partial query falls back to the ordinary
    leaf checks for that entire block. No new grants or solver mutations.
    """
    from mastra.families import Held
    n=len(keys);stack=[((),True)]
    while stack:
        bits,prune=stack.pop()
        if visited>=budget:return visited,'UNSEARCHED_SCHEDULE_BUDGET'
        remaining=n-len(bits)
        # Small residual blocks use the original leaf traversal; avoid
        # extra solver queries where prefix pruning cannot pay for itself.
        if prune and remaining>=4 and bits:
            try:possible=f._sat(*(f.choices[k]==b for k,b in zip(keys,bits)))
            except Held:prune=False
            else:
                if not possible:
                    room=budget-visited
                    if remaining>=room.bit_length():return budget,'UNSEARCHED_SCHEDULE_BUDGET'
                    block=1<<remaining
                    visited+=block
                    continue
        if remaining:
            stack.append((bits+(True,),prune));stack.append((bits+(False,),prune))
            continue
        visited+=1
        try:feasible=f._sat(*(f.choices[k]==b for k,b in zip(keys,bits)))
        except Held:return visited,'UNSEARCHED_OWNER_HOLD'
        if feasible:emit(tuple(k for k,b in zip(keys,bits) if b))
    return visited,None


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
        def emit(chosen):
            from C120_FORMATION_LIFECYCLE import lifecycle
            life,roster,_,_,_,_,_=lifecycle(parent,field,decode(p.packet))
            e=_episode(f,chosen,parent.origins,parent.history,parent.assumption_ids+(key(p.packet),),
                       claims,relations,lineage,roster,life)
            result.append((e,f))
        visited,state=_visit_schedules(f,keys,visited,schedule_budget,emit)
        if state is not None:return Advance(state,(),visited,tuple(held))
    require(parent in admitted and all(p in admitted for p in proposals),'proposal admission revoked')
    return Advance('COMPLETE_BOUNDED_MODELED_SUCCESSORS',tuple(result),visited,tuple(held))
