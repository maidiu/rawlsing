"""Relationally constrained conditional access over C103's exact outcomes.
A row is a hypothesis about one common law and access decisions, not an issuer.
Unspecified grants remain free; admitted relations are exhaustive only in scope.
"""
from dataclasses import dataclass
from itertools import product


class RelationHold(RuntimeError):
    pass


@dataclass(frozen=True)
class Relation:
    inquiry: object  # exact C104 Inquiry
    key: str
    axes: tuple       # offered empirical projections, in row order
    grants: tuple     # (original field scope, activity key), in row order
    rows: tuple       # (tuple of complete count projections, tuple of bools)
    source: str
    warrant: str      # independent warrant of complete allowed joint rows


@dataclass(frozen=True)
class Result:
    inquiry: object
    conditional: object
    relations: tuple
    receipts: tuple
    cubes: tuple      # (law index, partial grant assignments)
    bounds: tuple
    query_bounds: tuple
    packages: tuple | None
    counterexample: tuple | None
    state: str
    selected: None = None
    probability: None = None


def _merge(a,b):
    if any(k in a and a[k]!=v for k,v in b.items()):return None
    return {**a,**b}


def _canonical(cubes):
    # A less restricted cube subsumes its own more restricted completion.
    out=[]
    for c in sorted(set(frozenset(x.items()) for x in cubes),key=lambda x:(len(x),repr(sorted(x)))):
        if not any(x<=c for x in out):out.append(c)
    return tuple(dict(x) for x in out)


def _join(laws,relations,known,counts,budget):
    """Indexed natural join; conserve the incumbent logical work budget."""
    out=[];checks=0;indices={}
    for j in laws:
        cubes=(dict(known),)
        for i,(axes,grants,rows) in enumerate(relations):
            checks+=len(rows)
            if checks>budget:return None
            if i not in indices:
                # Every cube at this step has exactly the same grant keys.
                shared=tuple(g for g in grants if g in cubes[0])
                positions=tuple(grants.index(g) for g in shared)
                index={};sizes={}
                for margins,values in rows:
                    key=tuple(values[k] for k in positions)
                    index.setdefault(margins,{}).setdefault(key,[]).append(dict(zip(grants,values)))
                    sizes[margins]=sizes.get(margins,0)+1
                indices[i]=(shared,index,sizes)
            shared,index,sizes=indices[i]
            margins=tuple(counts[j][a] for a in axes)
            checks+=len(cubes)*sizes.get(margins,0)
            if checks>budget:return None
            matches=index.get(margins,{})
            next_rows=set()
            for a in cubes:
                for b in matches.get(tuple(a[g] for g in shared),()):
                    next_rows.add(frozenset({**a,**b}.items()))
            # All surviving cubes have identical domains, so strict
            # subsumption is impossible. Preserve the canonical order.
            cubes=tuple(dict(x) for x in sorted(next_rows,key=lambda x:(len(x),repr(sorted(x)))))
            if not cubes:break
        out.extend((j,tuple(sorted(c.items()))) for c in cubes)
        if len(out)>budget:return None
    return tuple(out)


def _signature(cubes,requirements,supported,groups):
    """Stream exact monotone bounds with shared requirement and outcome masks."""
    flags={}; patterns={}
    for i,req in enumerate(requirements):
        for k in req:
            if k not in flags:flags[k]=1<<len(flags)
        mask=sum({flags[k] for k in req})
        patterns[mask]=patterns.get(mask,0)|(1<<i)
    support=tuple(sum(1<<i for i,v in enumerate(row) if v) for row in supported)
    group_masks=tuple(sum({1<<i for i in g}) for g in groups)
    lower=(1<<len(requirements))-1;upper=0
    qlower=(1<<len(groups))-1;qupper=0
    for law,items in cubes:
        yes=no=0
        for k,v in dict(items).items():
            if v is True:yes|=flags.get(k,0)
            elif v is False:no|=flags.get(k,0)
        lo=hi=0
        for need,outs in patterns.items():
            if not need & no:
                hi|=outs
                if need & yes==need:lo|=outs
        lo &= support[law];hi &= support[law]
        lower &= lo;upper |= hi
        # Quantify over disjunctions inside each world before combining worlds.
        for i,g in enumerate(group_masks):
            bit=1<<i
            if not lo & g:qlower &= ~bit
            if hi & g:qupper |= bit
    def unpack(a,b,n):return tuple((bool(a&(1<<i)),bool(b&(1<<i))) for i in range(n))
    return unpack(lower,upper,len(requirements)),unpack(qlower,qupper,len(groups))


