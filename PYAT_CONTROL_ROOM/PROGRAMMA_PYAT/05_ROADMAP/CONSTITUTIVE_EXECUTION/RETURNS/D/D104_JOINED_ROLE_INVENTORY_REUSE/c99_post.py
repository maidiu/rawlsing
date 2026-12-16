def prepare(s,*,admitted,history_limits=None,lineage_limits=None,node_budget=100000,course_budget=4096):
    return _prepare_inventory(s,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits,
                              node_budget=node_budget,course_budget=course_budget)[0]


def _prepare_inventory(s,*,admitted,history_limits=None,lineage_limits=None,node_budget=100000,course_budget=4096):
    if (type(s) is not Search or s not in admitted or not s.warrant or not s.needs or type(s.root) is not JoinIntent
            or not all(_nat(n) and n for n in (node_budget,course_budget))
            or any(x not in admitted for x in source_dependencies(s))):
        raise DiscoveryHold('unadmitted interinstitutional reproduction search')
    templates,inventory=role_inventory(s.root,admitted=admitted,history_limits=history_limits,lineage_limits=lineage_limits)
    if len({n.key for n in s.needs})!=len(s.needs):raise DiscoveryHold('duplicate interinstitutional need')
    menus=[]
    for n in s.needs:
        if type(n) is not Need or not n.key or not n.bearer or not n.warrant or not n.stages:
            raise DiscoveryHold('invalid interinstitutional need')
        stage_menus=[]
        for st in n.stages:
            if (type(st) is not Stage or not st.warrant or type(st.first) is not int or type(st.last) is not int
                    or st.first>st.last or not st.alternatives or len(set(st.alternatives))!=len(st.alternatives)
                    or any((c,t) not in templates or r not in templates[c,t].roles for c,t,r in st.alternatives)):
                raise DiscoveryHold('unbound interinstitutional realization stage')
            stage_menus.append(tuple((tick,roles,key) for c,t,tick,roles,key in inventory if st.first<=tick<=st.last
                                and any((c,t)==(v,w) and dict(roles)[r]==n.bearer for v,w,r in st.alternatives)))
        if len(set(n.continuity))!=len(n.continuity) or any(type(c) is not Continuity or not c.warrant
                or not _nat(c.earlier) or not _nat(c.later) or not c.earlier<c.later<len(n.stages) or type(c.same) is not bool
                or any(c.earlier_role not in templates[v,t].roles for v,t,_ in n.stages[c.earlier].alternatives)
                or any(c.later_role not in templates[v,t].roles for v,t,_ in n.stages[c.later].alternatives)
                for c in n.continuity):raise DiscoveryHold('unbound interinstitutional bearer continuity')
        menus.append(stage_menus)
    rows=[];absent=[];visited=total=0;token=digest(s)
    def finish(state):
        return Prepared(s,tuple(rows) if state!='UNSEARCHED' else (),tuple(absent) if state!='UNSEARCHED' else (),
                        visited,node_budget,course_budget,state),(templates,inventory)
    for n,stage_menus in zip(s.needs,menus):
        paths,visited,total,held=_course_paths(stage_menus,n.continuity,visited,total,node_budget,course_budget)
        if held:return finish('UNSEARCHED')
        if not paths:absent.append(n.key)
        rows.append(Claim(n.key,n.bearer,tuple(paths),'derived independent interinstitutional course:'+token+':'+digest(n)))
    if any(x not in admitted for x in source_dependencies(s)):raise DiscoveryHold('interinstitutional need admission changed')
    return finish('COMPLETE_BOUNDED_REPRODUCTIVE_COURSES')
