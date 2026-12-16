"""C139: branching continuation of independently modeled material lives.

C124 and C136 intentionally take an exact conditional material prefix.
This composition keeps multiple such prefixes alive, reuses actual local
C129 results and C133/C134 edges in one operation, and reports every
unoffered parent as unsearched, never as impossible or an observed history.
"""
from dataclasses import dataclass
from C115_BECOMING_FORMATIONS import require,episode_id
from C136_CONTINUING_PROFILE_LIFE import Plan as ChainPlan,_chain

@dataclass(frozen=True)
class Edge:
    left: int       # index in preceding layer
    right: int      # index in successor layer
    rule: object   # exact independently admitted C134 TransitionRule

    @property
    def parent(self):
        return self.rule.temporal_plan.right.demand.history.stages[-1].parent_id

@dataclass(frozen=True)
class Plan:
    layers: tuple  # tuple of tuples of C129 Plan; one root conditional family
    edges: tuple   # tuple of tuples of Edge; one incoming edge per later plan
    warrant: str

@dataclass(frozen=True)
class Leaf:
    route: tuple   # local plan index at each cut
    chain: object  # actual bounded C136 reading; no selected biography

@dataclass(frozen=True)
class Unsearched:
    cut: int
    plan_index: int
    episode: str
    scope: tuple
    state: str='UNSEARCHED_NO_CONTINUATION_PREMISE'

@dataclass(frozen=True)
class Reading:
    plan: Plan
    locals: tuple
    pairs: tuple
    leaves: tuple[Leaf,...]
    unsearched: tuple[Unsearched,...]
    pair_visits: int
    join_visits: int
    state: str
    selected: None=None
    trajectory_probability: None=None
    individual_transition: None=None
    actor_state_transition: None=None

def _topology(plan,local_budget):
    require(type(plan) is Plan and plan.warrant and type(plan.layers) is tuple
            and 3<=len(plan.layers)<=8 and type(plan.edges) is tuple
            and len(plan.edges)==len(plan.layers)-1
            and all(type(layer) is tuple and layer for layer in plan.layers)
            and len(plan.layers[0])==1 and type(local_budget) is int and local_budget>0,
            'invalid bounded branching formation plan')
    require(sum(map(len,plan.layers))<=local_budget,'local branch read budget')
    for layer in plan.layers:
        # Alternative histories have distinct exact historical prefixes.
        # Conflicting profile restrictions of the same prefix require a
        # distinct scientific/model inquiry, not duplicated material paths.
        histories=tuple(p.demand.history for p in layer)
        require(all(h not in histories[:i] for i,h in enumerate(histories)),
                'duplicate exact conditional history in a cut')
    incoming=[]
    for i,edges in enumerate(plan.edges):
        require(type(edges) is tuple and len(edges)==len(plan.layers[i+1]),
                'incomplete explicitly offered successor layer')
        used={};parents=set()
        for e in edges:
            require(type(e) is Edge and type(e.left) is int and type(e.right) is int
                    and 0<=e.left<len(plan.layers[i]) and 0<=e.right<len(plan.layers[i+1])
                    and e.right not in used and (e.left,e.parent) not in parents,
                    'ambiguous successor or repeated predecessor formation menu')
            a,b=plan.layers[i][e.left],plan.layers[i+1][e.right]
            require(e.rule.earlier_profile_plan==a and e.rule.later_profile_plan==b
                    and e.rule.temporal_plan.left.demand==a.demand
                    and e.rule.temporal_plan.right.demand==b.demand
                    and b.demand.history.root==a.demand.history.root
                    and b.demand.history.stages[:-1]==a.demand.history.stages
                    and len(b.demand.history.stages)==len(a.demand.history.stages)+1,
                    'changed exact historical parent or adjacent profile plan')
            used[e.right]=e;parents.add((e.left,e.parent))
        incoming.append(used)
    return tuple(incoming)

