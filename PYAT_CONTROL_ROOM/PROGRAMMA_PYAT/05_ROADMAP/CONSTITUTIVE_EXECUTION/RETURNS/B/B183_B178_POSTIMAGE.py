"""Independently received temporal experiment evidence and retained alignment.

An alternative is not an enacted intervention. Each intended override needs
an explicitly qualified enactment probe. Conflict or missing enactment makes
outcome contraction unavailable. No actual experiment is performed here.
"""
from dataclasses import asdict,dataclass,replace
import json
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from B155_OBSERVATION_SCIENCE import ScienceHold,_text
from B162_STRUCTURAL_ABDUCTION import _probe
from B165_STRUCTURAL_EXPERIENCE import Alignment,_GRADES
from B177_TEMPORAL_INTERVENTIONS import Result as TemporalPlan, verify as verify_design


@dataclass(frozen=True)
class Enactment:
    intervention:int
    probe:str
    warrant:str


@dataclass(frozen=True)
class Outcome:
    predicted_probe:str
    receiving_probe:str
    warrant:str


@dataclass(frozen=True)
class Receipt:
    plan:str
    inquiry:object
    snapshot:str
    observation_pin:str
    enactments:tuple[Enactment,...]
    outcomes:tuple[Outcome,...]
    joint_warrant:str


@dataclass(frozen=True)
class Result:
    receipt:Receipt
    enacted:tuple
    readings:tuple
    candidates:tuple
    surviving:tuple
    status:str
    grade:str
    identity:str


@dataclass(frozen=True)
class Experience:
    alignment:Alignment
    enacted:tuple
    readings:tuple
    candidates:tuple
    surviving:tuple
    status:str
    predecessor:str|None
    grade:str
    identity:str


def _identity(r):return replace(r,identity=digest({k:v for k,v in asdict(r).items() if k!='identity'}))


def _contract(planned,enacted,readings):
    qualified=all(label=='SUPPORTED_ONLY' for _,label in enacted)
    required={k:label=='SUPPORTED_ONLY' for k,label in readings if label in ('SUPPORTED_ONLY','COUNTERSUPPORTED_ONLY')} if qualified else {}
    candidates=[];surviving=[];baseline=False
    for raw in planned.candidates:
        x=json.loads(raw);baseline|=bool(x['baseline_compatible'])
        pairs=tuple((b,a,n,w) for b,a,n,w in x['paired_predictions'] if all(dict(a)[k]==v for k,v in required.items()))
        fits=sum(n for _,_,n,_ in pairs)
        if fits:surviving.append(x['name'])
        candidates.append(canonical(dict(name=x['name'],baseline_compatible=x['baseline_compatible'],received_compatible=fits,paired_predictions=pairs)))
    status=('NO_BASELINE_COMPATIBLE_MECHANISM' if not baseline else 'ENACTMENT_NOT_EXCLUSIVELY_SUPPORTED' if not qualified else
            'ALL_MODELED_MECHANISMS_DEFEATED' if not surviving else 'ONE_REMAINING_WITHIN_DESIGN' if len(surviving)==1 else 'MULTIPLE_REMAIN_WITHIN_DESIGN')
    return tuple(candidates),tuple(surviving),status


def _plan_kind(planned):
    if type(planned) is TemporalPlan:return 'TEMPORAL'
    from B180_COMMON_STRUCTURAL_INTERVENTIONS import Result as CommonPlan
    if type(planned) is CommonPlan:return 'COMMON_STRUCTURAL'
    from B183_COMMON_TRAJECTORY_INTERVENTIONS import Result as TrajectoryPlan
    if type(planned) is TrajectoryPlan:return 'COMMON_TRAJECTORY'
    raise ScienceHold('unrecognized paired experiment plan owner')


def _verify_plan(planned,baseline,admitted):
    kind=_plan_kind(planned)
    if kind=='TEMPORAL':verify_design(planned,baseline,admitted=admitted)
    else:
        from B179_COMMON_STRUCTURAL_BRIDGE import BridgeHold
        if kind=='COMMON_STRUCTURAL':
            from B180_COMMON_STRUCTURAL_INTERVENTIONS import verify as verify_common
        else:
            from B183_COMMON_TRAJECTORY_INTERVENTIONS import verify as verify_common
        try:verify_common(planned,baseline,admitted=admitted)
        except BridgeHold as e:raise ScienceHold('common experiment plan failed replay') from e
    return kind


def _predicted(planned):
    return dict(planned.predecessor.probe_labels if _plan_kind(planned)=='TEMPORAL' else planned.predecessor.labels)


def _read(planned,receipt,f,admitted):
    if (type(admitted) is not tuple or type(receipt) is not Receipt or receipt not in admitted or receipt.plan!=planned.identity
            or not _text(receipt.joint_warrant) or type(receipt.enactments) is not tuple or len(receipt.enactments)!=len(planned.design.interventions)
            or type(receipt.outcomes) is not tuple or not receipt.outcomes):raise ScienceHold('unadmitted temporal experiment receipt')
    observation=_probe(receipt.inquiry,f,admitted);labels=dict(observation['concepts'])
    if receipt.snapshot!=observation['snapshot'] or receipt.observation_pin!=digest(observation):raise ScienceHold('changed temporal experiment observation')
    used=set();enacted=[];readings=[];seen=set();predicted=_predicted(planned)
    for i,e in enumerate(receipt.enactments):
        if (type(e) is not Enactment or e not in admitted or type(e.intervention) is not int or e.intervention!=i
                or not _text(e.probe) or e.probe not in labels or e.probe in used or not _text(e.warrant)):
            raise ScienceHold('incomplete or unadmitted intervention enactment binding')
        used.add(e.probe);enacted.append((i,e.probe,labels[e.probe]))
    for o in receipt.outcomes:
        if (type(o) is not Outcome or o not in admitted or not _text(o.predicted_probe) or o.predicted_probe not in predicted or o.predicted_probe in seen
                or not _text(o.receiving_probe) or o.receiving_probe not in labels or o.receiving_probe in used or not _text(o.warrant)):
            raise ScienceHold('unadmitted temporal outcome correspondence')
        seen.add(o.predicted_probe);used.add(o.receiving_probe);readings.append((o.predicted_probe,o.receiving_probe,labels[o.receiving_probe]))
    if used!=set(labels):raise ScienceHold('unbound temporal experiment observation probe')
    return tuple(enacted),tuple(sorted(readings))


