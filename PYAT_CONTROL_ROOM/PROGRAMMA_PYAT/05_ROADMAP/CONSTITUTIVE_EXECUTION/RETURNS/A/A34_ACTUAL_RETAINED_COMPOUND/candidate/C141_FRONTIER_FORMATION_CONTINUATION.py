"""C141: originate further material formations on a live conditional frontier.

Uses C117/B135's actual frozen continuing scientific rivals and B133's
receipted model transport. No new scanner, automatic scientific selection,
source acquisition, material receipt, world admission or actor permission.
"""
from dataclasses import dataclass,replace
import json
from C115_BECOMING_FORMATIONS import require,episode_id,decode
from C124_FORWARD_RECIPIENT import History,Stage,replay,formation_contexts

@dataclass(frozen=True)
class Plan:
    history: History
    snapshot: object
    scientific_history: str  # canonical B125.encode of existing B126 lineage
    requests: tuple          # exact conditional episode ids to solicit
    warrant: str
    attempt_budget: int=8
    cell_budget: int=8192
    timeout_ms: int=2000
    normalized: bool=False

@dataclass(frozen=True)
class Opportunity:
    parent: str
    scope: tuple
    state: str
    joint: object=None
    model_receipt: str | None=None
    entered_attempts: int=0

@dataclass(frozen=True)
class Reading:
    plan: Plan
    opportunities: tuple[Opportunity,...]
    scientific_record: str | None
    visited: int
    entered_attempts: int
    state: str
    selected: None=None
    actual_history: None=None

@dataclass(frozen=True)
class Screened:
    plan: Plan
    joint: object
    stage: Stage
    candidate_history: History | None
    material_state: str
    episodes: tuple
    held: tuple
    visited: int
    rivals: tuple
    empirical: object
    model_receipt: object
    scientific_record: str
    selected: None=None
    actual_history: None=None
    issued: None=None
    formations: tuple=()
    relation: object=None
    accounts: tuple=()
    conceptual_context: object=None


def _context(study,plan,admitted):
    from C35_TARGET_FAMILY import Snapshot,capture
    from B125_SEMANTIC_ORIGINATION import read_cut,encode
    from B135_FROZEN_RESEARCH import reopen
    require(type(plan) is Plan and plan in admitted and plan.warrant
            and type(admitted) is tuple and type(plan.history) is History and plan.history in admitted
            and len(plan.history.stages)<8 and type(plan.snapshot) is Snapshot and plan.snapshot in admitted
            and type(plan.requests) is tuple and plan.requests
            and all(type(p) is str and p for p in plan.requests) and len(set(plan.requests))==len(plan.requests)
            and type(plan.attempt_budget) is int and 1<=plan.attempt_budget<=32
            and type(plan.cell_budget) is int and plan.cell_budget>0
            and type(plan.timeout_ms) is int and plan.timeout_ms>0 and type(plan.normalized) is bool
            and type(plan.scientific_history) is str and len(plan.scientific_history.encode())<=4000000,
            'unadmitted bounded material frontier')
    history=json.loads(plan.scientific_history)
    require(encode(history)==plan.scientific_history,'changed frozen scientific lineage bytes')
    calls=study.calls
    require(capture(study)==plan.snapshot,'changed finite source cut')
    cut=read_cut(study)['cut']
    frozen=reopen(study,history,expected_cut=cut)
    family,pairs=replay(plan.history,admitted=admitted)
    if family.state!='COMPLETE_BOUNDED_FORWARD_HISTORY':
        return family,{},history,frozen,calls,cut
    by_id={episode_id(e):(e,f) for e,f in pairs}
    require(len(by_id)==len(pairs) and set(plan.requests)<=by_id.keys()
            and all(by_id[p][0] in admitted for p in plan.requests),
            'unadmitted exact conditional frontier parent')
    return family,by_id,history,frozen,calls,cut

def _live(study,plan,admitted,history,frozen,calls,cut):
    from C35_TARGET_FAMILY import capture
    from B135_FROZEN_RESEARCH import reopen
    require(plan in admitted and plan.snapshot in admitted and plan.history in admitted
            and capture(study)==plan.snapshot and study.calls==calls
            and reopen(study,history,expected_cut=cut)==frozen,
            'changed live material/scientific frontier')