def _discriminate(cubes,requirements,supported,counts,questions,unknown,budget,package_budget,minimal_hits):
    """Exact separation edges, using call-local partial-grant bit coordinates.

    Preserve ordered witness search and logical charges. A bit in neither
    polarity remains unconstrained; absent grants are not negative evidence.
    """
    access={target:1<<h for h,(kind,target) in enumerate(questions) if kind=='access'}
    flags=dict(access)
    for h,v in enumerate(unknown,len(questions)):
        if v not in flags:flags[v]=1<<h
    offered=sum(access.values())
    empirical=tuple((1<<h,target) for h,(kind,target) in enumerate(questions) if kind=='empirical')
    packed=[]
    for j,items in cubes:
        yes=no=0
        for v,value in items:
            if value:yes |= flags[v]
            else:no |= flags[v]
        packed.append((j,yes,no))
    needs=tuple(tuple(flags[v] for v in req) for req in requirements)
    required=tuple(sum(set(req)) for req in needs)
    pair_masks={};edge_cache={};edges=set();checks=0
    for j,ay,an in packed:
        for k,by,bn in packed:
            pair=(j,k)
            em=pair_masks.get(pair)
            if em is None:
                em=sum(bit for bit,target in empirical if counts[j][target]!=counts[k][target])
                if len(pair_masks)<4096:pair_masks[pair]=em
            for i,req in enumerate(needs):
                checks+=1
                if checks>budget:return 'UNSEARCHED_DISCRIMINATION',None,None
                if not supported[j][i] or an & required[i]:continue
                ly=ay | required[i]
                neg=(0,) if not supported[k][i] else req
                for n in neg:
                    checks+=1
                    if checks>budget:return 'UNSEARCHED_DISCRIMINATION',None,None
                    if by & n:continue
                    rn=bn | n
                    mask=em | (((ly & rn) | (an & by)) & offered)
                    if not mask:
                        # Complete both worlds while agreeing wherever possible,
                        # matching the incumbent first oriented witness.
                        x={v:bool(ly & f or not ((ly|an)&f) and by&f) for v,f in flags.items()}
                        y={v:bool(by & f or not ((by|rn)&f) and ly&f) for v,f in flags.items()}
                        return 'COMPLETE_NO_SUFFICIENT_CORRELATED_OFFER',(),((j,tuple(sorted(x.items()))),(k,tuple(sorted(y.items()))))
                    edge=edge_cache.get(mask)
                    if edge is None:
                        edge=frozenset(h for h in range(len(questions)) if mask & (1<<h))
                        if len(edge_cache)<4096:edge_cache[mask]=edge
                    if not any(e<=edge for e in edges):
                        edges={e for e in edges if not edge<e};edges.add(edge)
    packages=minimal_hits(edges,package_budget)
    if packages is None:return 'UNSEARCHED_PACKAGES',None,None
    return 'COMPLETE_BOUNDED_CORRELATED_INQUIRY',packages,None