def _compose(plan,locals,pairs,*,join_budget,path_budget):
    """No owner access in this projection; only same-operation exact reads.

    A local episode without an independently offered next formation is
    explicitly unsearched. A terminal branch is not a sample or choice.
    """
    require(type(join_budget) is int and join_budget>0
            and type(path_budget) is int and path_budget>0,'invalid branch continuation budget')
    incoming=_topology(plan,sum(map(len,plan.layers)))
    require(len(locals)==len(plan.layers) and len(pairs)==len(plan.edges)
            and all(len(rows)==len(layer) for rows,layer in zip(locals,plan.layers))
            and all(len(rows)==len(edges) for rows,edges in zip(pairs,plan.edges)),
            'incomplete exact branch result family')
    pair_visits=sum(p.visited for rows in pairs for p in rows)
    unsearched=[];out=[];visited=0
    def finish(state,leaves=()):
        return Reading(plan,locals,pairs,leaves,tuple(unsearched),pair_visits,visited,state)
    for i,edges in enumerate(plan.edges):
        offered={}
        for e,p in zip(edges,pairs[i]):
            require(p.rule==e.rule and p.base.profile_readings[0] is locals[i][e.left]
                    and p.base.profile_readings[1] is locals[i+1][e.right],
                    'branch pairing did not reuse the exact local owner reads')
            offered.setdefault(e.left,set()).add(e.parent)
        for j,row in enumerate(locals[i]):
            family=row.base.family
            if family.state!='COMPLETE_BOUNDED_FORWARD_HISTORY':continue
            exact={episode_id(e):e for e in family.levels[-1]}
            require(len(exact)==len(family.levels[-1]) and offered.get(j,set())<=exact.keys(),
                    'offered branch parent absent from actual historical family')
            unsearched.extend(Unsearched(i,j,k,e.scope) for k,e in exact.items()
                              if k not in offered.get(j,set()))
    flat=tuple(p for rows in pairs for p in rows)
    if any(p.state=='CONTRADICTED_DATED_FORWARD_SUCCESSION' for p in flat):
        return finish('CONTRADICTED_DATED_LIFE_FOREST')
    if any(p.state!='COMPLETE_BOUNDED_HYPOTHETICAL_PROFILE_PATHS' for p in flat):
        return finish('HELD_INCOMPLETE_BRANCH_READ')
    # Every terminal plan has one exact admitted material prefix. Reuse
    # already computed pair operands instead of rerunning any source/local
    # reader. C136 remains sole common-witness chain operation.
    by_right=tuple({e.right:p for e,p in zip(es,ps)} for es,ps in zip(plan.edges,pairs))
    remaining=path_budget
    for j in range(len(plan.layers[-1])):
        route=[j];rules=[];reads=[]
        for i in range(len(incoming)-1,-1,-1):
            e=incoming[i][route[-1]]
            reads.append(by_right[i][e.right]);rules.append(e.rule);route.append(e.left)
        if visited>=join_budget or remaining<=0:return finish('HELD_GLOBAL_BRANCH_BUDGET')
        q=_chain(ChainPlan(tuple(reversed(rules)),plan.warrant),tuple(reversed(reads)),
                 join_budget=join_budget-visited,path_budget=remaining)
        visited+=q.visited
        if q.state!='COMPLETE_BOUNDED_CONDITIONAL_LIFE_PATHS':
            return finish('HELD_GLOBAL_BRANCH_BUDGET')
        remaining-=len(q.paths)+len(q.stopped)
        if remaining<0:return finish('HELD_GLOBAL_BRANCH_BUDGET')
        out.append(Leaf(tuple(reversed(route)),q))
    return finish('PARTIAL_UNSEARCHED_MATERIAL_FRONTIER' if unsearched
                  else 'COMPLETE_BOUNDED_OFFERED_FOREST',tuple(out))

