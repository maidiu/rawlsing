"""Scientific predicates over U01 heterogeneous observations, not respondent rows.

A qualified operand states what independently admitted source coordinates can
bear on a question. Model concepts compose these propositions; conflicting
and missing evidence remain distinct. Support is not causal identification.
"""
from dataclasses import dataclass
import json
from UNIVERSAL_EVIDENCE_INTERFACE import (
    Bundle, Entity, Source, Observation, EvidenceFabric, MODES, canonical, digest)


class ScienceHold(ValueError):
    pass


@dataclass(frozen=True)
class Lens:
    source: Source
    subject: Entity
    predicate: str
    context: tuple
    at: str | None
    unit: str
    mode: str
    warrant: str


@dataclass(frozen=True)
class Operand:
    name: str
    meaning: str
    lenses: tuple[Lens, ...]
    functional: bool
    warrant: str  # explicit semantic alignment of every lens and its mode


@dataclass(frozen=True)
class Inquiry:
    question: str
    operands: tuple[Operand, ...]
    warrant: str


def _text(s):
    return type(s) is str and bool(s.strip()) and len(s)<=4096


def _coordinate(x):
    return (x.source,x.subject,x.predicate,x.context,x.at,x.unit,x.mode)


def validate(q,admitted):
    if (type(admitted) is not tuple or type(q) is not Inquiry or q not in admitted
            or not _text(q.question) or not _text(q.warrant) or type(q.operands) is not tuple
            or not 1<=len(q.operands)<=64):
        raise ScienceHold('unadmitted observation inquiry')
    names=set()
    for a in q.operands:
        if (type(a) is not Operand or a not in admitted or not _text(a.name) or a.name in names
                or not _text(a.meaning) or not _text(a.warrant) or type(a.functional) is not bool
                or type(a.lenses) is not tuple or not 1<=len(a.lenses)<=64):
            raise ScienceHold('unadmitted or duplicate scientific operand')
        names.add(a.name);seen=set()
        for l in a.lenses:
            if (type(l) is not Lens or l not in admitted or type(l.source) is not Source or l.source not in admitted
                    or type(l.subject) is not Entity or not _text(l.predicate) or not _text(l.warrant)
                    or type(l.context) is not tuple or type(l.unit) is not str or l.mode not in MODES
                    or (l.at is not None and not _text(l.at))):
                raise ScienceHold('unadmitted or invalid source lens')
            if any(type(p) is not tuple or len(p)!=2 or not _text(p[0]) or type(p[1]) is not str for p in l.context):
                raise ScienceHold('invalid exact lens context')
            try: norm=tuple(sorted((k,canonical(json.loads(v))) for k,v in l.context))
            except (ValueError,TypeError,RecursionError) as e:raise ScienceHold('invalid lens context') from e
            if norm!=l.context or len({k for k,_ in norm})!=len(norm) or _coordinate(l) in seen:
                raise ScienceHold('duplicate or noncanonical source coordinate')
            seen.add(_coordinate(l))
    return {a.name:a for a in q.operands}


def read(q,fabric,*,admitted,row_cap=100000):
    """Reopen exact U01 active bundles; no bare source label grants admission."""
    validate(q,admitted)
    if type(fabric) is not EvidenceFabric or type(row_cap) is not int or row_cap<1:
        raise ScienceHold('invalid fabric or row budget')
    # Reconstruct U01's public state rather than trusting its mutable index.
    f=EvidenceFabric(fabric.history,fabric.active,fabric.revoked)
    if f.snapshot_digest!=fabric.snapshot_digest or f.export_graph()!=fabric.export_graph():
        raise ScienceHold('changed evidence fabric index')
    wanted={_coordinate(l) for a in q.operands for l in a.lenses}; index={k:[] for k in wanted};count=0
    for b in f.history:
        if b.id!=digest(b.data()):raise ScienceHold('changed retained bundle identity')
        if b.id not in f.active:continue
        if type(b) is not Bundle or b not in admitted or b.source not in admitted:
            raise ScienceHold('unadmitted active evidence bundle')
        for o in b.observations:
            count+=1
            if count>row_cap:raise ScienceHold('unsearched observation budget')
            if type(o) is not Observation or o.source!=b.source:raise ScienceHold('changed observation source')
            k=_coordinate(o)
            if k in index:index[k].append((b.id,digest(o.data()),o.status,o.value_json))
    return dict(snapshot=f.snapshot_digest,operands={a.name:tuple(sorted(set(r for l in a.lenses for r in index[_coordinate(l)]))) for a in q.operands},visited=count)