def receive(planned,baseline,receipt,receiving,*,baseline_admitted,admitted):
    kind=_verify_plan(planned,baseline,baseline_admitted)
    enacted,readings=_read(planned,receipt,receiving,admitted)
    c,s,status=_contract(planned,tuple((i,l) for i,_,l in enacted),tuple((p,l) for p,_,l in readings))
    return _identity(Result(receipt,enacted,readings,c,s,status,'QUALIFIED_CONDITIONAL_'+kind+'_RECEIPT_NOT_CAUSAL_IDENTIFICATION',''))


def verify(result,planned,baseline,receiving,*,baseline_admitted,admitted):
    if type(result) is not Result or result!=receive(planned,baseline,result.receipt,receiving,baseline_admitted=baseline_admitted,admitted=admitted):
        raise ScienceHold('changed temporal experiment receipt result')
    return result


def _join(rows):
    flags=tuple(any(_GRADES[row[-1]][i] for row in rows) for i in (0,1))
    return next(k for k,v in _GRADES.items() if v==flags)


def _replay(planned,baseline,results,frames,baseline_admitted):
    if type(results) is not tuple or type(frames) is not tuple or not 1<=len(results)<=64 or len(results)!=len(frames):
        raise ScienceHold('exact temporal experiment receiving frames required')
    for r,frame in zip(results,frames):
        if type(frame) is not tuple or len(frame)!=2:raise ScienceHold('invalid temporal experiment receiving frame')
        verify(r,planned,baseline,frame[0],baseline_admitted=baseline_admitted,admitted=frame[1])


def _build(planned,results,alignment,admitted,predecessor):
    ids=tuple(r.identity for r in results)
    if (type(admitted) is not tuple or type(alignment) is not Alignment or alignment not in admitted or alignment.plan!=planned.identity
            or alignment.results!=ids or len(set(ids))!=len(ids) or not _text(alignment.warrant)):
        raise ScienceHold('unadmitted alignment of temporal experiment units')
    enact={};out={}
    for r in results:
        for i,p,label in r.enacted:enact.setdefault(i,[]).append((r.identity,r.receipt.observation_pin,p,label))
        for k,p,label in r.readings:out.setdefault(k,[]).append((r.identity,r.receipt.observation_pin,p,label))
    enacted=tuple((i,_join(rows),tuple(rows)) for i,rows in sorted(enact.items()));readings=tuple((k,_join(rows),tuple(rows)) for k,rows in sorted(out.items()))
    c,s,status=_contract(planned,tuple((i,l) for i,l,_ in enacted),tuple((k,l) for k,l,_ in readings))
    return _identity(Experience(alignment,enacted,readings,c,s,status,predecessor,'ALIGNED_'+_plan_kind(planned)+'_EXPERIMENT_EXPERIENCE_NOT_CAUSAL_AUTHORITY',''))


def consolidate(planned,baseline,results,frames,alignment,*,baseline_admitted,admitted):
    _replay(planned,baseline,results,frames,baseline_admitted)
    return _build(planned,results,alignment,admitted,None)


def replay(history,planned,baseline,results,frames,*,baseline_admitted,admitted):
    if type(history) is not tuple or not 1<=len(history)<=64:raise ScienceHold('bounded temporal experiment experience required')
    _replay(planned,baseline,results,frames,baseline_admitted);n=0;prior=None
    for e in history:
        if type(e) is not Experience or type(e.alignment) is not Alignment:raise ScienceHold('invalid temporal experiment experience')
        size=len(e.alignment.results)
        if not n<size<=len(results) or e!=_build(planned,results[:size],e.alignment,admitted,None if prior is None else prior.identity):
            raise ScienceHold('changed or non-growing temporal experiment experience')
        n=size;prior=e
    if n!=len(results):raise ScienceHold('omitted temporal experiment experience')
    return prior


def extend(history,planned,baseline,results,frames,alignment,*,baseline_admitted,admitted):
    if type(history) is not tuple or not 1<=len(history)<64 or type(history[-1]) is not Experience:
        raise ScienceHold('bounded prior temporal experiment experience required')
    n=len(history[-1].alignment.results)
    if type(results) is not tuple or type(frames) is not tuple or not n<len(results)<=64 or len(frames)!=len(results):
        raise ScienceHold('new temporal experiment receipts required')
    prior=replay(history,planned,baseline,results[:n],frames[:n],baseline_admitted=baseline_admitted,admitted=admitted)
    _replay(planned,baseline,results[n:],frames[n:],baseline_admitted)
    return (*history,_build(planned,results,alignment,admitted,prior.identity))
