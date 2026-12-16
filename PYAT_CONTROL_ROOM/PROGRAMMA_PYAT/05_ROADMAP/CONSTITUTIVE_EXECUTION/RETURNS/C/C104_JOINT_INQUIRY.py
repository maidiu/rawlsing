"""Joint empirical/access discrimination of C103 conditional outcomes.
Receipts narrow a fixed hypothesis family; never issue access or source facts.
"""
from dataclasses import dataclass
from C103_CONDITIONAL_COHORT import Request as Conditional, Reading as ConditionalReading, evaluate, query_bounds


class InquiryHold(RuntimeError):
    pass


@dataclass(frozen=True)
class Question:
    key: str
    kind: str  # 'empirical' (axes) or 'access' (original scope, activity)
    target: tuple
    warrant: str


@dataclass(frozen=True)
class Inquiry:
    base: Conditional
    questions: tuple[Question, ...]
    warrant: str


@dataclass(frozen=True)
class Receipt:
    inquiry: Inquiry
    question: Question
    value: object  # full projected count table or strict bool
    source: str
    warrant: str


@dataclass(frozen=True)
class World:
    law: int
    grants: tuple
    outcomes: tuple[bool, ...]
    answers: tuple


@dataclass(frozen=True)
class Result:
    inquiry: Inquiry
    conditional: ConditionalReading
    receipts: tuple
    surviving_laws: tuple[int, ...]
    bounds: tuple
    query_bounds: tuple
    packages: tuple | None
    counterexamples: tuple
    checks: int
    state: str
    selected: None = None
    probability: None = None


def _nat(n):
    return type(n) is int and n > 0


def _count_row(v):
    if (type(v) is not tuple or any(type(x) is not tuple or len(x)!=2 or type(x[0]) is not tuple
            or type(x[1]) is not int or x[1]<0 for x in v) or len(dict(v))!=len(v)):
        raise InquiryHold('invalid empirical count receipt')
    return frozenset(v)


