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


@dataclass(frozen=True)
class RelationPair:
    left: Lens
    right: Lens
    warrant: str  # independently qualified comparison, not co-observation


@dataclass(frozen=True)
class Relation:
    name: str
    left: str
    right: str
    pairs: tuple[RelationPair, ...]
    kind: str  # CANONICAL_EQUALITY or INTEGER_ORDER
    warrant: str


@dataclass(frozen=True)
class RelationalInquiry(Inquiry):
    relations: tuple[Relation, ...] = ()


@dataclass(frozen=True)
class NominatedInquiry(RelationalInquiry):
    nomination: str = ''
    predecessor: str | None = None
    motivation: str = ''


REL_OPS={'CANONICAL_EQUALITY':('eq','ne'), 'INTEGER_ORDER':('eq','ne','lt','le','gt','ge')}


def relation_menu(q):
    return q.relations if type(q) in (RelationalInquiry,NominatedInquiry) else ()


def _text(s):
    return type(s) is str and bool(s.strip()) and len(s)<=4096


def _coordinate(x):
    return (x.source,x.subject,x.predicate,x.context,x.at,x.unit,x.mode)


def _pin(x):return type(x) is str and len(x)==64 and all(c in '0123456789abcdef' for c in x)


def _validate_lens(l,admitted):
    if (type(l) is not Lens or l not in admitted or type(l.source) is not Source or l.source not in admitted
            or type(l.subject) is not Entity or not _text(l.predicate) or not _text(l.warrant)
            or type(l.context) is not tuple or type(l.unit) is not str or l.mode not in MODES
            or (l.at is not None and not _text(l.at))):
        raise ScienceHold('unadmitted or invalid source lens')
    if any(type(p) is not tuple or len(p)!=2 or not _text(p[0]) or type(p[1]) is not str for p in l.context):
        raise ScienceHold('invalid exact lens context')
    try: norm=tuple(sorted((k,canonical(json.loads(v))) for k,v in l.context))
    except (ValueError,TypeError,RecursionError) as e:raise ScienceHold('invalid lens context') from e
    if norm!=l.context or len({k for k,_ in norm})!=len(norm):
        raise ScienceHold('noncanonical source coordinate')


def validate(q,admitted):
    if (type(admitted) is not tuple or type(q) not in (Inquiry,RelationalInquiry,NominatedInquiry) or q not in admitted
            or not _text(q.question) or not _text(q.warrant) or type(q.operands) is not tuple
            or not 1<=len(q.operands)<=64):
        raise ScienceHold('unadmitted observation inquiry')
    if type(q) is NominatedInquiry and (not _pin(q.nomination) or q.predecessor is not None and not _pin(q.predecessor) or not _text(q.motivation)):
        raise ScienceHold('invalid nominated inquiry identity or motivation')
    names=set()
    for a in q.operands:
        if (type(a) is not Operand or a not in admitted or not _text(a.name) or a.name in names
                or not _text(a.meaning) or not _text(a.warrant) or type(a.functional) is not bool
                or type(a.lenses) is not tuple or not 1<=len(a.lenses)<=64):
            raise ScienceHold('unadmitted or duplicate scientific operand')
        names.add(a.name);seen=set()
        for l in a.lenses:
            _validate_lens(l,admitted)
            if _coordinate(l) in seen:raise ScienceHold('duplicate source coordinate')
            seen.add(_coordinate(l))
    operands={a.name:a for a in q.operands}
    relations=relation_menu(q);seen=set()
    if type(relations) is not tuple or len(relations)>64:raise ScienceHold('invalid scientific relation menu')
    for r in relations:
        if (type(r) is not Relation or r not in admitted or not _text(r.name) or r.name in names or r.name in seen
                or type(r.left) is not str or type(r.right) is not str or r.left==r.right
                or r.left not in operands or r.right not in operands or not _text(r.warrant)
                or type(r.kind) is not str or r.kind not in REL_OPS or type(r.pairs) is not tuple or not 1<=len(r.pairs)<=64):
            raise ScienceHold('unadmitted or unbound scientific relation')
        seen.add(r.name);pairs=set()
        for pair in r.pairs:
            if (type(pair) is not RelationPair or pair not in admitted or not _text(pair.warrant)
                    or pair.left not in operands[r.left].lenses or pair.right not in operands[r.right].lenses
                    or pair.left.unit!=pair.right.unit or _coordinate(pair.left)==_coordinate(pair.right)
                    or r.kind=='INTEGER_ORDER' and (not pair.left.unit or not operands[r.left].functional or not operands[r.right].functional)):
                raise ScienceHold('unadmitted or incommensurate scientific lens pair')
            key=(_coordinate(pair.left),_coordinate(pair.right))
            if key in pairs:raise ScienceHold('duplicate scientific lens pair')
            pairs.add(key)
    return operands


def _scan_fabric(fabric,admitted,visitor,row_cap):
    """One shared checked U01 traversal; visitors confer no admission."""
    if type(fabric) is not EvidenceFabric or type(admitted) is not tuple or type(row_cap) is not int or row_cap<1:
        raise ScienceHold('invalid fabric or row budget')
    f=EvidenceFabric(fabric.history,fabric.active,fabric.revoked)
    if f.snapshot_digest!=fabric.snapshot_digest or f.export_graph()!=fabric.export_graph():
        raise ScienceHold('changed evidence fabric index')
    count=0
    for b in f.history:
        if b.id!=digest(b.data()):raise ScienceHold('changed retained bundle identity')
        if b.id not in f.active:continue
        if type(b) is not Bundle or b not in admitted or b.source not in admitted:
            raise ScienceHold('unadmitted active evidence bundle')
        for o in b.observations:
            count+=1
            if count>row_cap:raise ScienceHold('unsearched observation budget')
            if type(o) is not Observation or o.source!=b.source:raise ScienceHold('changed observation source')
            visitor(b,o)
    return f.snapshot_digest,count


