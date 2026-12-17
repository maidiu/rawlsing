"""Close the evidence-directed material inquiry without rewriting original ledgers.
Answers are observations only when independently admitted. C67 and C68 remain owners.
"""
from dataclasses import dataclass, replace
from C67_MATERIAL_DISCOVERY import DiscoveryHold, digest, revise, _nat
from C68_CONSTITUTIVE_INQUIRY import QuestionPlan, questions, read_material


@dataclass(frozen=True)
class PhaseAnswer:
    ledger_key: str
    phase: str
    value: int | None
    receipt: str
    warrant: str


@dataclass(frozen=True)
class AnswerBatch:
    plan: QuestionPlan
    answers: tuple[PhaseAnswer, ...]
    warrant: str


@dataclass(frozen=True)
class JointAnswerIdentity:
    discovery: str
    ledger: object
    answers: tuple[PhaseAnswer, ...]
    warrant: str


@dataclass(frozen=True)
class PreparedRevision:
    batch: AnswerBatch
    rows: tuple
    grade: str = 'DERIVED_JOINT_LEDGER_CONSTRAINTS__EXTERNAL_ADMISSION_REQUIRED'


@dataclass(frozen=True)
class Revised:
    prepared: PreparedRevision
    before: object
    after: object
    complete_packages: tuple
    unavailable: tuple


def prepare(batch, *, admitted, material_limits=None, inquiry_limits=None):
    if type(batch) is not AnswerBatch or batch not in admitted or not batch.warrant:
        raise DiscoveryHold('unadmitted independent answer batch')
    p=batch.plan
    if type(p) is not QuestionPlan or p not in admitted:
        raise DiscoveryHold('unadmitted original inquiry')
    ml=dict(material_limits or {}); il=dict(inquiry_limits or {})
    if questions(p.material.discovery,p.material.scope,p.access,admitted=admitted,**ml,**il)!=p:
        raise DiscoveryHold('changed original inquiry')
    access={a.ledger.key:a for a in p.access}; by={}; seen=set()
    for a in batch.answers:
        if (type(a) is not PhaseAnswer or a not in admitted or not a.receipt or not a.warrant
                or a.ledger_key not in access or a.phase not in access[a.ledger_key].phases
                or (a.value is not None and not _nat(a.value)) or (a.ledger_key,a.phase) in seen):
            raise DiscoveryHold('unadmitted, duplicate or outside-access phase answer')
        seen.add((a.ledger_key,a.phase));by.setdefault(a.ledger_key,[]).append(a)
    rows=[]
    for k,answers in sorted(by.items()):
        observed={a.phase:a.value for a in answers if a.value is not None}
        if not observed: continue
        old=access[k].ledger
        # All new phase answers for one window share the SAME nuisance variables.
        # Separate rows for each answer would falsely admit incompatible joint states.
        token=digest(JointAnswerIdentity(digest(p.material.discovery),old,tuple(sorted(answers,key=lambda a:a.phase)),batch.warrant))
        rows.append(replace(old,key=old.key+':answer:'+token,
                            receipt=old.receipt+':joint-answer:'+token,**observed))
    return PreparedRevision(batch,tuple(rows))


def receive(prepared, *, admitted, prior=None, material_limits=None, inquiry_limits=None):
    if type(prepared) is not PreparedRevision or prepared not in admitted:
        raise DiscoveryHold('independent prepared revision admission required')
    if prepare(prepared.batch,admitted=admitted,material_limits=material_limits,inquiry_limits=inquiry_limits)!=prepared:
        raise DiscoveryHold('changed prepared revision')
    b=prepared.batch
    if prior is not None:
        if (type(prior) is not Revised or prior not in admitted or prior.prepared.batch.plan!=b.plan
                or any(a not in b.answers and (a.value is not None or not any(
                    (x.ledger_key,x.phase)==(a.ledger_key,a.phase) and x.value is not None for x in b.answers))
                    for a in prior.prepared.batch.answers)):
            raise DiscoveryHold('omitted previously admitted answer')
        if receive(prior.prepared,admitted=admitted,material_limits=material_limits,inquiry_limits=inquiry_limits)!=prior:
            raise DiscoveryHold('changed prior revision')
    old,new=revise(b.plan.material.discovery,prepared.rows,admitted=admitted,**(material_limits or {}))
    if prior is not None and prior.after.state!='UNSEARCHED' and not set(new.alternatives)<=set(prior.after.alternatives):
        raise DiscoveryHold('revision enlarged previous complete support')
    observed={(a.ledger_key,a.phase) for a in b.answers if a.value is not None}
    packages=tuple(p for p in b.plan.packages if set(p)<=observed)
    unavailable=tuple((a.ledger_key,a.phase) for a in b.answers if a.value is None)
    return Revised(prepared,old,new,packages,unavailable)


def consequence(revised, *, admitted, material_limits=None, inquiry_limits=None):
    if type(revised) is not Revised or revised not in admitted or revised.after not in admitted:
        raise DiscoveryHold('independent revised discovery admission required')
    if receive(revised.prepared,admitted=admitted,material_limits=material_limits,inquiry_limits=inquiry_limits)!=revised:
        raise DiscoveryHold('changed revision')
    il={k:v for k,v in (inquiry_limits or {}).items() if k in ('route_budget','cut_budget')}
    return read_material(revised.after,revised.prepared.batch.plan.material.scope,
                         admitted=admitted,**(material_limits or {}),**il)