def _analyse(reading, inquiry, receipts, *, admitted, check_budget=4096, package_budget=2048, symbol_budget=65536):
    import z3 as z
    from mastra.field import minimal_hits
    from mastra.participation import _check
    from mastra.families import Held
    if (type(inquiry) is not Inquiry or inquiry not in admitted or not inquiry.warrant
            or type(inquiry.base) is not Conditional or inquiry.base not in admitted
            or type(reading) is not ConditionalReading or reading.request!=inquiry.base
            or not all(_nat(n) for n in (check_budget,package_budget,symbol_budget))):
        raise InquiryHold('unadmitted or changed joint inquiry')
    qs=inquiry.questions
    if (any(type(q) is not Question or q not in admitted or not q.key or not q.warrant
            or q.kind not in ('empirical','access') or type(q.target) is not tuple for q in qs)
            or len({q.key for q in qs})!=len(qs) or len({(q.kind,q.target) for q in qs})!=len(qs)):
        raise InquiryHold('invalid joint question inventory')
    known={}; count_constraints={}; answered=set(); receipts=tuple(receipts)
    for r in receipts:
        if (type(r) is not Receipt or r not in admitted or r.inquiry!=inquiry or r.question not in qs
                or not r.source or not r.warrant or r.question.key in answered):
            raise InquiryHold('unadmitted, duplicate or changed receipt')
        answered.add(r.question.key)
        if r.question.kind=='access':
            if type(r.value) is not bool:raise InquiryHold('access receipt must be Boolean')
            known[r.question.target]=r.value
        else:count_constraints[r.question.target]=_count_row(r.value)
    witnesses=[]; checks=0; survivors=(); bounds=(); qbounds=()
    def finish(state,packages=None):
        if any(x not in admitted for x in (inquiry,inquiry.base,*qs,*receipts)):
            raise InquiryHold('joint admission changed')
        return Result(inquiry,reading,receipts,survivors,bounds,qbounds,packages,tuple(witnesses),checks,state)
    if reading.state not in ('COMPLETE_BOUNDED_CONDITIONAL_COHORT','COMPLETE_NO_SUFFICIENT_OFFER','UNSEARCHED_INQUIRY_BUDGET'):
        return finish('UNSEARCHED_CONDITIONAL_SUPPORT')
    offers=inquiry.base.base.comparison.prepared.intent.offers
    unknown=tuple((scope,k) for scope,_,keys in reading.views for k in keys)
    if (len(set(unknown))!=len(unknown) or len(set(offers))!=len(offers) or not reading.laws
            or any(q.target not in (offers if q.kind=='empirical' else unknown) for q in qs)):
        raise InquiryHold('question outside exact conditional or empirical scope')
    requirements=tuple(tuple((case.scope,k) for k in o.unresolved) for case in reading.material.cases for o in case.outcomes)
    if (len(requirements)!=len(reading.labels) or any(not set(r)<=set(unknown) for r in requirements)
            or any(len(l.schedules)!=len(requirements) or len(l.offer_counts)!=len(offers) for l in reading.laws)):
        raise InquiryHold('incomplete conditional outcome correspondence')
    counts=tuple(tuple(_count_row(v) for v in l.offer_counts) for l in reading.laws)
    survivors=tuple(j for j,row in enumerate(counts) if all(row[offers.index(a)]==v for a,v in count_constraints.items()))
    if not survivors:return finish('INCONSISTENT_EMPIRICAL_RECEIPTS')
    decisions=tuple((*k,v) for k,v in known.items())
    rows=tuple(evaluate(reading,j,decisions) for j in survivors)
    bounds=tuple((all(x[0] for x in col),any(x[1] for x in col)) for col in zip(*rows))
    qr=tuple(query_bounds(reading,j,decisions) for j in survivors)
    qbounds=tuple((col[0][0],col[0][1],all(x[2] for x in col),any(x[3] for x in col)) for col in zip(*qr))
    remaining=tuple(q for q in qs if q.key not in answered)
    # Exact symbolic two-world separation, not enumeration of grant worlds.
    size=2*(len(unknown)+len(survivors)*(1+len(requirements)+len(remaining)) + sum(map(len,requirements)))
    if size>symbol_budget:return finish('UNSEARCHED_SYMBOL_BUDGET')
    solver=z.Solver();solver.set(timeout=10000)
    def side():
        law={j:z.FreshBool('law') for j in survivors}; grants={k:z.FreshBool('grant') for k in unknown}
        solver.add(z.Sum([z.If(x,1,0) for x in law.values()])==1,*(grants[k]==v for k,v in known.items()))
        outcomes=tuple(z.And(z.Or(*(law[j] for j in survivors if reading.laws[j].schedules[i])),
                            *(grants[k] for k in req)) for i,req in enumerate(requirements))
        return law,grants,outcomes
    left,right=side(),side();solver.add(z.Or(*(a!=b for a,b in zip(left[2],right[2]))))
    agreements=[]
    for q in remaining:
        if q.kind=='access':agreements.append(left[1][q.target]==right[1][q.target]);continue
        k=offers.index(q.target); groups={}
        for j in survivors:groups.setdefault(counts[j][k],[]).append(j)
        agreements.append(z.And(*(z.Or(*(left[0][j] for j in group))==z.Or(*(right[0][j] for j in group)) for group in groups.values())))
    def world(side,m):
        law,grants,outcomes=side; j,=tuple(k for k,v in law.items() if z.is_true(m.eval(v,model_completion=True)))
        d=tuple((*k,z.is_true(m.eval(v,model_completion=True))) for k,v in grants.items())
        actual=tuple(x[0] for x in evaluate(reading,j,d))
        if actual!=tuple(z.is_true(m.eval(v,model_completion=True)) for v in outcomes):
            raise InquiryHold('symbolic consequence differs from conditional owner')
        access={(scope,k):v for scope,k,v in d}
        answers=tuple(access[q.target] if q.kind=='access' else counts[j][offers.index(q.target)] for q in remaining)
        return World(j,d,actual,answers)
    edges=set();certified=set()
    try:
        while True:
            candidates=minimal_hits(edges,package_budget)
            if candidates is None:return finish('UNSEARCHED_PACKAGE_BUDGET')
            pending=next((s for s in candidates if s not in certified),None)
            if pending is None:
                return finish('COMPLETE_BOUNDED_JOINT_INQUIRY',tuple(tuple(remaining[k].key for k in sorted(s)) for s in candidates))
            if checks>=check_budget:return finish('UNSEARCHED_COUNTEREXAMPLE_BUDGET')
            checks+=1
            if _check(solver,*(agreements[k] for k in pending))==z.unsat:
                certified.add(pending);continue
            m=solver.model();a,b=world(left,m),world(right,m)
            edge=frozenset(k for k,(x,y) in enumerate(zip(a.answers,b.answers)) if x!=y)
            if a.outcomes==b.outcomes or pending&edge or edge in edges:
                raise InquiryHold('invalid joint discrimination witness')
            witnesses.append((a,b))
            if not edge:return finish('COMPLETE_NO_SUFFICIENT_JOINT_OFFER',())
            edges.add(edge)
    except Held:
        return finish('UNSEARCHED_JOINT_SOLVER_HOLD')


def read(study,inquiry,*,admitted,receipts=(),join_limits=None,conditional_limits=None,**budgets):
    """Replay C103; admitted answers narrow only this exact conditional question."""
    from C103_CONDITIONAL_COHORT import read as conditional_read
    from C75_PARTICIPATION_BRIDGE import _prepare
    if type(inquiry) is not Inquiry or inquiry not in admitted or type(inquiry.base) is not Conditional or inquiry.base not in admitted:
        raise InquiryHold('unadmitted joint inquiry')
    limits={'pair_budget':1,'package_budget':1,**(conditional_limits or {})}
    reading=conditional_read(study,inquiry.base,admitted=admitted,join_limits=join_limits,**limits)
    result=_analyse(reading,inquiry,receipts,admitted=admitted,**budgets)
    p=inquiry.base.base.comparison.prepared
    fresh,pairs=_prepare(study,p.intent,admitted,join_limits or {})
    if fresh!=p or any(m not in admitted for _,m in pairs) or any(x not in admitted for x in (inquiry,*inquiry.questions,*result.receipts)):
        raise InquiryHold('joint inquiry source changed during search')
    return result