def compile_packet(packet,names,*,node_cap=256):
    """Open named predicates, finite explicit grammar; no executable model code."""
    if type(node_cap) is not int or node_cap<1:raise ScienceHold('invalid scientific expression budget')
    if type(packet) is not dict or set(packet)!={'reason','concepts','rivals'} or not _text(packet['reason']):
        raise ScienceHold('invalid observation scientific packet')
    if type(packet['concepts']) is not list or len(packet['concepts'])>16 or type(packet['rivals']) is not list or not 2<=len(packet['rivals'])<=8:
        raise ScienceHold('bounded named concepts and plural rivals required')
    defs={};compiled={};active=set();count=0;used=set()
    for d in packet['concepts']:
        if type(d) is not dict or set(d)!={'name','meaning','expr'} or not _text(d['name']) or not _text(d['meaning']) or d['name'] in defs or d['name'] in names:
            raise ScienceHold('invalid or duplicate proposed concept')
        defs[d['name']]=d
    def expr(e,depth=0):
        nonlocal count
        count+=1
        if count>node_cap or depth>32:raise ScienceHold('scientific expression cap')
        if type(e) is not list or not e or type(e[0]) is not str:raise ScienceHold('invalid proposition')
        op,*v=e
        if op=='eq' and len(v)==2 and type(v[0]) is str and v[0] in names:
            try:raw=canonical(v[1])
            except (ValueError,RecursionError) as exc:raise ScienceHold('invalid proposed value') from exc
            if len(raw.encode())>4096:raise ScienceHold('proposed value cap')
            return op,v[0],raw
        if op=='concept' and len(v)==1 and type(v[0]) is str and v[0] in defs:
            n=v[0];used.add(n)
            if n in active:raise ScienceHold('cyclic concept')
            if n not in compiled:
                active.add(n);compiled[n]=expr(defs[n]['expr'],depth+1);active.remove(n)
            return op,n
        if op in ('and','or','not') and len(v)==(1 if op=='not' else 2):return op,*(expr(x,depth+1) for x in v)
        raise ScienceHold('unbound scientific operation')
    rivals=[];seen=set()
    for r in packet['rivals']:
        if type(r) is not dict or set(r)!={'name','account','claims'} or not _text(r['name']) or not _text(r['account']) or r['name'] in seen or type(r['claims']) is not list or not 1<=len(r['claims'])<=16:
            raise ScienceHold('invalid scientific rival')
        seen.add(r['name']);rivals.append((r['name'],r['account'],tuple(expr(e) for e in r['claims'])))
    if used!=set(defs):raise ScienceHold('unused scientific concept')
    return dict(reason=packet['reason'],concepts=tuple((k,defs[k]['meaning'],compiled[k]) for k in sorted(compiled)),rivals=tuple(rivals))


def assess(q,fabric,packet,*,admitted,row_cap=100000,node_cap=256):
    """Four-valued support: positive, negative, both, neither; no explosion.

    An asserted different value defeats an equality only under an independently
    warranted functional interpretation. Denial of a different value is not
    positive evidence. Conjunction is a scoped evidential assessment, never
    a claim that source records co-observe the same individuals or events.
    """
    operands=validate(q,admitted);source=read(q,fabric,admitted=admitted,row_cap=row_cap)
    p=compile_packet(packet,operands,node_cap=node_cap);defs={n:e for n,_,e in p['concepts']};atoms={};memo={}
    def atom(name,value):
        key=(name,value)
        if key not in atoms:
            rows=source['operands'][name];pos=[];neg=[];other=[]
            for row in rows:
                _,_,status,v=row
                if status=='ASSERTED' and v==value:pos.append(row)
                elif (status=='DENIED' and v==value) or (status=='ASSERTED' and v!=value and operands[name].functional):neg.append(row)
                else:other.append(row)
            atoms[key]=(tuple(pos),tuple(neg),tuple(other))
        return bool(atoms[key][0]),bool(atoms[key][1])
    def ev(e):
        op,*v=e
        if op=='eq':return atom(*v)
        if op=='concept':
            if v[0] not in memo:memo[v[0]]=ev(defs[v[0]])
            return memo[v[0]]
        a,b=ev(v[0])
        if op=='not':return b,a
        c,d=ev(v[1])
        return (a and c,b or d) if op=='and' else (a or c,b and d)
    def label(v):return {(True,False):'SUPPORTED_ONLY',(False,True):'COUNTERSUPPORTED_ONLY',(True,True):'CONFLICTED',(False,False):'UNRESOLVED'}[v]
    results=[]
    for n,_,claims in p['rivals']:
        flags=tuple(ev(e) for e in claims);results.append((n,label((all(a for a,_ in flags),any(b for _,b in flags))),tuple(map(label,flags))))
    return dict(grade='SCOPED_EVIDENTIAL_SUPPORT_NOT_CAUSAL_IDENTIFICATION',snapshot=source['snapshot'],compiled=p,rivals=tuple(results),concepts=tuple((n,label(memo[n])) for n in sorted(memo)),
                atoms=tuple((n,v,label((bool(a),bool(b))),a,b,c) for (n,v),(a,b,c) in sorted(atoms.items())),visited=source['visited'])
