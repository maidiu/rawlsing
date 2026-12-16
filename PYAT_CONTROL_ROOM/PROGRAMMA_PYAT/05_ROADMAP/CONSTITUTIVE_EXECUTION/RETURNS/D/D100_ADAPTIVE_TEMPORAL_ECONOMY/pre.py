def _chain(plan,pairs,*,join_budget,path_budget):
    """Join on an exact middle witness, not merely a compatible pair of labels.

    Every retained witness is an existential staffing possibility. Multiple
    independent wave tables are never multiplied or given probability.
    """
    require(type(pairs) is tuple and len(pairs)==len(plan.rules)>=2
            and all(type(n) is int and n>0 for n in (join_budget,path_budget)),
            'bounded multi-period continuation required')
    if any(p.state!='COMPLETE_BOUNDED_HYPOTHETICAL_PROFILE_PATHS' for p in pairs):
        return Reading(plan,pairs,(),(),0,'HELD_INCOMPLETE_ADJACENT_PATHS')
    active=[];stopped=[];visited=0
    for w in pairs[0].witnesses:
        require(w.earlier_staffing and w.later_staffing,'empty local pairing witness')
        if len(active)>=path_budget:return Reading(plan,pairs,(),(),visited,'HELD_PATH_BUDGET')
        local=(w.earlier_staffing,w.later_staffing)
        active.append(Path((_node(w,True),_node(w,False)),local,(w.material,),_grade(local)))
    for i,pair in enumerate(pairs[1:],1):
        index={}
        for w in pair.witnesses:
            require(w.earlier_staffing and w.later_staffing,'empty local pairing witness')
            index.setdefault(_node(w,True),[]).append(w)
        updated=[]
        for path in active:
            continued=False
            options=index.get(path.nodes[-1],())
            for w in options:
                if visited>=join_budget:
                    return Reading(plan,pairs,(),(),visited,'HELD_MIDDLE_WITNESS_BUDGET')
                visited+=1
                # Same exact table/schedule/episode and uncertainty, not
                # merely equal profile values or overlapping support counts.
                common=tuple(x for x in path.staffings[-1] if x in w.earlier_staffing)
                if not common:continue
                local=(*path.staffings[:-1],common,w.later_staffing)
                q=Path((*path.nodes,_node(w,False)),local,(*path.transitions,w.material),_grade(local))
                if len(updated)>=path_budget:return Reading(plan,pairs,(),(),visited,'HELD_PATH_BUDGET')
                updated.append(q);continued=True
            if not continued:
                if len(stopped)>=path_budget:return Reading(plan,pairs,(),(),visited,'HELD_PATH_BUDGET')
                stopped.append((i,path,'INCOMPATIBLE_SHARED_CUT_WITNESS' if options else 'NO_CONTINUING_LOCAL_PATH'))
        active=updated
    return Reading(plan,pairs,tuple(active),tuple(stopped),visited,'COMPLETE_BOUNDED_CONDITIONAL_LIFE_PATHS')