def read(q,fabric,*,admitted,row_cap=100000):
    """Reopen exact U01 active bundles; no bare source label grants admission."""
    validate(q,admitted)
    wanted={_coordinate(l) for a in q.operands for l in a.lenses};index={k:[] for k in wanted}
    def visit(b,o):
        k=_coordinate(o)
        if k in index:index[k].append((b.id,digest(o.data()),o.status,o.value_json))
    snapshot,count=_scan_fabric(fabric,admitted,visit,row_cap)
    result=dict(snapshot=snapshot,operands={a.name:tuple(sorted(set(r for l in a.lenses for r in index[_coordinate(l)]))) for a in q.operands},visited=count)
    relations=relation_menu(q)
    if relations:
        result['relations']={r.name:tuple((tuple(sorted(set(index[_coordinate(p.left)]))),tuple(sorted(set(index[_coordinate(p.right)])))) for p in r.pairs) for r in relations}
    return result


def compile_packet(packet,names,*,node_cap=256,relations=None):
    """Open named predicates, finite explicit grammar; no executable model code."""
    if type(node_cap) is not int or node_cap<1:raise ScienceHold('invalid scientific expression budget')
    if type(packet) is not dict or set(packet)!={'reason','concepts','rivals'} or not _text(packet['reason']):
        raise ScienceHold('invalid observation scientific packet')
    if type(packet['concepts']) is not list or len(packet['concepts'])>16 or type(packet['rivals']) is not list or not 2<=len(packet['rivals'])<=8:
        raise ScienceHold('bounded named concepts and plural rivals required')
    relations={} if relations is None else relations
    defs={};compiled={};active=set();count=0;used=set()
    for d in packet['concepts']:
        if type(d) is not dict or set(d)!={'name','meaning','expr'} or not _text(d['name']) or not _text(d['meaning']) or d['name'] in defs or d['name'] in names or d['name'] in relations:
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
        if op=='rel' and len(v)==2 and type(v[0]) is str and v[0] in relations and type(v[1]) is str and v[1] in REL_OPS[relations[v[0]].kind]:
            return op,v[0],v[1]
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


def assess(q,fabric,packet,*,admitted,row_cap=100000,node_cap=256,pair_cap=100000):
    """Four-valued support: positive, negative, both, neither; no explosion.

    An asserted different value defeats an equality only under an independently
    warranted functional interpretation. Denial of a different value is not
    positive evidence. Conjunction is a scoped evidential assessment, never
    a claim that source records co-observe the same individuals or events.
    """
    operands=validate(q,admitted);source=read(q,fabric,admitted=admitted,row_cap=row_cap)
    return _assess_read(q,source,packet,operands,node_cap=node_cap,pair_cap=pair_cap)


def _assess_read(q,source,packet,operands,*,node_cap=256,pair_cap=100000):
    """Internal evaluation of an already qualified read; no admission or source authority."""
    if type(pair_cap) is not int or pair_cap<1:raise ScienceHold('invalid scientific relation budget')
    relations={r.name:r for r in relation_menu(q)};pairs={};visited_pairs=0
    p=compile_packet(packet,operands,node_cap=node_cap,relations=relations);defs={n:e for n,_,e in p['concepts']};atoms={};memo={}
    def relational(name,op):
        nonlocal visited_pairs
        key=(name,op)
        if key not in pairs:
            yes=no=0;positive=negative=None;kind=relations[name].kind
            for i,(left,right) in enumerate(source['relations'][name]):
                a=tuple(x for x in left if x[2]=='ASSERTED');b=tuple(x for x in right if x[2]=='ASSERTED')
                if kind=='INTEGER_ORDER':
                    if any(type(json.loads(x[3])) is not int for x in (*a,*b)):
                        raise ScienceHold('noninteger assertion on qualified integer relation')
                visited_pairs+=len(a)*len(b)
                if visited_pairs>pair_cap:raise ScienceHold('unsearched scientific relation budget')
                for x in a:
                    for y in b:
                        u,v=(json.loads(x[3]),json.loads(y[3])) if kind=='INTEGER_ORDER' else (x[3],y[3])
                        if op=='eq':ok=u==v
                        elif op=='ne':ok=u!=v
                        elif op=='lt':ok=u<v
                        elif op=='le':ok=u<=v
                        elif op=='gt':ok=u>v
                        else:ok=u>=v
                        if ok:
                            yes+=1
                            if positive is None:positive=(i,x,y)
                        else:
                            no+=1
                            if negative is None:negative=(i,x,y)
            pairs[key]=(yes,no,positive,negative)
        return bool(pairs[key][0]),bool(pairs[key][1])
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
        if op=='rel':return relational(*v)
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
    result=dict(grade='SCOPED_EVIDENTIAL_SUPPORT_NOT_CAUSAL_IDENTIFICATION',snapshot=source['snapshot'],compiled=p,rivals=tuple(results),concepts=tuple((n,label(memo[n])) for n in sorted(memo)),
                atoms=tuple((n,v,label((bool(a),bool(b))),a,b,c) for (n,v),(a,b,c) in sorted(atoms.items())),visited=source['visited'])
    if relations:
        result['relation_assessment']=tuple((n,op,label((bool(y),bool(no))),y,no,p1,p2) for (n,op),(y,no,p1,p2) in sorted(pairs.items()))
        result['relation_pair_visits']=visited_pairs
        result['relation_grade']='PAIRED_ASSERTION_ALTERNATIVES_NOT_JOINT_OBSERVATIONS_OR_CAUSAL_IDENTIFICATION'
    return result
