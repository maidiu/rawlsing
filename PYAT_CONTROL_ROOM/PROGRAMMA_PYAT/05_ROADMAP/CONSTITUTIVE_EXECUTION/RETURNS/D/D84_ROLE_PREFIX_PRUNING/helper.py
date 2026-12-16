def _role_rows(roles, menus, distinct, constraints, visited, node_budget):
    """Yield qualified role assignments in product order with exact leaf charges.

    Prefix projections are derived from each explicit allowed relation, not
    from an assumed joint relation. Full rows still satisfy every constraint.
    A final sentinel returns the incumbent logical count and cutoff state.
    """
    if any(not menu for menu in menus):
        yield None,visited,False;return
    canonical=(all(type(r) is str for r in roles) and
               all(type(a.bearer) is str for menu in menus for a in menu) and
               all(type(v) is str for c in constraints for row in c.allowed for v in row))
    # Preserve the equality-only incumbent path for noncanonical inputs.
    if not canonical or not roles:
        for chosen in product(*menus):
            if visited>=node_budget:
                yield None,visited,True;return
            visited+=1;values=dict(zip(roles,(a.bearer for a in chosen)))
            if any(values[a]==values[b] for a,b in distinct) or any(tuple(values[r] for r in c.roles) not in c.allowed for c in constraints):continue
            yield chosen,visited,False
        yield None,visited,False;return
    n=len(roles);positions={r:i for i,r in enumerate(roles)}
    conflicts=[[] for _ in roles];relations=[[] for _ in roles]
    for a,b in distinct:
        i,j=sorted((positions[a],positions[b]));conflicts[j].append(i)
    for c in constraints:
        order=sorted((positions[r],j) for j,r in enumerate(c.roles))
        for k,(depth,_) in enumerate(order,1):
            indices=tuple(i for i,_ in order[:k])
            projection={tuple(row[j] for _,j in order[:k]) for row in c.allowed}
            relations[depth].append((indices,projection))
    suffix=[1]*(n+1)
    for i in range(n-1,-1,-1):suffix[i]=min(node_budget+1,len(menus[i])*suffix[i+1])
    cursor=[0]*n;chosen=[None]*n;values=[None]*n;depth=0
    while depth>=0:
        if cursor[depth]>=len(menus[depth]):
            cursor[depth]=0;depth-=1
            if depth>=0:cursor[depth]+=1
            continue
        if visited>=node_budget:
            yield None,visited,True;return
        a=menus[depth][cursor[depth]];chosen[depth]=a;values[depth]=a.bearer
        if (any(values[i]==a.bearer for i in conflicts[depth]) or
                any(tuple(values[i] for i in ix) not in allowed for ix,allowed in relations[depth])):
            block=suffix[depth+1]
            if block>node_budget-visited:
                yield None,node_budget,True;return
            visited+=block;cursor[depth]+=1;continue
        if depth+1<n:
            depth+=1;continue
        visited+=1
        yield tuple(chosen),visited,False
        cursor[depth]+=1
    yield None,visited,False


