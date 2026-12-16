def _cold_middle_matches(options,rows,room):
    for j,w in enumerate(options):
        if j>=room:break
        common=tuple(x for x in rows if x in w.earlier_staffing)
        if common:yield j,common


class _MiddleIndex:
    """Exact local witness relation; foreign/unhashable values use cold equality.

    No local source admission or witness is manufactured by this index.  It
    indexes only the already admitted pair's same-cut staffing alternatives.
    """
    def __init__(self,options,budget):
        self.options=options
        self.budget=budget
        self.members=None
        self.postings={}
        self.ids={}
        self.memo={}
        self.row_ids={}
        try:
            from C129_FORWARD_PROFILE_STAFFING import Witness
        except ImportError:
            return
        self.kind=Witness
        members=[]
        # Shared stage-wide allowance, independent of logical charges.
        for j,w in enumerate(options):
            ids=self._ids(w.earlier_staffing)
            if ids is None or len(ids)>self.budget[0]:
                self.postings.clear();self.ids.clear();self.memo.clear();self.row_ids.clear()
                return
            self.budget[0]-=len(ids)
            keys=frozenset(ids)
            members.append(keys)
            for k in keys:self.postings.setdefault(k,[]).append(j)
        self.members=tuple(members)

    def _ids(self,rows):
        from fractions import Fraction
        if type(rows) is not tuple:return None
        old=self.memo.get(id(rows))
        if old is not None and old[0] is rows:return old[1]
        if len(rows)>self.budget[0]:return None
        self.budget[0]-=len(rows)
        ids=[]
        for row in rows:
            if type(row) is not self.kind:return None
            pin=self.row_ids.get(id(row))
            if pin is not None and pin[0] is row:
                ids.append(pin[1]);continue
            # C129's frozen record has exact immutable, value-semantic
            # coordinates. Do not assume that arbitrary foreign carriers
            # have lawful hash/equality or immutable descendants.
            todo=[row.episode,row.table,row.schedule,row.current_unresolved,
                  row.earlier_unresolved,row.access_contingent,row.recipe_state,
                  row.lifetime_burdens,row.qualified_without_unresolved_history]
            while todo:
                if not self.budget[0]:return None
                self.budget[0]-=1
                v=todo.pop()
                if v is None or type(v) in (str,bool,int,Fraction):continue
                if type(v) is tuple:todo.extend(v)
                else:return None
            k=self.ids.setdefault(row,len(self.ids))
            self.row_ids[id(row)]=(row,k);ids.append(k)
        result=tuple(ids)
        if len(self.memo)<4096:self.memo[id(rows)]=(rows,result)
        return result

    def matches(self,rows,room):
        if self.members is not None:
            ids=self._ids(rows)
            if ids is not None:
                # Posting union gives only those options with an exact shared
                # witness, in original option order; duplicate rows on the
                # left remain duplicate and ordered in the returned common.
                hits=set()
                for k in set(ids):hits.update(self.postings.get(k,()))
                for j in sorted(hits):
                    if j>=room:break
                    yield j,tuple(x for x,k in zip(rows,ids) if k in self.members[j])
                return
        yield from _cold_middle_matches(self.options,rows,room)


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
        updated=[];middle={};index_budget=[1048576];uses=None
        for path in active:
            continued=False
            options=index.get(path.nodes[-1],())
            key=path.nodes[-1]
            if options and visited>=join_budget:
                return Reading(plan,pairs,(),(),visited,'HELD_MIDDLE_WITNESS_BUDGET')
            rows=path.staffings[-1];room=join_budget-visited
            # Index only repeated, nontrivial groups. Small shared local
            # families are cheaper to compare directly than to normalize.
            matcher=None
            if len(options)>=8 and type(rows) is tuple and len(rows)>=4:
                if uses is None:
                    uses={}
                    for p in active:uses[p.nodes[-1]]=uses.get(p.nodes[-1],0)+1
                if uses[key]>=2:
                    if key in middle:matcher=middle[key]
                    elif len(middle)<4096 and index_budget[0]:
                        matcher=middle[key]=_MiddleIndex(options,index_budget)
            matches=(_cold_middle_matches(options,rows,room) if matcher is None
                     else matcher.matches(rows,room))
            consumed=0
            for j,common in matches:
                charge=j+1-consumed
                if charge>join_budget-visited:
                    return Reading(plan,pairs,(),(),join_budget,'HELD_MIDDLE_WITNESS_BUDGET')
                visited+=charge;consumed=j+1
                w=options[j]
                local=(*path.staffings[:-1],common,w.later_staffing)
                q=Path((*path.nodes,_node(w,False)),local,(*path.transitions,w.material),_grade(local))
                if len(updated)>=path_budget:return Reading(plan,pairs,(),(),visited,'HELD_PATH_BUDGET')
                updated.append(q);continued=True
            charge=len(options)-consumed
            if charge>join_budget-visited:
                return Reading(plan,pairs,(),(),join_budget,'HELD_MIDDLE_WITNESS_BUDGET')
            visited+=charge
            if not continued:
                if len(stopped)>=path_budget:return Reading(plan,pairs,(),(),visited,'HELD_PATH_BUDGET')
                stopped.append((i,path,'INCOMPATIBLE_SHARED_CUT_WITNESS' if options else 'NO_CONTINUING_LOCAL_PATH'))
        active=updated
    return Reading(plan,pairs,tuple(active),tuple(stopped),visited,'COMPLETE_BOUNDED_CONDITIONAL_LIFE_PATHS')
