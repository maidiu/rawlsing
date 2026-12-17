"""A116 observed closures nominate independently qualified scientific probes.

Closure incidence is descriptive, not a negative membership fact, shared
measurement, or explanatory mechanism. B155 supplies four-grade evidence.
"""
from dataclasses import asdict,dataclass,replace
import json
from UNIVERSAL_EVIDENCE_INTERFACE import Entity,canonical,digest
from UNIVERSAL_CONCEPT_FORMATION import ConceptLattice,induce_concepts
from B155_OBSERVATION_SCIENCE import ScienceHold,_text,_scan_fabric,validate
from B162_STRUCTURAL_ABDUCTION import Probe,StructuralInquiry,_probe
from B167_DISCOVERY_STRUCTURAL_BRIDGE import _context


@dataclass(frozen=True)
class Discovery:
    entity_kind:str
    at:str|None
    context:tuple
    max_attributes:int=128
    max_concepts:int=256
    row_cap:int=100000
    work_cap:int=10000000


@dataclass(frozen=True)
class Case:
    subject:Entity
    at:str|None
    context:tuple
    warrant:str


@dataclass(frozen=True)
class Binding:
    case:Case
    predicate:str
    operand:str
    warrant:str


@dataclass(frozen=True)
class Selection:
    concepts:tuple[str,...]
    cases:tuple[Case,...]
    bindings:tuple[Binding,...]
    warrant:str


@dataclass(frozen=True)
class Prepared:
    discovery:Discovery
    snapshot:str
    lattice_pin:str
    selection:Selection
    proposed:StructuralInquiry
    incidence:tuple
    grade:str
    identity:str


def _lattice(f,d,admitted):
    if (type(d) is not Discovery or not _text(d.entity_kind) or d.at is not None and not _text(d.at)
            or type(d.max_attributes) is not int or not 1<=d.max_attributes<=256
            or type(d.max_concepts) is not int or not 1<=d.max_concepts<=4096
            or type(d.row_cap) is not int or not 1<=d.row_cap<=100000
            or type(d.work_cap) is not int or not 1<=d.work_cap<=10000000):
        raise ScienceHold('invalid bounded concept discovery scope')
    ctx=_context(d.context,canonical,ScienceHold);subjects=set();attrs=set()
    def visit(b,o):
        if (o.status=='ASSERTED' and o.subject.kind==d.entity_kind and (d.at is None or o.at==d.at)
                and all(dict(o.context).get(k)==v for k,v in d.context)):
            subjects.add(o.subject);attrs.add((o.predicate,o.value_json))
    snapshot,_=_scan_fabric(f,admitted,visit,d.row_cap)
    if len(attrs)>d.max_attributes:raise ScienceHold('unsearched concept attribute budget')
    if max(1,len(subjects))*max(1,len(attrs))**2*d.max_concepts*4>d.work_cap:
        raise ScienceHold('unsearched concept closure work budget')
    l=induce_concepts(f,d.entity_kind,at=d.at,context=ctx,max_attributes=d.max_attributes,max_concepts=d.max_concepts)
    if snapshot!=l.snapshot_digest:raise ScienceHold('concept discovery snapshot changed')
    return l


def prepare(f,d,lattice,selection,inquiry,*,admitted):
    if type(admitted) is not tuple or type(lattice) is not ConceptLattice or lattice!=_lattice(f,d,admitted):
        raise ScienceHold('changed A116 concept discovery')
    s=selection
    if (type(s) is not Selection or s not in admitted or not _text(s.warrant)
            or type(s.concepts) is not tuple or not 1<=len(s.concepts)<=8 or not all(_text(x) for x in s.concepts)
            or len(set(s.concepts))!=len(s.concepts) or type(s.cases) is not tuple or not s.cases
            or len(s.concepts)*len(s.cases)>16 or type(s.bindings) is not tuple):
        raise ScienceHold('unadmitted or excessive concept comparison')
    menu={c.id:c for c in lattice.concepts}
    if any(k not in menu or not menu[k].intent for k in s.concepts):raise ScienceHold('unknown or empty-intent concept')
    concepts=tuple(menu[k] for k in s.concepts);cases=set()
    for c in s.cases:
        if (type(c) is not Case or c not in admitted or type(c.subject) is not Entity or c.subject.kind!=d.entity_kind
                or not _text(c.warrant) or c.at is not None and not _text(c.at) or d.at is not None and c.at!=d.at):
            raise ScienceHold('unadmitted concept case scope')
        _context(c.context,canonical,ScienceHold)
        coord=(c.subject,c.at,c.context)
        if coord in cases or any(dict(c.context).get(k)!=v for k,v in d.context):raise ScienceHold('duplicate or unrelated concept case')
        cases.add(coord)
    operands=validate(inquiry,admitted);predicates={p for c in concepts for p,_ in c.intent}
    expected={(c,p) for c in s.cases for p in predicates};bound={};used=set()
    if len(expected)!=len(s.bindings) or len(operands)!=len(s.bindings):raise ScienceHold('inexact concept operand census')
    for b in s.bindings:
        if (type(b) is not Binding or b not in admitted or not all(_text(x) for x in (b.predicate,b.operand,b.warrant))
                or (b.case,b.predicate) not in expected or (b.case,b.predicate) in bound or b.operand not in operands or b.operand in used):
            raise ScienceHold('unadmitted or duplicate concept operand binding')
        if any((l.subject,l.at,l.context,l.predicate)!=(b.case.subject,b.case.at,b.case.context,b.predicate) for l in operands[b.operand].lenses):
            raise ScienceHold('mixed concept case evidence coordinates')
        bound[b.case,b.predicate]=b.operand;used.add(b.operand)
    probes=[];incidence=[]
    for i,c in enumerate(concepts):
        for j,case in enumerate(s.cases):
            exprs=[['eq',bound[case,p],json.loads(v)] for p,v in c.intent]
            e=exprs[0]
            for x in exprs[1:]:e=['and',e,x]
            name=f'concept:{i}:case:{j}'
            if name in operands:raise ScienceHold('concept probe name collision')
            probes.append(Probe(name,f'Qualified conjunction for A116 concept {c.id} in selected case {j}',canonical(e),s.warrant))
            incidence.append((name,c.id,case,case.subject in c.extent))
    proposed=StructuralInquiry(inquiry,tuple(probes),s.warrant)
    p=Prepared(d,lattice.snapshot_digest,digest(asdict(lattice)),s,proposed,tuple(incidence),'OBSERVED_CLOSURE_NOMINATES_QUALIFIED_PROBES_NOT_CLASS_OR_CAUSAL_AUTHORITY','')
    return replace(p,identity=digest({k:v for k,v in asdict(p).items() if k!='identity'}))


def receive(prepared,f,lattice,*,admitted):
    if type(prepared) is not Prepared or prepared!=prepare(f,prepared.discovery,lattice,prepared.selection,prepared.proposed.inquiry,admitted=admitted):
        raise ScienceHold('changed concept comparison nomination')
    result=_probe(prepared.proposed,f,admitted);labels=dict(result['concepts'])
    return dict(observation=result,incidence=tuple((n,k,case,raw,labels[n]) for n,k,case,raw in prepared.incidence),
                grade='OBSERVED_EXTENT_AND_QUALIFIED_EVIDENCE_DISTINCT')
