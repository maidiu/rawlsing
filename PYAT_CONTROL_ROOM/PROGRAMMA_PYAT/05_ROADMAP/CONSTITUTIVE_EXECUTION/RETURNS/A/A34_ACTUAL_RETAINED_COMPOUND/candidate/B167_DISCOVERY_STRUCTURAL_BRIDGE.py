"""Connect A115 descriptive regularities to independently qualified B162 inquiry.

A discovered association supplies a question, not an observation or causal
law. The new probes read their own exact source coordinates in B155/B162.
"""
from dataclasses import asdict, dataclass, replace
from math import comb
import json


@dataclass(frozen=True)
class Discovery:
    entity_kind: str
    at: str | None
    context: tuple
    conditions_per_law: int
    min_support: int
    max_laws: int
    max_questions: int
    row_cap: int
    work_cap: int


@dataclass(frozen=True)
class Binding:
    predicate: str
    value_json: str
    operand: str
    probe: str
    meaning: str
    warrant: str


@dataclass(frozen=True)
class Selection:
    law: str
    question: str
    target_value_json: str
    at: str | None
    context: tuple
    bindings: tuple[Binding, ...]
    warrant: str


@dataclass(frozen=True)
class Prepared:
    discovery: Discovery
    snapshot: str
    discovery_pin: str
    selection: Selection
    proposed: object
    grade: str
    identity: str


def _text(v):
    return type(v) is str and bool(v.strip()) and len(v) <= 4096


def _context(v, canonical, hold):
    if type(v) is not tuple or any(type(p) is not tuple or len(p) != 2 or not _text(p[0]) or type(p[1]) is not str for p in v):
        raise hold('invalid exact discovery context')
    try:
        normalized = tuple(sorted((k, canonical(json.loads(x))) for k,x in v))
    except (ValueError,TypeError,RecursionError) as exc:
        raise hold('invalid discovery context value') from exc
    if normalized != v or len({k for k,_ in v}) != len(v):
        raise hold('noncanonical discovery context')
    return {k:json.loads(x) for k,x in v}


def _bounded(d, subjects, predicates, hold):
    if (type(d) is not Discovery or not _text(d.entity_kind) or (d.at is not None and not _text(d.at))
            or type(d.conditions_per_law) is not int or not 1 <= d.conditions_per_law <= 3
            or type(d.min_support) is not int or not 1 <= d.min_support <= 100000
            or type(d.max_laws) is not int or not 1 <= d.max_laws <= 256
            or type(d.max_questions) is not int or not 1 <= d.max_questions <= 256
            or type(d.row_cap) is not int or not 1 <= d.row_cap <= 100000
            or type(d.work_cap) is not int or not 1 <= d.work_cap <= 10000000):
        raise hold('invalid bounded discovery scope')
    p,n = len(predicates),len(subjects)
    work = p * sum(comb(max(0,p-1),w) for w in range(1,min(d.conditions_per_law,max(0,p-1))+1)) * n
    work += n*(d.max_laws+p)
    if work > d.work_cap:
        raise hold('unsearched A115 discovery work budget')


