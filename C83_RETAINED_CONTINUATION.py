"""Use incumbent continuation on one retained joint and learned local policies.
The common-lottery model is an explicit hypothetical premise, not a historical
probability, allocation, actual course or automatically accessible information.
"""
from dataclasses import dataclass, replace
from C67_MATERIAL_DISCOVERY import DiscoveryHold, _nat
from C70_CONSTITUTIVE_RECIPIENT import Prepared as Recipient, _prepare as recipient_fields
from C78_CONSTITUTIVE_HORIZON import Inquiry, _inputs, _still_admitted


@dataclass(frozen=True)
class Prepared:
    recipient: Recipient
    inquiry: Inquiry
    horizon_scope: tuple
    branches: tuple  # original field scope, expanded scope, exact compatible prefix
    warrant: str


@dataclass(frozen=True)
class Intent:
    prepared: Prepared
    experiment: object  # incumbent Experiment, separately warranted arms
    configuration: tuple
    query: tuple
    given: tuple = ()
    warrant: str = ''


def _prepare(study,finding,recipient,inquiry,warrant,admitted,root_limits,prefix_budget):
    from mastra.horizon import Horizon
    if (type(recipient) is not Recipient or recipient not in admitted
            or type(inquiry) is not Inquiry or inquiry not in admitted or not warrant
            or not _nat(prefix_budget) or not prefix_budget
            or inquiry.prepared.root!=recipient.intent.constitution):
        raise DiscoveryHold('unadmitted matched retained/historical continuation')
    i=recipient.intent
    if i.prefix or i.withdrawn not in inquiry.withdrawals:
        raise DiscoveryHold('full configuration and admitted withdrawal required')
    if not any(c.bearer==i.role and i.activities in c.alternatives for c in inquiry.claims):
        raise DiscoveryHold('recipient course not independently situated in horizon')
    actual,cases=recipient_fields(study,finding,i,admitted,root_limits or {})
    if actual!=recipient:raise DiscoveryHold('changed retained constitutive family')
    p,fs,offices,news,_,records=_inputs(inquiry,admitted,root_limits)
    if tuple(f.scope for f,_ in cases)!=tuple(f.scope for f in fs):
        raise DiscoveryHold('different historical/recipient alternatives or order')
    h=Horizon.resume(fs,offices,news,correspondence=inquiry.warrant,records=records,
                     admitted=admitted,budget=prefix_budget)
    branches=tuple((f.prefix.record.scope,f.scope,f.prefix) for f in h.fields)
    if {b[0] for b in branches}!={f.scope for f in fs} or len({b[1] for b in branches})!=len(branches):
        raise DiscoveryHold('lost or aliased historical prefix')
    return Prepared(recipient,inquiry,h.scope,branches,warrant),h,replace(cases[0][1],history_scope=h.fields[0].scope)


def prepare(study,finding,recipient,inquiry,*,warrant,admitted,root_limits=None,prefix_budget=128):
    return _prepare(study,finding,recipient,inquiry,warrant,admitted,root_limits,prefix_budget)[0]


def _dependencies(experiment):
    return (experiment,*experiment.disclosures,*(x for a in experiment.arms
            for x in (a,a.model,a.model.basis,*a.model.bounds,*a.readings,*a.proposals)))


def read(study,finding,intent,*,admitted,root_limits=None,prefix_budget=128,budget=256,branch_budget=256):
    from mastra.continuation import Experiment, Arm, Disclosure, Fact, Indicator, continuation
    from mastra.recipient import Calibration, Proposal
    from mastra.families import Bound, Event
    if (type(intent) is not Intent or intent not in admitted or not intent.warrant
            or type(intent.prepared) is not Prepared or intent.prepared not in admitted
            or type(intent.experiment) is not Experiment or not intent.query
            or type(intent.configuration) is not tuple
            or not all(_nat(n) and n for n in (budget,branch_budget))):
        raise DiscoveryHold('unadmitted hypothetical continuation experiment')
    p=intent.prepared;e=intent.experiment;i=p.recipient.intent
    if (e.horizon_scope!=p.horizon_scope or not e.transport or not e.independent_lottery
            or len(e.arms)!=len(p.branches)
            or any(type(a) is not Arm or type(a.model) is not Calibration
                   or any(type(b) is not Bound for b in a.model.bounds)
                   or any(type(r) not in (Fact,Indicator) for r in a.readings)
                   or any(type(q) is not Proposal for q in a.proposals) for a in e.arms)
            or any(type(d) is not Disclosure for d in e.disclosures)
            or any(type(q) is not tuple or len(q)!=2 or type(q[1]) is not Event for q in (*intent.query,*intent.given))
            or len(intent.configuration)!=len(p.recipient.axes)-len(p.recipient.positions)
            or any(x not in admitted for x in _dependencies(e))):
        raise DiscoveryHold('unadmitted or changed experiment operands')
    calls=study.calls
    actual,h,request=_prepare(study,finding,p.recipient,p.inquiry,p.warrant,admitted,root_limits,prefix_budget)
    if actual!=p:raise DiscoveryHold('changed prepared continuation horizon')
    out=continuation(study,finding,request,h,e,slice_ref=i.slice_ref,configuration=intent.configuration,
                     query=intent.query,given=intent.given,withdrawn=i.withdrawn,budget=budget,branch_budget=branch_budget)
    a=out['empirical']
    if (out['grade']!='HYPOTHETICAL_MATCHED_INTERVENTIONS' or out['experiment']!=e
            or out['configuration']!=intent.configuration or out['query']!=intent.query or out['given']!=intent.given
            or out['withdrawn']!=frozenset(i.withdrawn) or a['request']!=request or a['base']!=i.slice_ref
            or a['material'].scope!=request.history_scope or a['empirical_state']!='OBSERVED'
            or a['selection'] is not None or a['route_probability'] is not None
            or any(out[k] is not None for k in ('selected_law','observed_joint_with_context','actor'))):
        raise DiscoveryHold('changed or issuing incumbent continuation answer')
    _still_admitted(p.inquiry,admitted,root_limits)
    # Check the live source and every independently warranted operand again.
    current,_=recipient_fields(study,finding,i,admitted,root_limits or {})
    if (current!=p.recipient or calls!=study.calls or intent not in admitted or p not in admitted
            or p.recipient not in admitted or any(x not in admitted for x in _dependencies(e))):
        raise DiscoveryHold('source or admission changed during continuation')
    return out
