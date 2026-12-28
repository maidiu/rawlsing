"""Source-qualified multi-entity relational science on A122/U07.

Map exact B155 operand readings to typed relation propositions. Positive
closure is a conditional consequence of independently qualified rules, not
new source evidence. Explicit denials remain separate and an absent fact
is unresolved. A retained first proof is not a census of all proofs.
"""
from dataclasses import asdict,dataclass,replace
from math import prod
import json
from UNIVERSAL_EVIDENCE_INTERFACE import canonical,digest
from UNIVERSAL_RELATIONAL_ONTOLOGY_COMPOSITION import (RelationSchema,RelationalFact,RelationalRule,
    compose_relations,_validate_fact,_validate_rule)
from B155_OBSERVATION_SCIENCE import Inquiry,ScienceHold,_text,validate,read


@dataclass(frozen=True)
class Mapping:
    operand:str
    value_json:str
    fact:RelationalFact
    warrant:str


@dataclass(frozen=True)
class Probe:
    name:str
    fact:RelationalFact
    meaning:str
    warrant:str


@dataclass(frozen=True)
class Limits:
    rounds:int=16
    facts:int=4096
    work:int=2000000


@dataclass(frozen=True)
class GraphInquiry:
    inquiry:Inquiry
    at:str | None
    context:tuple
    schemas:tuple[RelationSchema,...]
    rules:tuple[RelationalRule,...]
    mappings:tuple[Mapping,...]
    probes:tuple[Probe,...]
    limits:Limits
    warrant:str


def _scope(q,admitted):
    if (type(q) is not GraphInquiry or type(admitted) is not tuple or q not in admitted or not _text(q.warrant)
            or type(q.inquiry) is not Inquiry or type(q.context) is not tuple or type(q.limits) is not Limits
            or (q.at is not None and not _text(q.at))):raise ScienceHold('unadmitted relational scientific inquiry')
    c=q.limits
    if any(type(v) is not int or not 1<=v<=n for v,n in ((c.rounds,64),(c.facts,32768),(c.work,10000000))):
        raise ScienceHold('invalid relational scientific budget')
    operands=validate(q.inquiry,admitted)
    if any(l.at!=q.at or l.context!=q.context for a in operands.values() for l in a.lenses):
        raise ScienceHold('cross-cut or cross-context relational composition requires separate alignment')
    if type(q.schemas) is not tuple or not 1<=len(q.schemas)<=64 or any(type(s) is not RelationSchema or s not in admitted or len(s.roles)>8 for s in q.schemas):
        raise ScienceHold('unadmitted relational schema census')
    schemas={s.name:s for s in q.schemas}
    if len(schemas)!=len(q.schemas):raise ScienceHold('duplicate relation schema')
    if (type(q.rules) is not tuple or len(q.rules)>64 or any(type(r) is not RelationalRule or r not in admitted for r in q.rules)
            or len({r.name for r in q.rules})!=len(q.rules)):raise ScienceHold('unadmitted relational rule census')
    for r in q.rules:_validate_rule(r,schemas)
    if type(q.mappings) is not tuple or not 1<=len(q.mappings)<=512 or type(q.probes) is not tuple or not 1<=len(q.probes)<=16:
        raise ScienceHold('bounded relational mapping and probe census required')
    facts={};seen=set();used=set()
    for m in q.mappings:
        if (type(m) is not Mapping or m not in admitted or not _text(m.operand) or m.operand not in operands
                or not _text(m.warrant) or type(m.value_json) is not str or len(m.value_json.encode())>4096):
            raise ScienceHold('unadmitted or invalid relational source correspondence')
        try:raw=canonical(json.loads(m.value_json))
        except (ValueError,RecursionError) as e:raise ScienceHold('invalid relational value correspondence') from e
        if raw!=m.value_json:raise ScienceHold('noncanonical relational value correspondence')
        fact=_validate_fact(m.fact,schemas);key=m.operand,raw,fact.id
        if key in seen:raise ScienceHold('duplicate relational source correspondence')
        seen.add(key);used.add(m.operand);facts[fact.id]=fact
    if used!=set(operands):raise ScienceHold('unmapped relational source operand')
    names=set()
    for p in q.probes:
        if (type(p) is not Probe or p not in admitted or not all(_text(x) for x in (p.name,p.meaning,p.warrant))
                or p.name in names):raise ScienceHold('unadmitted or duplicate relational probe')
        names.add(p.name);_validate_fact(p.fact,schemas)
    # Composition can introduce no entity absent from its source fact universe.
    entities={e for f in facts.values() for _,e in f.bindings}
    bounds={n:prod(sum(e.kind==dict(s.role_kinds)[r] for e in entities) if r in dict(s.role_kinds) else len(entities) for r in s.roles)
            for n,s in schemas.items()}
    # Only result relations can grow; source-only relations need their mapped census.
    results={r.result for r in q.rules}
    for n in schemas:
        if n not in results:bounds[n]=sum(f.relation==n for f in facts.values())
    upper=sum(bounds.values())
    work=2*c.rounds*sum(bounds[r.left]*bounds[r.right]*(1+len(r.joins)+len(r.projections)) for r in q.rules)
    if upper>c.facts or work>c.work:raise ScienceHold('unsearched relational closure envelope budget')
    return schemas,facts,work