def _select(record, selection, inquiry, admitted, hold):
    if (type(selection) is not Selection or selection not in admitted or not _text(selection.warrant)
            or type(selection.bindings) is not tuple or not 1 <= len(selection.bindings) <= 4):
        raise hold('unadmitted structural discovery selection')
    laws = tuple(x for x in record.laws if x.id == selection.law)
    questions = tuple(x for x in record.questions if x.id == selection.question)
    if len(laws)!=1 or len(questions)!=1:
        raise hold('unknown discovered law or question')
    law, question = laws[0], questions[0]
    if (question.kind != 'TEST_LAW' or law.id not in question.evidence or question.predicate != law.target
            or question.subject.kind != record.entity_kind or law.scope != record.scope
            or question.at != record.at or question.context != record.context_filter):
        raise hold('unrelated discovered law and question')
    if (selection.target_value_json not in {v for v,_ in law.values}
            or (question.at is not None and selection.at != question.at)
            or (selection.at is not None and not _text(selection.at))
            or any(dict(selection.context).get(k)!=v for k,v in question.context)):
        raise hold('unbound target value or narrower exact context')
    expected = dict((*law.conditions,(law.target,selection.target_value_json)))
    operands = {a.name:a for a in inquiry.operands}
    if len(expected)!=len(selection.bindings) or len(operands)!=len(selection.bindings):
        raise hold('inexact discovery operand census')
    predicates, names, probes = set(),set(),set()
    for b in selection.bindings:
        if (type(b) is not Binding or b not in admitted or any(not _text(x) for x in (b.predicate,b.operand,b.probe,b.meaning,b.warrant))
                or b.predicate not in expected or expected[b.predicate]!=b.value_json
                or b.predicate in predicates or b.operand not in operands or b.operand in names
                or b.probe in probes or b.probe in operands):
            raise hold('unadmitted or unbound discovery probe binding')
        predicates.add(b.predicate);names.add(b.operand);probes.add(b.probe)
        if any(l.subject!=question.subject or l.predicate!=b.predicate or l.at!=selection.at or l.context!=selection.context for l in operands[b.operand].lenses):
            raise hold('mixed subject, date, predicate or context in discovery probe')
    return law,question


def prepare(fabric, discovery, record, selection, inquiry, *, admitted):
    from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
    from UNIVERSAL_INQUIRY_ENGINE import InquiryRecord,inquiry_record
    from B155_OBSERVATION_SCIENCE import ScienceHold,validate,_scan_fabric
    from B162_STRUCTURAL_ABDUCTION import Probe,StructuralInquiry
    if type(admitted) is not tuple or type(record) is not InquiryRecord:
        raise ScienceHold('exact A115 record and independent admissions required')
    _bounded(discovery,(),(),ScienceHold)
    context=_context(discovery.context,canonical,ScienceHold)
    subjects,predicates=set(),set()
    def visit(b,o):
        if (o.status=='ASSERTED' and o.subject.kind==discovery.entity_kind
                and (discovery.at is None or o.at==discovery.at)
                and all(dict(o.context).get(k)==v for k,v in discovery.context)):
            subjects.add(o.subject);predicates.add(o.predicate)
    snapshot,_=_scan_fabric(fabric,admitted,visit,discovery.row_cap)
    _bounded(discovery,subjects,predicates,ScienceHold)
    actual=inquiry_record(fabric,discovery.entity_kind,at=discovery.at,context=context,
        conditions_per_law=discovery.conditions_per_law,min_support=discovery.min_support,
        max_laws=discovery.max_laws,max_questions=discovery.max_questions)
    if actual!=record or snapshot!=record.snapshot_digest:
        raise ScienceHold('changed A115 discovery record')
    if type(selection) is not Selection:
        raise ScienceHold('invalid discovery selection')
    _context(selection.context,canonical,ScienceHold)
    validate(inquiry,admitted)
    law,question=_select(record,selection,inquiry,admitted,ScienceHold)
    probes=tuple(Probe(b.probe,b.meaning,canonical(['eq',b.operand,json.loads(b.value_json)]),b.warrant) for b in selection.bindings)
    proposed=StructuralInquiry(inquiry,probes,selection.warrant)
    p=Prepared(discovery,snapshot,digest(asdict(record)),selection,proposed,
        'DISCOVERED_ASSOCIATION_NOMINATES_INDEPENDENT_STRUCTURAL_QUESTION_NOT_CAUSAL_EVIDENCE','')
    return replace(p,identity=digest({k:v for k,v in asdict(p).items() if k!='identity'}))


def receive(prepared, fabric, record, *, admitted):
    from B155_OBSERVATION_SCIENCE import ScienceHold
    from B162_STRUCTURAL_ABDUCTION import _probe
    if type(prepared) is not Prepared or prepared!=prepare(fabric,prepared.discovery,record,
            prepared.selection,prepared.proposed.inquiry,admitted=admitted):
        raise ScienceHold('changed prepared structural inquiry')
    # B162 requires the structural inquiry and every new probe to be separately admitted.
    return _probe(prepared.proposed,fabric,admitted)
