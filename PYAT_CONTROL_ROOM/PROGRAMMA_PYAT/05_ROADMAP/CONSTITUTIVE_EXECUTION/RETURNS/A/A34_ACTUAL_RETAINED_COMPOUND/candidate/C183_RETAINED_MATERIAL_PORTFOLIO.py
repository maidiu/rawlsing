"""Retain and continue multiple material histories through incumbent C173/C124.

This is a runtime collection of exact model offers and received continuation
results, not a second history solver or a selected/enacted world. Historical
replay and current branch availability are separate operations.
"""
from dataclasses import dataclass
from C115_BECOMING_FORMATIONS import require,episode_id
from C124_FORWARD_RECIPIENT import History,Stage,replay
from C173_MATERIAL_HISTORY_CONTINUATION import Frontier,_validate_frontier,_parents,_arguments,extend
from C170_MATERIAL_SEMANTIC_ORIGINATION import Conjecture,verify


@dataclass(frozen=True)
class Offer:
    frontier: Frontier
    conjecture: Conjecture
    snapshot: str
    warrant: str


@dataclass(frozen=True)
class Resolution:
    offer: Offer
    stage: Stage
    candidate: History | None
    material_state: str
    warrant: str


@dataclass(frozen=True)
class Portfolio:
    root: History
    events: tuple
    warrant: str


def _text(x):return type(x) is str and 0<len(x.strip())<=3000


def _offer(fabric,offer,admitted,frames):
    require(type(offer) is Offer and _text(offer.warrant) and offer.snapshot==fabric.snapshot_digest
            and type(offer.conjecture) is Conjecture and offer.conjecture in admitted,
            'unadmitted or stale portfolio conjecture')
    frontier=offer.frontier;contexts,prior_frames=_validate_frontier(fabric,frontier,admitted,frames)
    c=offer.conjecture;r=c.request;pid=r.plan.parent_id
    require(r.plan in frontier.plans and frontier.plans.index(r.plan)<frontier.preparation_budget
            and r.history==frontier.history and r.task==frontier.task,'unsearched or foreign portfolio request')
    args=_arguments(pid,contexts,prior_frames)
    require(r.science==args['science'] and r.structural==args['structural'],'changed portfolio scientific context')
    family,parents=_parents(frontier.history,admitted)
    require(family.state=='COMPLETE_BOUNDED_FORWARD_HISTORY' and pid in parents,'unsearched portfolio predecessor')
    parent,field=parents[pid]
    verify(parent,field,fabric,c,admitted=admitted,science_frames=args['science_frames'])
    return pid


def record_offer(fabric,frontier,conjecture,*,admitted,warrant,science_frames_by_parent=()):
    """Retain a candidate after real C170 origination; no new callback."""
    o=Offer(frontier,conjecture,fabric.snapshot_digest,warrant)
    _offer(fabric,o,admitted,science_frames_by_parent)
    return o  # independent portfolio admission still required


def record_resolution(fabric,offer,proposals,*,admitted,warrant,access_plans=None,
                      recipe_plans=None,science_frames_by_parent=()):
    require(type(offer) is Offer and offer in admitted and offer.snapshot==fabric.snapshot_digest
            and _text(warrant),'unadmitted resolution offer or changed evidence')
    result=extend(fabric,offer.frontier,offer.conjecture,proposals,admitted=admitted,
                  access_plans=access_plans,recipe_plans=recipe_plans,science_frames_by_parent=science_frames_by_parent)
    return Resolution(offer,result['stage'],result['candidate_history'],result['report']['material'].state,warrant)


def _frame(frame):
    require(type(frame) is tuple and len(frame)==3 and type(frame[1]) is tuple and type(frame[2]) is tuple,
            'exact historical fabric/admission/science frames required')
    return frame