def _analyse(reading,inquiry,relations,receipts,*,admitted,join_budget=4096,check_budget=65536,package_budget=2048):
    from C104_JOINT_INQUIRY import Inquiry,Question,Receipt,_count_row
    from mastra.field import minimal_hits
    if (type(inquiry) is not Inquiry or inquiry not in admitted or not inquiry.warrant or inquiry.base not in admitted
            or reading.request!=inquiry.base or not all(type(n) is int and n>0 for n in (join_budget,check_budget,package_budget))):
        raise RelationHold('unadmitted correlated inquiry')
    relations=tuple(relations);receipts=tuple(receipts);qs=inquiry.questions
    def finish(state,cubes=(),bounds=(),qb=(),packages=None,witness=None):
        if any(x not in admitted for x in (inquiry,inquiry.base,*qs,*relations,*receipts)):
            raise RelationHold('correlated admission changed')
        return Result(inquiry,reading,relations,receipts,cubes,bounds,qb,packages,witness,state)
    if reading.state not in ('COMPLETE_BOUNDED_CONDITIONAL_COHORT','COMPLETE_NO_SUFFICIENT_OFFER','UNSEARCHED_INQUIRY_BUDGET'):
        return finish('UNSEARCHED_CONDITIONAL_SUPPORT')
    offers=inquiry.base.base.comparison.prepared.intent.offers
    unknown=tuple((scope,k) for scope,_,keys in reading.views for k in keys)
    if (not reading.laws or len(set(offers))!=len(offers) or len(set(unknown))!=len(unknown)
            or len({q.key for q in qs})!=len(qs) or len({(q.kind,q.target) for q in qs})!=len(qs)
            or any(type(q) is not Question or q not in admitted or not q.key or not q.warrant or q.kind not in ('empirical','access')
                   or q.target not in (offers if q.kind=='empirical' else unknown) for q in qs)):
        raise RelationHold('invalid question or scope')
    counts=tuple({a:_count_row(v) for a,v in zip(offers,l.offer_counts)} for l in reading.laws)
    if any(len(l.offer_counts)!=len(offers) for l in reading.laws):raise RelationHold('incomplete projected law')
    requirements=tuple(tuple((c.scope,k) for k in o.unresolved) for c in reading.material.cases for o in c.outcomes)
    supported=tuple(tuple(bool(s) for s in l.schedules) for l in reading.laws)
    if (len(requirements)!=len(reading.labels) or any(len(x)!=len(requirements) for x in supported)
            or any(not set(req)<=set(unknown) for req in requirements)):
        raise RelationHold('incomplete conditional support')
    normalized=[]
    if len({r.key for r in relations})!=len(relations):raise RelationHold('duplicate relation')
    for r in relations:
        if (type(r) is not Relation or r not in admitted or r.inquiry!=inquiry or not r.key or not r.source or not r.warrant
                or not (r.axes or r.grants) or len(set(r.axes))!=len(r.axes) or len(set(r.grants))!=len(r.grants)
                or not set(r.axes)<=set(offers) or not set(r.grants)<=set(unknown) or not r.rows):
            raise RelationHold('invalid independently admitted relation')
        rows=[]
        for margins,values in r.rows:
            if len(margins)!=len(r.axes) or len(values)!=len(r.grants) or any(type(v) is not bool for v in values):
                raise RelationHold('invalid relation row')
            margins=tuple(_count_row(v) for v in margins)
            if any(not any(m==row[a] for row in counts) for a,m in zip(r.axes,margins)):
                raise RelationHold('unbound relation count projection')
            rows.append((margins,values))
        if len(set(rows))!=len(rows):raise RelationHold('duplicate relation row')
        normalized.append((r.axes,r.grants,tuple(rows)))
    known={};empirical={};answered=set()
    for r in receipts:
        if (type(r) is not Receipt or r not in admitted or r.inquiry!=inquiry or r.question not in qs or not r.source or not r.warrant
                or r.question.key in answered):raise RelationHold('unadmitted or duplicate receipt')
        q=r.question;answered.add(q.key)
        if q.kind=='access':
            if type(r.value) is not bool:raise RelationHold('nonboolean access')
            known[q.target]=r.value
        else:empirical[q.target]=_count_row(r.value)
    laws=tuple(j for j,row in enumerate(counts) if all(row[a]==v for a,v in empirical.items()))
    if not laws:return finish('INCONSISTENT_EMPIRICAL_RECEIPTS')
    cubes=_join(laws,normalized,known,counts,join_budget)
    if cubes is None:return finish('UNSEARCHED_RELATIONAL_JOIN')
    if not cubes:return finish('INCONSISTENT_JOINT_RELATIONS_OR_RECEIPTS')
    groups=[];keys=[];offset=0
    for case in reading.material.cases:
        for q in inquiry.base.base.comparison.queries:
            if q.withdrawn==case.withdrawn:
                keys.append((case.scope,q.key));groups.append(tuple(offset+i for i,o in enumerate(case.outcomes)
                    if len(set(q.claims)&set(o.attained))>=q.minimum))
        offset+=len(case.outcomes)
    bounds,qb=_signature(cubes,requirements,supported,groups)
    qbounds=tuple((*k,*v) for k,v in zip(keys,qb));remaining=tuple(q for q in qs if q.key not in answered)
    state,packages,witness=_discriminate(cubes,requirements,supported,counts,tuple((q.kind,q.target) for q in remaining),unknown,check_budget,package_budget,minimal_hits)
    if packages is not None:packages=tuple(tuple(remaining[i].key for i in sorted(p)) for p in packages)
    return finish(state,cubes,bounds,qbounds,packages,witness)


