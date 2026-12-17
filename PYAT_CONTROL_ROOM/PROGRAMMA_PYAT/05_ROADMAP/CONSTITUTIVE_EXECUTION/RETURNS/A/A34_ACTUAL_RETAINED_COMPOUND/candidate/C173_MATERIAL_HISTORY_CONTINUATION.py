"""Non-survey historical continuation through incumbent C124 replay.

No new history engine, automatic path selection, scientific law or authority.
"""
from dataclasses import dataclass, replace
from C115_BECOMING_FORMATIONS import require, episode_id
from C124_FORWARD_RECIPIENT import History, Stage, replay, formation_contexts
from C168_MATERIAL_EVIDENCE_BINDING import Plan
from C170_MATERIAL_SEMANTIC_ORIGINATION import Request, Conjecture, prepare, receive
from C169_MATERIAL_FORMATION_SCREEN import screen_material


@dataclass(frozen=True)
class Context:
    parent_id: str
    warrant: str
    science: object=None
    structural: object=None


@dataclass(frozen=True)
class Frontier:
    history: History
    plans: tuple  # exact independently admitted C168 plan per requested terminal parent
    task: str
    preparation_budget: int=8
    contexts: tuple=()  # explicitly nominated per-parent scientific/structural inputs


@dataclass(frozen=True)
class Opportunity:
    parent_id: str
    state: str
    request: Request | None=None


def _parents(history,admitted):
    require(type(history) is History and history in admitted and len(history.stages)<8,
            'unadmitted or exhausted conditional history')
    family,pairs=replay(history,admitted=admitted)
    if family.state!='COMPLETE_BOUNDED_FORWARD_HISTORY':
        return family,{}
    parents={episode_id(e):(e,f) for e,f in pairs}
    require(len(parents)==len(pairs),'ambiguous terminal modeled history')
    return family,parents


def _validate_frontier(fabric,frontier,admitted,science_frames_by_parent):
    require(type(admitted) is tuple and type(frontier) is Frontier and frontier in admitted
            and type(frontier.plans) is tuple and 1<=len(frontier.plans)<=32
            and type(frontier.preparation_budget) is int and 1<=frontier.preparation_budget<=32
            and all(type(p) is Plan and p in admitted and p.snapshot==fabric.snapshot_digest for p in frontier.plans),
            'unadmitted bounded material frontier')
    require(type(frontier.contexts) is tuple and type(science_frames_by_parent) is tuple,
            'invalid contextual material frontier')
    plans={p.parent_id:p for p in frontier.plans}
    require(len(plans)==len(frontier.plans),'duplicate terminal material plans')
    contexts={}
    for c in frontier.contexts:
        require(type(c) is Context and c in admitted and c.parent_id in plans and c.parent_id not in contexts
                and type(c.warrant) is str and c.warrant.strip() and len(c.warrant)<=3000
                and (c.science is not None or c.structural is not None),'unadmitted terminal context')
        if c.science is not None:
            from C176_HETEROGENEOUS_FORMATION_CONTEXT import ScienceContext
            require(type(c.science) is ScienceContext and c.science in admitted and c.science.parent_id==c.parent_id
                    and c.science.field_scope==plans[c.parent_id].field_scope,'unbound terminal science context')
        if c.structural is not None:
            from C179_STRUCTURAL_FORMATION_CONTEXT import StructuralContext
            from C193_TEMPORAL_FORMATION_CONTEXT import TemporalContext
            from C197_COMPARATIVE_FORMATION_CONTEXT import ComparativeContext
            from C200_COLLECTIVE_FORMATION_CONTEXT import PowerContext
            from C201_COMPOUND_FORMATION_CONTEXT import CompoundContext
            require(type(c.structural) in (StructuralContext,TemporalContext,ComparativeContext,PowerContext,CompoundContext) and c.structural in admitted
                    and c.structural.parent_id==c.parent_id and c.structural.field_scope==plans[c.parent_id].field_scope,
                    'unbound terminal structural context')
        contexts[c.parent_id]=c
    frames={}
    for row in science_frames_by_parent:
        require(type(row) is tuple and len(row)==2 and type(row[0]) is str and row[0] in contexts
                and row[0] not in frames and contexts[row[0]].science is not None and type(row[1]) is tuple,
                'unbound historical scientific frames')
        frames[row[0]]=row[1]
    return contexts,frames


