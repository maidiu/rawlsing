"""Finite, off-beat withdrawal search. No monotonicity premise."""
from dataclasses import dataclass
from itertools import combinations, product
from time import monotonic_ns
from astra_wp4 import digest
from dunya_wp4.ledger import require


@dataclass(frozen=True)
class Plan:
    name: str
    live: tuple = ()       # all named controllers still supplying
    absent: tuple = ()     # changes which enable the substitute
    debit: tuple = ()      # (account, sort, amount)
    reserve: tuple = ()    # (bearer, need, sort, post-service balance)
    factors: tuple = ()    # tuples of (variables, admissible rows)
    domain: int = 2


@dataclass(frozen=True)
class Problem:
    version: str
    controllers: tuple
    stock: tuple
    opposed: tuple
    protected: tuple
    premises: tuple = ()   # witnessed (key, value) assignments
    form: str = 'base'


class Limit(Exception):
    pass


def check_clock(deadline):
    if monotonic_ns()>=deadline:
        raise Limit('time')


def eliminate(factors,d,deadline):
    """Boolean semiring bucket elimination. Bound the joint bag before expanding it."""
    require(type(d) is int and d>0,'domain')
    pool=[]
    high=0
    for names,rows in factors:
        require(len(set(names))==len(names),'duplicate variable')
        if len(names)>16 and d>1 or d**len(names)>65536:
            raise Limit('bag')
        valid=set()
        for row in rows:
            check_clock(deadline)
            require(len(row)==len(names) and all(type(i) is int and 0<=i<d for i in row),'cell')
            valid.add(row)
        if not valid:
            return False,high
        if names:
            pool.append((names,valid))
    while pool:
        check_clock(deadline)
        variables=sorted({v for names,_ in pool for v in names})
        def span(x):
            return {v for names,_ in pool if x in names for v in names}
        x=min(variables,key=lambda v:len(span(v)))
        bag=sorted(span(x)-{x})+[x]
        if len(bag)>16 and d>1 or d**len(bag)>65536:
            raise Limit('bag')
        high=max(high,d**len(bag))
        tests=[(tuple(bag.index(a) for a in names),valid) for names,valid in pool if x in names]
        pool=[p for p in pool if x not in p[0]]
        keep=set()
        for assignment in product(range(d),repeat=len(bag)):
            check_clock(deadline)
            if all(tuple(assignment[i] for i in mask) in valid for mask,valid in tests):
                keep.add(assignment[:-1])
        if not keep:
            return False,high
        if len(bag)>1:
            pool.append((tuple(bag[:-1]),keep))
    return True,high


def frontier(plans):
    """Within each identical need/bearer frame, bigger residuals weakly dominate."""
    def quantities(p):
        r={v[:3]:v[3] for v in p.reserve}
        require(len(r)==len(p.reserve) and all(type(i) is int for i in r.values()),'reserve keys')
        return r
    def beats(a,b):
        return a.keys()==b.keys() and a!=b and all(a[x]>=b[x] for x in b)
    rows=[(p.name,quantities(p)) for p in plans]
    return sorted(n for n,b in rows if not any(beats(a,b) for _,a in rows))