def _solicit(plan,parents,originate,proposer,live):
    """One bounded synchronous batch over exact parent identities.

    The incumbent transport owns attempt charging and admission; a denied
    or refused call is not an observation and cannot hide later parents.
    No retry or selection is performed by this operation.
    """
    from B133_SEMANTIC_MODEL_PROPOSER import ProposalHeld
    from C67_MATERIAL_DISCOVERY import DiscoveryHold
    from mastra.families import Held
    from B125_SEMANTIC_ORIGINATION import encode
    out={};visited=0;attempts=0
    for pid in plan.requests:
        parent,field=parents[pid]
        if visited>=plan.attempt_budget:
            out[pid]=Opportunity(pid,parent.scope,'UNSEARCHED_MODEL_BATCH_BUDGET')
            continue
        before=proposer.attempts;last=proposer.last_receipt;visited+=1
        try:
            joint=originate(parent,field)
        except (ProposalHeld,DiscoveryHold,Held):
            joint=None;state='HELD_MODEL_OR_CONJECTURE'
        except Exception:
            # Preserve an already banked unsettled dispatch, not arbitrary
            # owner faults or source revocation masquerading as a model hold.
            receipt=proposer.last_receipt
            if (proposer.attempts!=before+1 or type(receipt) is not dict
                    or receipt.get('status')!='TRANSPORT_ATTEMPT_UNSETTLED'):
                raise
            joint=None;state='HELD_TRANSPORT_ATTEMPT_UNSETTLED'
        else:
            state='PROPOSED_NOT_ADMITTED'
            normalized=getattr(joint,'normalized',False)
            require(normalized==getattr(plan,'normalized',False),'changed requested compound grammar')
            if normalized:
                from C117_COMPOUND_FORMATION_INQUIRY import _formation_rows
                candidates=tuple(p for _,p in _formation_rows(joint))
                require(all(not a.warrant for a in joint.associations),'model proposed admitted association')
            else:
                candidates=tuple(p for _,_,p in joint.rivals)
            require(joint.parent_id==pid and all(not p.warrant for p in candidates)
                    and type(proposer.last_receipt) is dict
                    and decode(joint.model_receipt)==proposer.last_receipt,
                    'model result lacks exact unadmitted proposal receipt')
        delta=proposer.attempts-before
        require(delta in (0,1),'material solicitation entered unexpected model attempts')
        attempts+=delta
        receipt=(encode(proposer.last_receipt) if proposer.last_receipt is not None
                 and (delta or proposer.last_receipt!=last) else None)
        live()
        out[pid]=Opportunity(pid,parent.scope,state,joint,receipt,delta)
    for pid,(e,_) in parents.items():
        if pid not in out:out[pid]=Opportunity(pid,e.scope,'UNSEARCHED_NO_MODEL_REQUEST')
    return tuple(out.values()),visited,attempts

def originate(study,plan,proposer,*,admitted):
    from B133_SEMANTIC_MODEL_PROPOSER import ModelProposer
    from C117_COMPOUND_FORMATION_INQUIRY import _originate as owner
    require(type(proposer) is ModelProposer,'exact receipted incumbent model callback required')
    family,parents,history,frozen,calls,cut=_context(study,plan,admitted)
    def live():
        _live(study,plan,admitted,history,frozen,calls,cut)
        require(all(parents[k][0] in admitted for k in plan.requests if k in parents),
                'changed conditional parent admission')
    live()
    if family.state!='COMPLETE_BOUNDED_FORWARD_HISTORY':
        return Reading(plan,(),frozen[0]['record_id'],0,0,family.state)
    contexts=dict(formation_contexts(family))
    def one(parent,field):
        return owner(study,parent,field,proposer,history=history,
                     cell_budget=plan.cell_budget,timeout_ms=plan.timeout_ms,
                     _material_context=contexts[episode_id(parent)],normalized=plan.normalized)
    rows,visited,attempts=_solicit(plan,parents,one,proposer,live)
    live()
    return Reading(plan,rows,frozen[0]['record_id'],visited,attempts,
        'COMPLETE_BOUNDED_SOLICITATION' if all(x.state=='PROPOSED_NOT_ADMITTED' for x in rows)
        else 'PARTIAL_MATERIAL_FRONTIER')

