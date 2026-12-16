def _course_paths(menus, continuity, visited, total, node_budget, course_budget):
    """Prune impossible prefixes while charging every original product leaf.

    Inputs are the validated stage menus in incumbent traversal order, with
    rows (tick, roles, activity). Neither denied nor unresolved access is
    filtered here. Only chronology and explicit bearer continuity prune.
    """
    if any(not menu for menu in menus):return (),visited,total,False
    n=len(menus)
    # Public prepare requires at least one stage. Preserve product's empty
    # tuple semantics nevertheless, including the two original budgets.
    if not n:
        if visited>=node_budget:return (),visited,total,True
        visited+=1
        if total>=course_budget:return (),visited,total,True
        return ((),),visited,total+1,False
    suffix=[1]*(n+1)
    for j in range(n-1,-1,-1):suffix[j]=min(node_budget+1,len(menus[j])*suffix[j+1])
    rows=tuple(tuple((tick,dict(roles),key) for tick,roles,key in menu) for menu in menus)
    checks=[[] for _ in menus]
    for c in continuity:checks[c.later].append(c)
    # Iterative depth-first traversal, same order as itertools.product.
    cursor=[0]*n;chosen=[None]*n;depth=0;paths=[];seen=set()
    while depth>=0:
        if cursor[depth]>=len(rows[depth]):
            cursor[depth]=0;depth-=1
            if depth>=0:cursor[depth]+=1
            continue
        if visited>=node_budget:return (),visited,total,True
        tick,roles,key=rows[depth][cursor[depth]]
        if ((depth and chosen[depth-1][0]>=tick) or
                any((chosen[c.earlier][1][c.earlier_role]==roles[c.later_role])!=c.same
                    for c in checks[depth])):
            block=suffix[depth+1]
            if block>node_budget-visited:return (),node_budget,total,True
            visited+=block;cursor[depth]+=1;continue
        chosen[depth]=(tick,roles,key)
        if depth+1<n:
            depth+=1;continue
        visited+=1
        path=tuple(x[2] for x in chosen)
        if path not in seen:
            if total>=course_budget:return (),visited,total,True
            seen.add(path);paths.append(path);total+=1
        cursor[depth]+=1
    return tuple(paths),visited,total,False