def solve(problem,scope=None,cap=128,budget_ms=10000):
    """Ascending subsets give minimality even in a non-monotone problem.
    The cursor names the exact outstanding suffix in subset-size/lexicographic order.
    A correction retracts withdrawals from the full in-scope assumption set.
    """
    require(1<=cap<=128 and 0<=budget_ms<=10000,'budget')
    end=monotonic_ns()+budget_ms*1000000
    p=problem
    names=tuple(sorted(p.controllers if scope is None else scope))
    require(len(set(names))==len(names) and set(names)<=set(p.controllers),'scope')
    require(len(set(p.controllers))==len(p.controllers),'controller identity')
    partial=set(names)!=set(p.controllers)
    candidates=1<<len(names)
    block,select,proof=[],[],[]
    feasible=bytearray(candidates if len(names)<=20 else 0)
    bits={v:1<<i for i,v in enumerate(names)}
    corrections=[]
    corrected=0
    tested=high=0
    baseline=None
    def answer(reason=None,invalid=None):
        done=not reason and not invalid and tested==candidates
        certified=done and not partial
        mcs=corrections
        def status(xs):
            return 'SAT' if xs else 'UNSAT' if certified else 'UNKNOWN'
        return dict(version=p.version,world=digest(p),form=p.form,scope=names,
            excluded=sorted(set(p.controllers)-set(names)),baseline=baseline,
            blocking=block,selective=select,corrections=mcs,witnesses=proof,
            blocking_status=status(block),selective_status=status(select),
            invalid=invalid,reason=reason or ('restricted' if partial else None),
            tested=tested,exhausted_in_scope=done,global_exhaustion=certified,
            remaining=dict(order='cardinality then lexical',start=tested,stop=candidates),
            correction_cursor=corrected,
            correction_remaining=(dict(order='retraction cardinality then lexical',
                                       start=corrected+1,stop=candidates) if block_all else None),
            max_bag_cells=high)
    block_all=False
    stock={(a,u):q for a,u,q in p.stock}
    if (len(stock)!=len(p.stock) or any(type(q) is not int or q<0 for q in stock.values())
        or any(dict(p.premises)[k]!=v for k,v in p.premises)):
        return answer(invalid='contradictory base')
    plans=p.opposed+p.protected
    require(len({s.name for s in plans})==len(plans),'plan identity')
    supports={}
    for s in plans:
        require(set(s.live+s.absent)<=set(p.controllers),'unwarranted control')
        supports[s.name]=frozenset(s.live+s.absent)
    cache={}
    def ready(s,cut):
        nonlocal high
        check_clock(end)
        if not cut.isdisjoint(s.live) or not cut.issuperset(s.absent):
            return False
        if s.name not in cache:
            residual=stock.copy()
            for a,u,n in s.debit:
                require(type(n) is int and n>0,'nonpositive draw')
                residual[a,u]=residual.get((a,u),0)-n
            ok,cells=eliminate(s.factors,s.domain,end)
            high=max(high,cells)
            cache[s.name]=ok and min(residual.values(),default=0)>=0
        return cache[s.name]
    try:
        prior=frozenset()
        active={}
        for size in range(len(names)+1):
            for candidate in combinations(names,size):
                check_clock(end)
                cut=frozenset(candidate)
                change=prior^cut
                for s in plans:
                    if s.name not in active or not change.isdisjoint(supports[s.name]):
                        active[s.name]=ready(s,cut)
                prior=cut
                o=[s for s in p.opposed if active[s.name]]
                r=[s for s in p.protected if active[s.name]]
                if not cut:
                    baseline=dict(opposed=[s.name for s in o],protected=frontier(r))
                    if not o:
                        return answer(invalid='no opposed witness')
                    if len(names)>20:
                        return answer('controller bound')
                if o:
                    feasible[sum(bits[x] for x in cut)]=1
                else:
                    b=not any(cut.issuperset(m) for m in block)
                    q=bool(r) and not any(cut.issuperset(m) for m in select)
                    if (b or q) and len(proof)>=cap:
                        return answer('cut output')
                    if b:
                        block.append(candidate)
                    if q:
                        select.append(candidate)
                    if b or q:
                        proof.append(dict(withdrawn=candidate,opposed=[s.name for s in o],
                                          protected=[s.name for s in r],frontier=frontier(r)))
                    if size==len(names):
                        block_all=True
                tested+=1
        if block_all:
            for size in range(1,len(names)+1):
                for retract in combinations(names,size):
                    check_clock(end)
                    mask=(candidates-1)^sum(bits[x] for x in retract)
                    if feasible[mask] and not any(set(m)<=set(retract) for m in corrections):
                        if len(proof)+len(corrections)>=cap:
                            return answer('correction output')
                        corrections.append(retract)
                    corrected+=1
    except Limit as e:
        return answer(str(e))
    return answer()