def _screen_context(study,plan,joint,stage,admitted,observations):
    """Independently admitted proposals and exact material challenge.

    Outputs a candidate History for C124/C139 to receive independently.
    Contradicted scientific accounts are retained; a survey contrast never
    deletes a materially feasible conditional institution.
    """
    from C117_COMPOUND_FORMATION_INQUIRY import JointProposal
    require(type(joint) is JointProposal and joint in admitted and joint.parent_id in plan.requests
            and joint.normalized==plan.normalized and type(stage) is Stage and stage in admitted and stage.parent_id==joint.parent_id,
            'independent material stage and conjecture admission required')
    family,parents,history,frozen,calls,cut=_context(study,plan,admitted)
    require(family.state=='COMPLETE_BOUNDED_FORWARD_HISTORY' and stage.parent_id in parents,
            'unsearched material predecessor')
    parent,field=parents[stage.parent_id]
    require(type(stage.observations) is tuple and
            (observations is None or observations==stage.observations),
            'independent observations must be part of exact admitted Stage')
    observations=stage.observations
    context=dict(formation_contexts(family))[stage.parent_id]
    def live():
        _live(study,plan,admitted,history,frozen,calls,cut)
        require(joint in admitted and stage in admitted and parent in admitted
                and all(o in admitted for o in observations),'changed independent continuation admission')
    live()
    return parent,field,history,frozen,context,live


def screen(study,plan,joint,stage,*,admitted,observations=None,authorized_offers=(),accepted_associations=None):
    """Read the independently admitted successor under its actual prior path."""
    from C117_COMPOUND_FORMATION_INQUIRY import screen as owner
    parent,field,history,frozen,context,live=_screen_context(study,plan,joint,stage,admitted,observations)
    observations=stage.observations
    report=owner(study,parent,field,joint,stage.proposals,admitted=admitted,
                 observations=observations,authorized_offers=authorized_offers,
                 schedule_budget=plan.history.schedule_budget,role_budget=plan.history.role_budget,
                 access_case_budget=plan.history.case_budget,access_plans=stage.access_plans,
                 recipe_plans=stage.recipe_plans,history=history,cell_budget=plan.cell_budget,
                 timeout_ms=plan.timeout_ms,
                 _material_context=context,accepted_associations=accepted_associations)
    material=report['material'];episodes=tuple(e for e,f in material.episodes)
    require(report['scientific_history_record']==frozen[0]['record_id']
            and report['selected'] is report['actual_history'] is None,
            'changed compound scientific/material lineage')
    candidate=(replace(plan.history,stages=(*plan.history.stages,stage))
               if material.state=='COMPLETE_BOUNDED_MODELED_SUCCESSORS' and episodes else None)
    live()
    return Screened(plan,joint,stage,candidate,material.state,episodes,material.held,material.visited,
                   report['rivals'],report['empirical'],report['model_receipt'],report['scientific_history_record'],
                   formations=report.get('formations',()),relation=report.get('relation'),accounts=report.get('accounts',()),
                   conceptual_context=report.get('conceptual_context'))


def reassess(old_study,new_study,plan,joint,stage,*,admitted,new_snapshot,authorized_offers=(),accepted_associations=None):
    """Retest the exact contextual compound proposal on additive science.

    C117/C109 owns the additive finite-source law; material constitution and
    the cumulative prior observation path remain unchanged. Neither model
    origination nor new acquisition occurs inside this operation.
    """
    from C35_TARGET_FAMILY import Snapshot,capture
    from C117_COMPOUND_FORMATION_INQUIRY import reassess as owner
    require(old_study is not new_study and type(new_snapshot) is Snapshot
            and new_snapshot in admitted and capture(new_study)==new_snapshot,
            'unadmitted additive destination source')
    parent,field,history,frozen,context,live=_screen_context(old_study,plan,joint,stage,admitted,None)
    calls=new_study.calls
    result=owner(old_study,new_study,parent,field,joint,stage.proposals,admitted=admitted,
                observations=stage.observations,access_plans=stage.access_plans,recipe_plans=stage.recipe_plans,
                schedule_budget=plan.history.schedule_budget,role_budget=plan.history.role_budget,
                access_case_budget=plan.history.case_budget,authorized_offers=authorized_offers,
                cell_budget=plan.cell_budget,timeout_ms=plan.timeout_ms,history=history,
                _material_context=context,accepted_associations=accepted_associations)
    live()
    require(capture(new_study)==new_snapshot and new_snapshot in admitted
            and new_study.calls==calls and result['before']['material'] is result['after']['material'],
            'changed additive source or material replay')
    return dict(result,material_context=joint.material_context)
