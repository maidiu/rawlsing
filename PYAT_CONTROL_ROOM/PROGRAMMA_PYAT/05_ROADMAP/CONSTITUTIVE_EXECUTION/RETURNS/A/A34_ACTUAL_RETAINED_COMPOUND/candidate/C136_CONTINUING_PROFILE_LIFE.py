"""C136: multi-period conditional historical life paths.

Reuse C129 local profile staffing once per cut and C133 actual F7/material
comparison at adjacent cuts. Compose C134 exact pair witnesses without
choosing a biography. The same middle-cut schedule/table witness must
survive both adjoining edges. Separate waves are never a common cohort.
"""
from dataclasses import dataclass
from C115_BECOMING_FORMATIONS import require

@dataclass(frozen=True)
class Plan:
    rules: tuple  # ordered adjacent C134 TransitionRule
    warrant: str

@dataclass(frozen=True)
class Path:
    # Each node binds local episode, field scope, C6 entrance and full profile.
    nodes: tuple
    staffings: tuple  # exact local alternatives at each node
    transitions: tuple
    grade: str
    probability: None=None
    chronology: tuple=()  # exact adjacent date grades; distinct from local staffing

    @property
    def dated_progression(self):
        return (len(self.chronology)==len(self.transitions)>0
                and all(x=='QUALIFIED_FORWARD_DATE_ORDER' for x in self.chronology))

@dataclass(frozen=True)
class Reading:
    plan: Plan
    pairs: tuple
    paths: tuple
    stopped: tuple
    visited: int
    state: str
    individual_transition: None=None
    trajectory_probability: None=None
    selected: None=None
    actor_state_transition: None=None

def _node(w,earlier):
    t=w.material
    return ((t.predecessor,t.left_scope,w.earlier_packet,w.earlier_profile) if earlier
            else (t.successor,t.right_scope,w.later_packet,w.later_profile))

def _grade(staffings):
    return ('ALL_LOCAL_PATHS_QUALIFIED' if all(any(w.qualified_without_unresolved_history for w in rows)
                                            for rows in staffings)
            else 'CONDITIONAL_HISTORY_UNRESOLVED')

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
                  row.lifetime_burdens,row.qualified_without_unresolved_history,
                  getattr(row,'material_history',())]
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
    if any(p.state=='CONTRADICTED_DATED_FORWARD_SUCCESSION' for p in pairs):
        return Reading(plan,pairs,(),(),0,'CONTRADICTED_DATED_LIFE_PATH')
    if any(p.state!='COMPLETE_BOUNDED_HYPOTHETICAL_PROFILE_PATHS' for p in pairs):
        return Reading(plan,pairs,(),(),0,'HELD_INCOMPLETE_ADJACENT_PATHS')
    active=[];stopped=[];visited=0
    for w in pairs[0].witnesses:
        require(w.earlier_staffing and w.later_staffing,'empty local pairing witness')
        if len(active)>=path_budget:return Reading(plan,pairs,(),(),visited,'HELD_PATH_BUDGET')
        local=(w.earlier_staffing,w.later_staffing)
        active.append(Path((_node(w,True),_node(w,False)),local,(w.material,),_grade(local),
                           chronology=(getattr(w,'chronology','UNRESOLVED_TIME_GEOMETRY'),)))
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
                q=Path((*path.nodes,_node(w,False)),local,(*path.transitions,w.material),_grade(local),
                       chronology=(*path.chronology,getattr(w,'chronology','UNRESOLVED_TIME_GEOMETRY')))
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

def read(studies,findings,plan,*,admitted,entrances,registries,profile_limits=None,
         pair_budget=65536,join_budget=65536,path_budget=4096):
    from C134_PROFILE_TEMPORAL_PATH import _validate_rule,_join
    from C133_TEMPORAL_FORMATION_RECIPIENT import _read as adjacent
    from C129_FORWARD_PROFILE_STAFFING import read as local
    from C35_TARGET_FAMILY import capture
    from mastra import recipient as r
    require(type(plan) is Plan and plan in admitted and plan.warrant and type(plan.rules) is tuple
            and 2<=len(plan.rules)<=7 and type(studies) is tuple and type(findings) is tuple
            and len(studies)==len(findings)==len(plan.rules)+1
            and type(registries) is tuple and len(registries)==len(plan.rules)
            and all(type(n) is int and n>0 for n in (pair_budget,join_budget,path_budget)),
            'unadmitted bounded multi-period history')
    rules=plan.rules
    bound=tuple(_validate_rule(rule,admitted,pair_budget) for rule in rules)
    require(all(rules[i].temporal_plan.right==rules[i+1].temporal_plan.left
                and bound[i][1]==bound[i+1][0] and rules[i].bearer==rules[i+1].bearer
                for i in range(len(rules)-1)),'discontinuous middle material or local evidence')
    profiles=(bound[0][0],*(b[1] for b in bound))
    require(len({id(s) for s in studies})==len(studies)
            and all(a.snapshot.basis!=b.snapshot.basis for i,a in enumerate(profiles) for b in profiles[i+1:]),
            'repeated source cut cannot masquerade as independent wave')
    calls=tuple(s.calls for s in studies)
    def live():
        require(plan in admitted and tuple(s.calls for s in studies)==calls
                and all(q in admitted and capture(s)==q.snapshot for q,s in zip(profiles,studies))
                and all(rule in admitted for rule in rules),'changed life path source or admission')
        for s,f in zip(studies,findings):r._resolve(s,f)
    live()
    # Actual owner local operation exactly once per source cut. No retained
    # result survives this call as a source-currentness cache.
    local_results=tuple(local(s,f,q,admitted=admitted,entrances=entrances,**(profile_limits or {}))
                        for s,f,q in zip(studies,findings,profiles))
    pairs=[]
    for i,(rule,registry) in enumerate(zip(rules,registries)):
        base=adjacent(studies[i],studies[i+1],findings[i],findings[i+1],rule.temporal_plan,
                      admitted=admitted,entrances=entrances,registry=registry,
                      profile_plans=bound[i],_local_profiles=local_results[i:i+2])
        pairs.append(_join(base,rule,budget=pair_budget))
    out=_chain(plan,tuple(pairs),join_budget=join_budget,path_budget=path_budget)
    live()
    return out
