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