def read(studies,findings,plan,*,admitted,entrances,registries,
         local_budget=64,pair_budget=65536,join_budget=65536,path_budget=4096,profile_limits=None):
    """Compose the actual existing formation/profile/F7 readers, not saved claims."""
    from C129_FORWARD_PROFILE_STAFFING import Plan as LocalPlan,read as local
    from C133_TEMPORAL_FORMATION_RECIPIENT import _read as adjacent
    from C134_PROFILE_TEMPORAL_PATH import _join,_validate_rule
    from C35_TARGET_FAMILY import capture
    from mastra import recipient as r
    require(type(admitted) is tuple and plan in admitted and type(studies) is tuple
            and type(findings) is tuple and type(registries) is tuple
            and all(type(n) is int and n>0 for n in (local_budget,pair_budget,join_budget,path_budget)),
            'unadmitted branching continuation')
    _topology(plan,local_budget)
    require(len(studies)==len(findings)==len(plan.layers)
            and len(registries)==len(plan.edges)
            and len({id(s) for s in studies})==len(studies),
            'independent source cuts required')
    calls=tuple(s.calls for s in studies)
    bases=[]
    for i,layer in enumerate(plan.layers):
        first=layer[0]
        def source(q):
            return (q.snapshot,q.source_axes,q.demand.source_query,q.demand.source_receipt,
                    q.demand.slice_ref,q.demand.position,q.demand.prefix,q.bearer,q.claim)
        require(all(type(q) is LocalPlan and q in admitted and source(q)==source(first)
                    for q in layer),'mixed source or claimant within a material branch layer')
        bases.append(first.snapshot.basis)
    require(all(b not in bases[:i] for i,b in enumerate(bases)),
            'repeated finite source cut')
    dates={}
    for i,edges in enumerate(plan.edges):
        for e in edges:
            bound=_validate_rule(e.rule,admitted,pair_budget)
            require(bound==(plan.layers[i][e.left],plan.layers[i+1][e.right]),
                    'changed adjacent profile plan')
            tp=e.rule.temporal_plan
            for j,phase,q in ((i,tp.left,bound[0]),(i+1,tp.right,bound[1])):
                require(phase in admitted and phase.demand==q.demand
                        and phase.snapshot==q.snapshot and phase.axes==q.source_axes
                        and (j not in dates or dates[j]==phase.time),
                        'inconsistent independently dated material cut')
                dates[j]=phase.time
            require(tp.temporal_profile==edges[0].rule.temporal_plan.temporal_profile
                    and tp.position_arity==edges[0].rule.temporal_plan.position_arity
                    and tp.population_ref==edges[0].rule.temporal_plan.population_ref,
                    'same-cut branch has a different empirical temporal hypothesis')
    def live():
        require(plan in admitted and tuple(s.calls for s in studies)==calls
                and all(capture(s)==layer[0].snapshot and all(q in admitted and q.snapshot==layer[0].snapshot for q in layer)
                        for s,layer in zip(studies,plan.layers))
                and all(e.rule in admitted for layer in plan.edges for e in layer),
                'changed branching source or model admission')
        for s,f in zip(studies,findings):r._resolve(s,f)
    live()
    locals=tuple(tuple(local(s,f,q,admitted=admitted,entrances=entrances,**(profile_limits or {}))
                       for q in layer)
                 for s,f,layer in zip(studies,findings,plan.layers))
    pairs=[];used=0
    for i,(edges,reg) in enumerate(zip(plan.edges,registries)):
        rows=[]
        for e in edges:
            if used>=pair_budget:
                live()
                return Reading(plan,locals,(*pairs,tuple(rows)),(),(),used,0,'HELD_GLOBAL_PAIR_BUDGET')
            q=(plan.layers[i][e.left],plan.layers[i+1][e.right])
            base=adjacent(studies[i],studies[i+1],findings[i],findings[i+1],e.rule.temporal_plan,
                        admitted=admitted,entrances=entrances,registry=reg,profile_plans=q,
                        _local_profiles=(locals[i][e.left],locals[i+1][e.right]))
            pair=_join(base,e.rule,budget=pair_budget-used);used+=pair.visited;rows.append(pair)
            if pair.state=='HELD_PAIRED_PROFILE_BUDGET':
                live()
                return Reading(plan,locals,(*pairs,tuple(rows)),(),(),used,0,'HELD_GLOBAL_PAIR_BUDGET')
        pairs.append(tuple(rows))
    out=_compose(plan,locals,tuple(pairs),join_budget=join_budget,path_budget=path_budget)
    live()
    return out
