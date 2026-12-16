def prepare(search,*,admitted,group_budget=100000,node_budget=100000,family_budget=4096):
    from C67_MATERIAL_DISCOVERY import _admission_contains
    contains=_admission_contains(admitted)
    if (type(search) is not Search or search not in admitted or not all((search.site,search.correspondence,
            search.product_warrant,search.warrant)) or len(search.epochs)<2
            or len(search.adjacent)!=len(search.epochs)-1 or not _nat(search.max_changes)
            or not all(_nat(n) and n for n in (group_budget,node_budget,family_budget))):
        raise DiscoveryHold('unadmitted lineage search or invalid budget')
    epochs=search.epochs
    if (any(type(e) is not Epoch or e.material.site!=search.site or type(e.tick) is not int or not e.warrant for e in epochs)
            or any(a.tick>=b.tick for a,b in zip(epochs,epochs[1:]))
            or any(not contains(x) for x in source_dependencies(search))):
        raise DiscoveryHold('unadmitted or mismatched historical source')
    from C67_MATERIAL_DISCOVERY import _LocalDigest
    local_digest=_LocalDigest()
    visited_groups=visited_nodes=0
    def finish(state,rows=()):return Prepared(search,tuple(rows),visited_groups,visited_nodes,state)
    def charge_group():
        nonlocal visited_groups
        if visited_groups>=group_budget:raise _Bound()
        visited_groups+=1
    def charge_node():
        nonlocal visited_nodes
        if visited_nodes>=node_budget:raise _Bound()
        visited_nodes+=1
    # Validate all menus/facts before any early bounded defeat or cutoff.
    prepared=[]
    for a,old,new in zip(search.adjacent,epochs,epochs[1:]):
        if (type(a) is not Adjacent or (a.before,a.after)!=(old.tick,new.tick) or not a.warrant
                or len(a.menus)!=len(KINDS) or {m.kind for m in a.menus}!=set(KINDS)
                or len({f.key for f in (*a.groups,*a.boundaries)})!=len(a.groups)+len(a.boundaries)):
            raise DiscoveryHold('unbound adjacent lineage evidence')
        ov,nv=_vocabulary(old),_vocabulary(new);menus={m.kind:m for m in a.menus}
        def member(x,k):
            return type(x) is Member and x.side in ('before','after') and x.key in (ov if x.side=='before' else nv)[k]
        for k,m in menus.items():
            if (type(m) is not Menu or not m.warrant or not all(_nat(n) and n for n in (m.max_before,m.max_after))
                    or type(m.joint_boundary) is not bool or len(set(m.links))!=len(m.links)
                    or any(type(v) is not tuple or len(v)!=2 or v[0] not in ov[k] or v[1] not in nv[k] for v in m.links)
                    or len(set(m.retire))!=len(m.retire) or len(set(m.emerge))!=len(m.emerge)
                    or not set(m.retire)<=ov[k] or not set(m.emerge)<=nv[k]):
                raise DiscoveryHold('unadmitted or invalid bounded lineage menu')
        for f in a.groups:
            if (type(f) is not GroupFact or not all((f.key,f.receipt,f.warrant)) or f.kind not in KINDS
                    or not member(f.left,f.kind) or not member(f.right,f.kind) or f.left==f.right
                    or type(f.together) is not bool):raise DiscoveryHold('unbound independent co-lineage evidence')
        for f in a.boundaries:
            if (type(f) is not BoundaryFact or not all((f.key,f.receipt,f.warrant)) or f.kind not in KINDS
                    or not member(f.item,f.kind) or type(f.has_opposite) is not bool):
                raise DiscoveryHold('unbound independent boundary evidence')
        prepared.append((a,old,new,ov,nv,menus))
    def namespace(a,old,new,k,left,right,m):
        # Positive co-membership cannot be split. Negative co-membership
        # cannot be in a group. Opposite-side presence must match its receipt.
        facts=tuple(f for f in a.groups if f.kind==k)
        boundary=tuple(f for f in a.boundaries if f.kind==k)
        links=set(m.links);items=tuple(Member('before',v) for v in sorted(left))+tuple(Member('after',v) for v in sorted(right))
        ix={x:i for i,x in enumerate(items)};groups=[];incident=[[] for _ in items]
        old_units={r.key:r.unit for r in old.material.resources};new_units={r.key:r.unit for r in new.material.resources}
        for nl in range(min(m.max_before,len(left))+1):
            for nr in range(min(m.max_after,len(right))+1):
                if nl+nr==0 or (not m.joint_boundary and (not nl or not nr) and nl+nr!=1):continue
                for l,r in product(combinations(sorted(left),nl),combinations(sorted(right),nr)):
                    charge_group()
                    if (not nr and not set(l)<=set(m.retire)) or (not nl and not set(r)<=set(m.emerge)):continue
                    if any((x,y) not in links for x,y in product(l,r)):continue
                    if k=='resources' and nl==nr==1 and old_units[l[0]]!=new_units[r[0]]:continue
                    members={Member('before',v) for v in l}|{Member('after',v) for v in r}
                    if any(((f.left in members)!=(f.right in members)) if f.together else
                           (f.left in members and f.right in members) for f in facts):continue
                    if any(f.item in members and f.has_opposite!=bool(r if f.item.side=='before' else l) for f in boundary):continue
                    mask=sum(1<<ix[v] for v in members);n=len(groups)
                    groups.append((mask,l,r))
                    for v in members:incident[ix[v]].append(n)
        rows=[];full=(1<<len(items))-1
        # Deterministic minimum remaining incidence branch, exact cover.
        # No inferred singleton births if there is no covering group.
        def visit(remaining,selected):
            charge_node()
            if not remaining:
                if len(rows)>=family_budget:raise _Bound()
                rows.append(tuple(sorted((groups[n][1],groups[n][2]) for n in selected)));return
            live=[(i,tuple(n for n in incident[i] if groups[n][0]&remaining==groups[n][0]))
                  for i in range(len(items)) if remaining&(1<<i)]
            _,opts=min(live,key=lambda x:(len(x[1]),x[0]))
            for n in opts:visit(remaining^groups[n][0],(*selected,n))
        visit(full,())
        token=local_digest(a)+':'+k
        return tuple(tuple(Lineage(l,r,'bounded candidate '+token) for l,r in row) for row in rows)
    try:
        sequences=[]
        for a,old,new,ov,nv,menus in prepared:
            families=tuple(namespace(a,old,new,k,ov[k],nv[k],menus[k]) for k in KINDS)
            if any(not v for v in families):return finish('NO_BOUNDED_LINEAGE')
            count=1
            for v in families:count*=len(v)
            if count>family_budget:raise _Bound()
            sequences.append(tuple(Continuity(a.before,a.after,*row,'bounded adjacent candidate '+local_digest(a)) for row in product(*families)))
        count=1
        for v in sequences:count*=len(v)
        if count>family_budget:raise _Bound()
        rows=tuple(HistoryIntent(search.site,epochs,search.max_changes,search.correspondence,
                    search.product_warrant,row) for row in product(*sequences))
        return finish('COMPLETE_BOUNDED_LINEAGE_MENU',rows)
    except _Bound:return finish('UNSEARCHED_LINEAGE')