def read(study,inquiry,*,admitted,relations=(),receipts=(),join_limits=None,conditional_limits=None,**budgets):
    from C103_CONDITIONAL_COHORT import read as conditional_read
    from C75_PARTICIPATION_BRIDGE import _prepare
    from C104_JOINT_INQUIRY import Inquiry
    if type(inquiry) is not Inquiry or inquiry not in admitted or inquiry.base not in admitted:
        raise RelationHold('unadmitted inquiry')
    limits={'pair_budget':1,'package_budget':1,**(conditional_limits or {})}
    reading=conditional_read(study,inquiry.base,admitted=admitted,join_limits=join_limits,**limits)
    result=_analyse(reading,inquiry,relations,receipts,admitted=admitted,**budgets)
    p=inquiry.base.base.comparison.prepared;fresh,pairs=_prepare(study,p.intent,admitted,join_limits or {})
    if fresh!=p or any(m not in admitted for _,m in pairs) or any(x not in admitted for x in (inquiry,*inquiry.questions,*result.relations,*result.receipts)):
        raise RelationHold('changed source or relation admission')
    return result


def _replay(study,inquiry,result,admitted,join_limits):
    from C75_PARTICIPATION_BRIDGE import _prepare
    p=inquiry.base.base.comparison.prepared;fresh,pairs=_prepare(study,p.intent,admitted,join_limits or {})
    if fresh!=p or any(m not in admitted for _,m in pairs) or any(x not in admitted for x in (inquiry,*inquiry.questions,*result.relations,*result.receipts)):
        raise RelationHold('changed source or relation admission')
    return tuple((x.field.scope,x.origins) for x,_ in pairs)


def read_batch(study,inquiry,*,admitted,receipt_sets,relations=(),join_limits=None,
               conditional_limits=None,batch_budget=32,**budgets):
    """Compare independent receipt scenarios on one freshly replayed constitution.

    This is a single-snapshot comparison, not a persistent cache or a way to
    issue receipts. Each scenario must be independently admitted. A failed
    replay aborts the whole batch; no partial result escapes. Rebuild when
    the inquiry, underlying evidence, constitution or admissions change.
    The per-scenario inquiry budgets are unchanged.
    """
    from C103_CONDITIONAL_COHORT import read as conditional_read
    from C104_JOINT_INQUIRY import Inquiry
    if (type(inquiry) is not Inquiry or inquiry not in admitted or inquiry.base not in admitted
            or type(batch_budget) is not int or batch_budget<1
            or type(receipt_sets) is not tuple or not 1<=len(receipt_sets)<=batch_budget
            or any(type(rs) is not tuple for rs in receipt_sets)):
        raise RelationHold('invalid or unadmitted batch inquiry')
    relations=tuple(relations)
    # Reject unadmitted operands before material construction; _analyse
    # still validates every receipt and relation against this exact reading.
    if any(x not in admitted for x in (*relations,*(r for rs in receipt_sets for r in rs))):
        raise RelationHold('unadmitted batch operand')
    limits={'pair_budget':1,'package_budget':1,**(conditional_limits or {})}
    reading=conditional_read(study,inquiry.base,admitted=admitted,join_limits=join_limits,**limits)
    material=reading.material
    expected={x.scope:x.origins for x in material.cases}
    previous=None;results=[]
    for receipts in receipt_sets:
        result=_analyse(reading,inquiry,relations,receipts,admitted=admitted,**budgets)
        scopes=_replay(study,inquiry,result,admitted,join_limits)
        if (material.state=='COMPLETE_BOUNDED_JOINT_DISTRIBUTION'
                and (len(scopes)!=len(expected) or dict(scopes)!=expected)
                or previous is not None and scopes!=previous):
            raise RelationHold('changed batch material scope')
        previous=scopes;results.append(result)
    # Earlier scenarios remain admitted when the batch is returned.
    if any(x not in admitted for x in (inquiry,inquiry.base,inquiry.base.base,inquiry.base.base.position,
                                       inquiry.base.base.comparison,inquiry.base.base.comparison.prepared,
                                       *inquiry.base.base.comparison.queries,*inquiry.questions,*relations,
                                       *(r for rs in receipt_sets for r in rs))):
        raise RelationHold('changed batch admission')
    return tuple(results)
