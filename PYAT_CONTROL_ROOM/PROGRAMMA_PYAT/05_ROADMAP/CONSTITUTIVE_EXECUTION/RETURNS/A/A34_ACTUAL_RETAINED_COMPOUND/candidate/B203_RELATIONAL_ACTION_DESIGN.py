"""Construct relation-level paired intervention designs on qualified typed models.

A proposed relation truth is not a world change. Each rival must have an
independently qualified native action value whose mapped probe has the intended
truth. Historical actions target the probe's own declared cut. The constructed
B180/B183 design still needs its own separate admission before prediction.
"""
from dataclasses import asdict,dataclass,replace
import json
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from B179_COMMON_STRUCTURAL_BRIDGE import Result as Static,BridgeHold,_text,_pin,verify as verify_static
from B180_COMMON_STRUCTURAL_INTERVENTIONS import Action,Intervention as StaticAction,Design as StaticDesign,assess as static_assess
from B182_COMMON_TRAJECTORY_BRIDGE import Result as Trajectory,verify as verify_trajectory
from B183_COMMON_TRAJECTORY_INTERVENTIONS import Intervention as DatedAction,Design as DatedDesign,assess as dated_assess
from B198_RELATIONAL_SCIENCE import GraphInquiry
from B200_RELATIONAL_TIMELINE import Timeline


@dataclass(frozen=True)
class Intent:
    key:str
    probe:str
    truth:bool
    actions:tuple[Action,...]
    warrant:str


@dataclass(frozen=True)
class Proposal:
    predecessor:str
    intents:tuple[Intent,...]
    design:object
    probe_images:tuple
    grade:str
    identity:str


def _owner(predecessor,fabric,admitted):
    if type(predecessor) is Static and type(predecessor.inquiry) is GraphInquiry:
        verify_static(predecessor,fabric,admitted=admitted)
        return predecessor.scope,{p.name:(None,p.fact.id) for p in predecessor.inquiry.probes},False
    if type(predecessor) is Trajectory and type(predecessor.inquiry) is Timeline:
        verify_trajectory(predecessor,fabric,admitted=admitted)
        q=predecessor.inquiry;local={(s.cut,p.name):p.fact.id for s in q.slices for p in s.inquiry.probes}
        return predecessor.scope.structural,{b.name:(b.cut,local[b.cut,b.local]) for b in q.bindings},True
    raise BridgeHold('qualified relational static or trajectory predecessor required')


def propose(predecessor,fabric,intents,*,admitted,warrant):
    scope,probes,dated=_owner(predecessor,fabric,admitted)
    if (type(intents) is not tuple or not 1<=len(intents)<=16 or not _text(warrant)):
        raise BridgeHold('bounded relational action intent required')
    packet=json.loads(predecessor.packet);names=tuple(r['name'] for r in packet['rivals'])
    domains={(r['name'],v['name']):{canonical(x) for x in v['domain']} for r in packet['rivals'] for v in r['variables']}
    bindings={(b.rival,b.probe):b for b in scope.bindings};keys=set();seen=set();overrides=set();interventions=[];images=[]
    for i in intents:
        if (type(i) is not Intent or i not in admitted or not _text(i.key) or i.key in keys or not _text(i.probe)
                or i.probe not in probes or i.probe in seen or type(i.truth) is not bool or not _text(i.warrant)
                or type(i.actions) is not tuple or len(i.actions)!=len(names)):
            raise BridgeHold('unadmitted or ambiguous relational action intent')
        keys.add(i.key);seen.add(i.probe);cut,fact=probes[i.probe];actions={}
        for a in i.actions:
            if (type(a) is not Action or a not in admitted or not _text(a.rival) or a.rival not in names
                    or a.rival in actions or not _text(a.variable) or not _text(a.warrant)):
                raise BridgeHold('unadmitted relational action correspondence')
            b=bindings[a.rival,i.probe];value=_pin(a.value_json);key=(a.rival,cut,a.variable)
            if (a.variable!=b.variable or value not in domains[a.rival,a.variable]
                    or (value in b.values_json)!=i.truth or key in overrides):
                raise BridgeHold('native action does not realize qualified relational intent')
            overrides.add(key);actions[a.rival]=a
            images.append((i.key,i.probe,cut,fact,a.rival,a.variable,value,i.truth))
        ordered=tuple(actions[n] for n in names)
        interventions.append(DatedAction(i.key,cut,ordered,i.warrant) if dated else StaticAction(i.key,ordered,i.warrant))
    cls=DatedDesign if dated else StaticDesign
    design=cls(predecessor.identity,tuple(interventions),warrant)
    r=Proposal(predecessor.identity,intents,design,tuple(images),'RELATIONAL_ACTION_DESIGN_PROPOSAL_NOT_ADMITTED_OR_ENACTED','')
    return replace(r,identity=digest({k:v for k,v in asdict(r).items() if k!='identity'}))


def verify(proposal,predecessor,fabric,*,admitted):
    if type(proposal) is not Proposal or proposal!=propose(predecessor,fabric,proposal.intents,admitted=admitted,warrant=proposal.design.warrant):
        raise BridgeHold('changed relational action design proposal')
    return proposal


def assess(proposal,predecessor,fabric,*,admitted):
    verify(proposal,predecessor,fabric,admitted=admitted)
    engine=dated_assess if type(predecessor) is Trajectory else static_assess
    result=engine(predecessor,fabric,proposal.design,admitted=admitted)
    # The complete joint schedule must realize all intended mapped probes in
    # every compatible alternative. No claim when baseline support is empty.
    goals={i.probe:i.truth for i in proposal.intents}
    for row in map(json.loads,result.candidates):
        if any(any(dict(av)[p]!=truth for p,truth in goals.items()) for _,av,_,_ in row['paired_predictions']):
            raise BridgeHold('paired alternative violates qualified relational action intent')
    return result