def read(portfolio,frames,*,root_admitted,admitted,current_budget=32):
    """Replay immutable offers/receptions under their own evidence cuts.

    A previously constructed branch can remain historically retained even if
    its live material admission is withdrawn. Current replay is bounded and
    never fabricates an absence from an owner hold.
    """
    from C67_MATERIAL_DISCOVERY import DiscoveryHold
    from mastra.families import Held
    require(type(portfolio) is Portfolio and portfolio in admitted and _text(portfolio.warrant)
            and type(admitted) is tuple and type(root_admitted) is tuple
            and type(portfolio.root) is History and portfolio.root in root_admitted
            and type(portfolio.events) is tuple and len(portfolio.events)<=256
            and type(frames) is tuple and len(frames)==len(portfolio.events)
            and type(current_budget) is int and 1<=current_budget<=256,'unadmitted retained material portfolio')
    root_family,_=replay(portfolio.root,admitted=root_admitted)
    require(root_family.state=='COMPLETE_BOUNDED_FORWARD_HISTORY','unsearched historical portfolio root')
    branches=[portfolio.root];parents=[None];offers=[];resolutions=[];links=[]
    for event,frame in zip(portfolio.events,frames):
        fabric,historical,science_frames=_frame(frame)
        require(event in historical,'unadmitted historical portfolio event')
        if type(event) is Offer:
            require(event.frontier.history in branches and all(o.conjecture!=event.conjecture for o in offers),
                    'unbound predecessor or duplicate retained conjecture')
            pid=_offer(fabric,event,historical,science_frames)
            offers.append(event)
            links.append((branches.index(event.frontier.history),pid,len(offers)-1))
        elif type(event) is Resolution:
            require(event.offer in offers and event.offer in historical and type(event.stage) is Stage
                    and event.stage in historical and all((v.offer,v.stage)!=(event.offer,event.stage) for v in resolutions),
                    'unbound or duplicate retained material resolution')
            fresh=record_resolution(fabric,event.offer,event.stage.proposals,admitted=historical,warrant=event.warrant,
                 access_plans=event.stage.access_plans,recipe_plans=event.stage.recipe_plans,science_frames_by_parent=science_frames)
            require(fresh==event,'changed retained material resolution')
            resolutions.append(event)
            if event.candidate is not None:
                prev=event.offer.frontier.history
                require(type(event.candidate) is History and event.candidate.root==prev.root
                        and event.candidate.stages==(*prev.stages,event.stage), 'rewritten conditional history')
                if event.candidate not in branches:
                    branches.append(event.candidate);parents.append(branches.index(prev))
        else:require(False,'unknown portfolio event')
    rows=[];visits=0
    for i,h in enumerate(branches):
        ids=();detail=None
        if h not in admitted:state='CANDIDATE_NOT_CURRENTLY_ADMITTED'
        elif visits>=current_budget:state='UNSEARCHED_CURRENT_BRANCH_BUDGET'
        else:
            visits+=1
            try:family,pairs=replay(h,admitted=admitted)
            except (DiscoveryHold,Held) as exc:
                state='CURRENT_OWNER_HOLD';detail=str(exc)[:3000]
            else:
                state=family.state
                if state=='COMPLETE_BOUNDED_FORWARD_HISTORY':
                    ids=tuple(episode_id(e) for e,f in pairs)
                    require(len(ids)==len(set(ids)),'ambiguous current material frontier')
        nominations=tuple((pid,n) for k,pid,n in links if k==i)
        children=tuple(j for j,p in enumerate(parents) if p==i)
        attempted={pid for pid,n in nominations}
        expanded={branches[j].stages[-1].parent_id for j in children}
        rows.append(dict(branch=i,history=h,parent=parents[i],children=children,state=state,detail=detail,
                         terminal_episodes=ids,nominations=nominations,
                         incoming_resolutions=tuple(n for n,v in enumerate(resolutions) if v.candidate==h),
                         unrequested=tuple(k for k in ids if k not in attempted),
                         requested_without_constructed_child=tuple(k for k in ids if k in attempted-expanded)))
    return dict(portfolio=portfolio,offers=tuple(offers),resolutions=tuple(resolutions),branches=tuple(rows),
                current_offer_admission=tuple(o in admitted for o in offers),
                current_resolution_admission=tuple(v in admitted for v in resolutions),
                current_visits=visits,selected=None,actual_history=None,issued=None,
                grade='RETAINED_CONDITIONAL_MATERIAL_BRANCHES_NOT_ACTUAL_HISTORY')