def _clean_closure(facts,positive,negative,schemas,rules,rounds):
    # One native rule pass uses a fixed input pool. Remove contradicted
    # conclusions before they can be recruited by a later rule or round.
    pool={k:facts[k] for k in sorted(positive-negative)};derivations={}
    for _ in range(rounds):
        before=len(pool)
        for rule in rules:
            c=compose_relations(tuple(pool.values()),schemas,(rule,),max_rounds=1)
            for f in c.facts:
                if f.id not in negative and f.id not in pool:pool[f.id]=f
            for d in c.derivations:
                if d.conclusion in pool:derivations.setdefault(d.conclusion,d)
        if len(pool)==before:return pool,derivations
    raise ScienceHold('unsearched nonconflicted relational closure')


def _proof(k,roots,derivations):
    seen=set();leaves=set();todo=[k]
    while todo:
        n=todo.pop()
        if n in seen:continue
        seen.add(n)
        if n in roots:leaves.add(n)
        elif n in derivations:todo.extend(derivations[n].premises)
        else:raise ScienceHold('unrooted relational derivation')
    return tuple(sorted(leaves)),seen


def _assess_read(q,source,admitted):
    schemas,facts,work=_scope(q,admitted)
    if set(source['operands'])!={a.name for a in q.inquiry.operands}:raise ScienceHold('changed relational source operand census')
    direct={k:[set(),set(),set(),set(),set()] for k in facts};mapping_rows=[]
    for m in q.mappings:
        row=[set(),set(),set(),set(),set()]
        for x in source['operands'][m.operand]:
            if x[3]!=m.value_json:i=4
            else:i={'ASSERTED':0,'DENIED':1,'MISSING':2,'UNKNOWN':3}[x[2]]
            row[i].add(x);direct[m.fact.id][i].add(x)
        mapping_rows.append((digest(asdict(m)),m.fact.id,tuple(tuple(sorted(v)) for v in row)))
    positive={k for k,v in direct.items() if v[0]};negative={k for k,v in direct.items() if v[1]}
    closure=compose_relations(tuple(facts[k] for k in sorted(positive)),schemas,q.rules,max_rounds=q.limits.rounds)
    if not closure.complete or len(closure.facts)>q.limits.facts:raise ScienceHold('unsearched relational closure')
    present={f.id for f in closure.facts};proofs={d.conclusion:d for d in closure.derivations}
    clean,clean_proofs=_clean_closure(facts,positive,negative,schemas,q.rules,q.limits.rounds)
    rows=[];constraints=[]
    for p in sorted(q.probes,key=lambda p:p.name):
        k=p.fact.id;yes=k in present;no=k in negative
        label={(True,False):'SUPPORTED_ONLY',(False,True):'COUNTERSUPPORTED_ONLY',(True,True):'CONFLICTED',(False,False):'UNRESOLVED'}[yes,no]
        roots,nodes=_proof(k,positive,proofs) if yes else ((),set())
        clean_roots,_=_proof(k,positive-negative,clean_proofs) if k in clean else ((),set())
        # A positive consequence with only contradicted proof paths is not
        # exclusive evidence for a structural hypothesis. Do not invent denial.
        constraint='UNRESOLVED' if label=='SUPPORTED_ONLY' and k not in clean else label
        rows.append((p.name,k,label,roots,tuple(sorted(nodes&negative)),clean_roots))
        constraints.append((p.name,constraint))
    return dict(grade='QUALIFIED_RELATIONAL_CONSEQUENCES_NOT_NEW_EVIDENCE_OR_CAUSAL_IDENTIFICATION',snapshot=source['snapshot'],
        concepts=tuple(constraints),logical_concepts=tuple((row[0],row[2]) for row in rows),probes=tuple(rows),
        nonconflicted_facts=tuple(sorted(clean)),nonconflicted_derivations=tuple(asdict(d) for _,d in sorted(clean_proofs.items())),
        direct=tuple((k,tuple(tuple(sorted(v)) for v in direct[k])) for k in sorted(direct)),mapping_rows=tuple(mapping_rows),
        closure=asdict(closure),composition_work_bound=work,visited=source['visited'])


def assess(q,fabric,*,admitted):
    _scope(q,admitted)
    return _assess_read(q,read(q.inquiry,fabric,admitted=admitted),admitted)