def _arguments(pid,contexts,frames):
    c=contexts.get(pid)
    return dict(science=None if c is None else c.science,
                structural=None if c is None else c.structural,science_frames=frames.get(pid,()))


def prepare_frontier(fabric,frontier,*,admitted,science_frames_by_parent=()):
    contexts,frames=_validate_frontier(fabric,frontier,admitted,science_frames_by_parent)
    family,parents=_parents(frontier.history,admitted)
    if family.state!='COMPLETE_BOUNDED_FORWARD_HISTORY':
        return dict(state=family.state,family=family,opportunities=(),selected=None,actual_history=None)
    plans={p.parent_id:p for p in frontier.plans}
    require(len(plans)==len(frontier.plans) and set(plans)<=set(parents)
            and all(parents[pid][0] in admitted for pid in plans),'unbound terminal material request')
    opportunities=[]
    for i,p in enumerate(frontier.plans):
        if i>=frontier.preparation_budget:
            opportunities.append(Opportunity(p.parent_id,'UNSEARCHED_PREPARATION_BUDGET'));continue
        e,f=parents[p.parent_id]
        request=prepare(e,f,fabric,p,admitted=admitted,task=frontier.task,history=frontier.history,
                        **_arguments(p.parent_id,contexts,frames))
        opportunities.append(Opportunity(p.parent_id,'REQUEST_REQUIRES_ADMISSION',request))
    opportunities.extend(Opportunity(pid,'UNSEARCHED_NO_MATERIAL_REQUEST') for pid in parents if pid not in plans)
    return dict(state='COMPLETE_BOUNDED_FRONTIER_PREPARATION' if all(o.request is not None for o in opportunities)
                else 'PARTIAL_MATERIAL_FRONTIER',family=family,opportunities=tuple(opportunities),
                selected=None,actual_history=None)


def extend(fabric,frontier,conjecture,proposals,*,admitted,access_plans=None,recipe_plans=None,science_frames_by_parent=()):
    contexts,frames=_validate_frontier(fabric,frontier,admitted,science_frames_by_parent)
    require(type(admitted) is tuple and type(frontier) is Frontier and frontier in admitted
            and type(conjecture) is Conjecture and conjecture in admitted
            and conjecture.request.history==frontier.history
            and conjecture.request.plan in frontier.plans and conjecture.request.task==frontier.task,
            'unbound historical material conjecture')
    require(frontier.plans.index(conjecture.request.plan)<frontier.preparation_budget,
            'unsearched material frontier request')
    family,parents=_parents(frontier.history,admitted)
    pid=conjecture.request.plan.parent_id
    require(family.state=='COMPLETE_BOUNDED_FORWARD_HISTORY' and pid in parents,
            'unsearched conditional historical predecessor')
    parent,field=parents[pid]
    args=_arguments(pid,contexts,frames)
    require(conjecture.request.science==args['science'] and conjecture.request.structural==args['structural'],
            'changed frontier contextual request')
    inquiry=receive(parent,field,fabric,conjecture,proposals,admitted=admitted,science_frames=args['science_frames'])
    require(inquiry in admitted,'unadmitted received material inquiry')
    h=frontier.history
    report=screen_material(parent,field,fabric,inquiry,admitted=admitted,
        schedule_budget=h.schedule_budget,access_plans=access_plans,role_budget=h.role_budget,
        access_case_budget=h.case_budget,recipe_plans=recipe_plans)
    stage=Stage(pid,proposals,access_plans,recipe_plans,report['observations'])
    material=report['material']
    candidate=(replace(h,stages=(*h.stages,stage))
               if material.state=='COMPLETE_BOUNDED_MODELED_SUCCESSORS' and material.episodes else None)
    # These are candidate receipts; C124 replay still requires independent admission.
    return dict(report=report,stage=stage,candidate_history=candidate,
                prior_context=dict(formation_contexts(family))[pid],
                selected=None,actual_history=None,issued=None)
