"""Independently qualified operands for the non-survey scientific compiler.

Meanings and pair correspondences are admitted premises, not evidence that a
conjecture is true. Do not compare counts just because both are integers.
"""
from dataclasses import dataclass
from B149_HISTORICAL_SCIENCE import ScienceHold, compile_packet, assess


@dataclass(frozen=True)
class Meaning:
    target: object  # exact incumbent C91 Target
    quantity: str   # local, independently warranted comparison scale identity
    description: str
    warrant: str


@dataclass(frozen=True)
class Correspondence:
    left: object
    right: object
    warrant: str    # explicit commensurability, not empirical equality


@dataclass(frozen=True)
class QualifiedInquiry:
    inquiry: object
    meanings: tuple
    correspondences: tuple
    warrant: str


def _text(v):
    return type(v) is str and bool(v.strip()) and len(v)<=4096


def validate(q, admitted):
    """This checks exact supplied admissions, never issues them."""
    if (type(q) is not QualifiedInquiry or type(admitted) is not tuple or q not in admitted
            or not _text(q.warrant) or q.inquiry not in admitted
            or type(q.meanings) is not tuple or type(q.correspondences) is not tuple):
        raise ScienceHold('unadmitted qualified historical inquiry')
    targets=tuple(q.inquiry.targets)
    if not targets or len(targets)>64 or len({t.key for t in targets})!=len(targets):
        raise ScienceHold('invalid historical target census')
    by={}
    for m in q.meanings:
        if (type(m) is not Meaning or m not in admitted or m.target not in targets
                or m.target not in admitted or m.target.key in by
                or not all(_text(v) for v in (m.quantity,m.description,m.warrant))):
            raise ScienceHold('unadmitted or duplicate historical meaning')
        by[m.target.key]=m
    if set(by)!={t.key for t in targets}: raise ScienceHold('incomplete target meaning census')
    pairs=set()
    for c in q.correspondences:
        if (type(c) is not Correspondence or c not in admitted or not _text(c.warrant)
                or c.left not in targets or c.right not in targets or c.left==c.right
                or c.left not in admitted or c.right not in admitted):
            raise ScienceHold('unadmitted comparison correspondence')
        a,b=c.left.key,c.right.key; k=frozenset((a,b))
        if k in pairs or by[a].quantity!=by[b].quantity:
            raise ScienceHold('duplicate or dimensionally incompatible correspondence')
        pairs.add(k)
    return by,pairs


def qualify(packet, q, *, admitted, node_cap=256):
    """Translate explicit quantity literals to B149's finite integer grammar.

    Every cross-target arithmetic or comparison requires all relevant pair
    correspondences. A shared name/unit alone is insufficient; no transitive
    authority is inferred. Boolean combinations do not compare quantities.
    Named predicates remain open conjectures and cannot redefine measurements.
    """
    by,pairs=validate(q,admitted)
    if type(node_cap) is not int or node_cap<1: raise ScienceHold('invalid qualification budget')
    if type(packet) is not dict or set(packet)!={'reason','concepts','rivals'}:
        raise ScienceHold('invalid qualified scientific packet')
    if (type(packet['concepts']) is not list or len(packet['concepts'])>16
            or type(packet['rivals']) is not list or not 2<=len(packet['rivals'])<=8):
        raise ScienceHold('bounded concept and rival census required')
    definitions={}; converted={}; active=set(); count=0
    for c in packet['concepts']:
        if type(c) is not dict or set(c)!={'name','meaning','expr'} or not _text(c['name']) or c['name'] in definitions:
            raise ScienceHold('invalid qualified concept')
        definitions[c['name']]=c
    def concept(n):
        if n not in definitions or n in active: raise ScienceHold('unknown or cyclic concept')
        if n not in converted:
            active.add(n); kind,_,_,v=walk(definitions[n]['expr'],0);active.remove(n)
            if kind!='bool': raise ScienceHold('concept must be a predicate')
            converted[n]=v
        return 'bool',None,frozenset(),['concept',n]
    def walk(v,depth):
        nonlocal count
        count+=1
        if count>node_cap or depth>32: raise ScienceHold('qualified expression budget exceeded')
        if type(v) is not list or not v or type(v[0]) is not str: raise ScienceHold('invalid qualified expression')
        op,*a=v
        if op=='target' and len(a)==1 and type(a[0]) is str and a[0] in by:
            return 'quantity',by[a[0]].quantity,frozenset(a),v[:]
        if op=='quantity' and len(a)==2 and type(a[0]) is str and a[0] in {m.quantity for m in by.values()} and type(a[1]) is int and abs(a[1])<=10**12:
            return 'quantity',a[0],frozenset(),['int',a[1]]
        if op=='concept' and len(a)==1 and type(a[0]) is str:return concept(a[0])
        if op not in ('add','sub','eq','lt','le','gt','ge','and','or','not') or len(a)!=(1 if op=='not' else 2):
            raise ScienceHold('unbound qualified operation or untyped literal')
        children=tuple(walk(x,depth+1) for x in a)
        if op in ('and','or','not'):
            if any(x[0]!='bool' for x in children): raise ScienceHold('Boolean predicate required')
            return 'bool',None,frozenset(),[op,*(x[3] for x in children)]
        x,y=children
        if x[0]!='quantity' or y[0]!='quantity' or x[1]!=y[1]:
            raise ScienceHold('incommensurate scientific quantities')
        if any(frozenset((i,j)) not in pairs for i in x[2] for j in y[2] if i!=j):
            raise ScienceHold('missing explicit cross-target correspondence')
        return ('quantity' if op in ('add','sub') else 'bool'),x[1],x[2]|y[2],[op,x[3],y[3]]
    rivals=[]
    for r in packet['rivals']:
        if type(r) is not dict or set(r)!={'name','account','claims'} or type(r['claims']) is not list or not 1<=len(r['claims'])<=16:
            raise ScienceHold('invalid qualified rival')
        cs=tuple(walk(v,0) for v in r['claims'])
        if any(v[0]!='bool' for v in cs): raise ScienceHold('qualified rival claim must be predicate')
        rivals.append(dict(r,claims=[v[3] for v in cs]))
    if set(converted)!=set(definitions): raise ScienceHold('unused qualified concept')
    plain=dict(reason=packet['reason'],rivals=rivals,
               concepts=[dict(c,expr=converted[c['name']]) for c in packet['concepts']])
    compile_packet(plain,tuple(by),node_cap=node_cap)
    return plain


def context(q, *, admitted):
    """Exact local meaning and pair warrants for semantic solicitation."""
    by,pairs=validate(q,admitted)
    return dict(targets={k:dict(quantity=m.quantity,description=m.description,
        warrant=m.warrant,cut=m.target.cut,feature=dict(component=m.target.feature.component,
        kind=m.target.feature.kind,selector=m.target.feature.selector,warrant=m.target.feature.warrant))
        for k,m in by.items()},correspondences=[dict(left=c.left.key,right=c.right.key,warrant=c.warrant) for c in q.correspondences],
        qualification='EXPLICIT_OPERAND_CORRESPONDENCE_NOT_TRUTH_OF_CONJECTURE')


def assess_qualified(support,packet,q,*,admitted,node_cap=256,**limits):
    if support.targets!=tuple((t.cut,t.key) for t in q.inquiry.targets):
        raise ScienceHold('scientific target scope changed')
    plain=qualify(packet,q,admitted=admitted,node_cap=node_cap)
    return assess(support,plain,**limits)
