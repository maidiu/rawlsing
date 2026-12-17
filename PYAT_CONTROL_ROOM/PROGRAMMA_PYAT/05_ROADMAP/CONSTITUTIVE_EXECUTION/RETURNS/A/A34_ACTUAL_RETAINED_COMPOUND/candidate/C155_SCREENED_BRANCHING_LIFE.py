"""C155: continue independently screened accounts across actual C139 life paths.

The branch forest owns physical history, temporal comparison and local C6
staffing; C143 owns compound screening. A missing or revoked scientific
association is not a material transition or a reason to discard a biography.
"""
from dataclasses import dataclass
from C115_BECOMING_FORMATIONS import require
from C139_BRANCHING_PROFILE_LIFE import _topology,read as forest_read
from C143_SCREENED_FORMATION_RECIPIENT import Request,_validate,_prepare,_associate

@dataclass(frozen=True)
class Binding:
    cut: int
    index: int
    request: Request

@dataclass(frozen=True)
class NodeEvidence:
    cut: int
    index: int
    episode: str
    state: str
    screened_episode_index: int | None=None
    witness_indices: tuple=()

@dataclass(frozen=True)
class PathEvidence:
    leaf: int
    path: int
    stopped: bool
    nodes: tuple[NodeEvidence,...]
    state: str

@dataclass(frozen=True)
class Reading:
    forest: object
    screens: tuple
    paths: tuple[PathEvidence,...]
    state: str
    selected: None=None
    trajectory_probability: None=None
    actor_state_transition: None=None

def _bindings(plan,bindings,admitted,local_budget):
    incoming=_topology(plan,local_budget)
    require(type(bindings) is tuple and type(admitted) is tuple and plan in admitted
            and len(bindings)<=local_budget,'unadmitted bounded compound forest')
    out={}
    for b in bindings:
        require(type(b) is Binding and b in admitted and type(b.cut) is int
                and 1<=b.cut<len(plan.layers) and type(b.index) is int
                and 0<=b.index<len(plan.layers[b.cut])
                and (b.cut,b.index) not in out,'duplicate or unbound branch screen')
        edge=incoming[b.cut-1][b.index]
        q=b.request
        require(_validate(q,admitted)==plan.layers[b.cut][b.index].demand.history
                and q.recipient==plan.layers[b.cut][b.index]
                and q.origin.history==plan.layers[b.cut-1][edge.left].demand.history
                and q.origin.snapshot==plan.layers[b.cut-1][edge.left].snapshot
                and q.stage.parent_id==edge.parent,
                'screen does not belong to exact adjacent conditional branch')
        out[b.cut,b.index]=b
    return out

def _project(forest,screens,*,evidence_budget):
    """Attach indexed exact witnesses; never multiply accounts by staffings.

    A screen belongs to a particular edge, not to an episode ID globally.
    C136 stopped paths retain the prefix that actually had support.
    """
    require(type(evidence_budget) is int and evidence_budget>0,
            'bounded screened path projection required')
    maps={}
    for k,row in screens.items():
        require(row.local is None or row.local is forest.locals[k[0]][k[1]],
                'screen did not reuse exact local profile read')
        by_episode={e.episode:(i,e) for i,e in enumerate(row.episodes)}
        require(len(by_episode)==len(row.episodes),'duplicate screened episode')
        maps[k]=by_episode
    out=[];visited=0
    for li,leaf in enumerate(forest.leaves):
        paths=tuple((False,i,p) for i,p in enumerate(leaf.chain.paths))+tuple(
            (True,i,p) for i,(_,p,_) in enumerate(leaf.chain.stopped))
        for stopped,pi,path in paths:
            require(len(path.nodes)==len(path.staffings)<=len(leaf.route),
                    'changed continuing path geometry')
            rows=[]
            for cut,(node,staff) in enumerate(zip(path.nodes,path.staffings)):
                visited+=1
                if visited>evidence_budget:return (), 'HELD_SCREENED_PATH_EVIDENCE_BUDGET'
                idx=leaf.route[cut];k=(cut,idx);eid,scope,packet,profile=node
                require(staff and all(w.episode==eid for w in staff),
                        'changed historical path witness')
                if k not in screens:
                    rows.append(NodeEvidence(cut,idx,eid,'UNSEARCHED_NO_COMPOUND_SCREEN'))
                    continue
                screen=screens[k]
                if eid not in maps[k]:
                    require(not screen.episodes and screen.state.startswith('HELD_'),
                            'screen omitted exact traversed episode')
                    rows.append(NodeEvidence(cut,idx,eid,'HELD_COMPOUND_SCREEN'))
                    continue
                i,e=maps[k][eid]
                require(e.scope==scope,'screened episode scope changed on path')
                matched=[]
                for j,indices in e.profile_witnesses:
                    p=screen.local.profiles[j]
                    if (p.scope,p.entrance_ref,p.profile)!=(scope,packet,profile):
                        continue
                    js=tuple(n for n in indices if p.witnesses[n] in staff)
                    if js:matched.append((j,js))
                require(matched and all(any(screen.local.profiles[j].witnesses[n]==w
                            for j,js in matched for n in js) for w in staff),
                        'screened profile witness absent from exact traversed path')
                state=('COMPOUND_SCREEN_RETAINED' if screen.state=='COMPLETE_BOUNDED_SCREENED_PROFILE_READ'
                       else 'PARTIAL_COMPOUND_SCREEN_RETAINED')
                rows.append(NodeEvidence(cut,idx,eid,state,i,tuple(matched)))
            out.append(PathEvidence(li,pi,stopped,tuple(rows),
                'ALL_OFFERED_SUCCESSOR_SCREENS_RETAINED' if all(
                    v.state=='COMPOUND_SCREEN_RETAINED' for v in rows[1:])
                else 'PARTIAL_OR_HELD_SUCCESSOR_SCREENING'))
    return tuple(out),'COMPLETE_BOUNDED_PATH_EVIDENCE'

def read(studies,findings,plan,*,bindings,admitted,entrances,registries,
         local_budget=64,pair_budget=65536,join_budget=65536,path_budget=4096,
         evidence_budget=65536,profile_limits=None):
    from C35_TARGET_FAMILY import capture
    from mastra import recipient as r
    bound=_bindings(plan,bindings,admitted,local_budget)
    require(type(studies) is tuple and type(findings) is tuple
            and len(studies)==len(findings)==len(plan.layers)
            and type(evidence_budget) is int and evidence_budget>0,
            'invalid screened forest source cuts')
    calls=tuple(s.calls for s in studies)
    def live():
        require(_bindings(plan,bindings,admitted,local_budget)==bound
                and tuple(s.calls for s in studies)==calls
                and all(capture(s)==layer[0].snapshot for s,layer in zip(studies,plan.layers)),
                'changed screened forest source or admission')
        for s,f in zip(studies,findings):r._resolve(s,f)
    live()
    forest=forest_read(studies,findings,plan,admitted=admitted,entrances=entrances,
                       registries=registries,local_budget=local_budget,pair_budget=pair_budget,
                       join_budget=join_budget,path_budget=path_budget,profile_limits=profile_limits)
    screens={};guards=[]
    for (cut,idx),b in bound.items():
        result,guard=_prepare(studies[cut-1],studies[cut],findings[cut],b.request,admitted)
        local=None if result.candidate_history is None else forest.locals[cut][idx]
        screens[cut,idx]=_associate(b.request,result,local)
        guards.append(guard)
    paths,state=_project(forest,screens,evidence_budget=evidence_budget)
    for guard in guards:guard()
    live()
    return Reading(forest,tuple(screens.items()),paths,state)
