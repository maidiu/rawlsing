"""B58: finite minimax information planning over B57 partial-response laws.

An offer is a modeled prospect, not source permission. No response probability,
selection, dispatch or imputation. Resolving a fixed subset of a partial cell
requires separate operational authority and actual observation.
"""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, prod
from B57_PARTIAL_RESPONSE import _counts, contextual

@dataclass(frozen=True)
class Offer:
    name: str
    context: tuple
    pattern: tuple
    axes: tuple
    n: int
    cost: F

@dataclass(frozen=True)
class Objective:
    direction: str
    kind: str
    context: tuple=()

@dataclass(frozen=True)
class Range:
    lower: F | None
    upper: F | None
    may_undefined: bool

    @property
    def width(self):
        return None if self.lower is None else self.upper-self.lower

    @property
    def sign(self):
        if self.may_undefined or self.lower is None: return None
        if self.lower>0: return 1
        if self.upper<0: return -1
        if self.lower==self.upper==0: return 0
        return None

@dataclass(frozen=True)
class Trial:
    offers: tuple
    cost: F
    answers: int
    ambiguous: int
    undefined: int
    worst_width: F | None
    width_witness: tuple | None
    ambiguity_witness: tuple | None
    undefined_witness: tuple | None

    @property
    def guarantees_sign(self): return self.ambiguous==0


def _frame(strata):
    rs=tuple((tuple(c),_counts(d)) for c,d in strata)
    contextual(rs)  # B57 validates finite common context grid
    return rs


def _objective(strata,objective):
    if type(objective) is not Objective or objective.direction not in ('forward','reverse'):
        raise ValueError('invalid objective')
    r=next(r for r in contextual(strata) if r['direction']==objective.direction)
    if objective.kind=='factorial' and not objective.context:
        q=r['factorial']
        return Range(None,None,True) if q is None else Range(q[0][0],q[1][0],q[2])
    if objective.kind=='pooled' and not objective.context: b=r['pooled']
    elif objective.kind=='local' and objective.context in dict(r['local']): b=dict(r['local'])[objective.context]
    else: raise ValueError('invalid objective context')
    return Range(None if b.lower is None else b.lower.value,None if b.upper is None else b.upper.value,b.may_be_undefined)


def _offer(o,frame):
    if (type(o) is not Offer or type(o.name) is not str or not o.name or o.context not in frame
        or type(o.pattern) is not tuple or o.pattern not in frame[o.context]
        or any(v is not None and type(v) is not int for v in o.pattern)
        or type(o.context) is not tuple or any(type(v) is not int for v in o.context) or type(o.axes) is not tuple
        or not o.axes or len(set(o.axes))!=len(o.axes) or any(type(i) is not int or i not in (0,1) or o.pattern[i] is not None for i in o.axes)
        or type(o.n) is not int or not 0<o.n<=frame[o.context][o.pattern]
        or type(o.cost) is not F or o.cost<=0):
        raise ValueError('invalid modeled resolution offer')
    return tuple(tuple(dict(zip(o.axes,vals)).get(i,v) for i,v in enumerate(o.pattern)) for vals in product((0,1),repeat=len(o.axes)))


def _compositions(n,k):
    if k==1:
        yield (n,); return
    for x in range(n+1):
        for tail in _compositions(n-x,k-1): yield (x,*tail)


def apply(strata,offers,answers):
    """Apply an explicitly supplied modeled answer; never choose an answer.

    Different offers must resolve distinct initial partial cells. This avoids
    implicit double-use of the same people, but is not a source authorization.
    """
    rs=_frame(strata); offers=tuple(offers); answers=tuple(answers)
    frame=dict(rs)
    if len(offers)!=len(answers) or len({o.name for o in offers})!=len(offers) or len({(o.context,o.pattern) for o in offers})!=len(offers):
        raise ValueError('overlapping or incomplete resolution package')
    outputs=tuple(_offer(o,frame) for o in offers)
    for o,keys,ns in zip(offers,outputs,answers):
        ns=tuple(ns)
        if len(ns)!=len(keys) or any(type(n) is not int or n<0 for n in ns) or sum(ns)!=o.n:
            raise ValueError('answer does not conserve measured subset')
        d=frame[o.context]; d[o.pattern]-=o.n
        for k,n in zip(keys,ns): d[k]+=n
    return tuple((c,d) for c,d in frame.items())


def _dominates(a,b):
    # Undefined/mixed sign are distinct dimensions; width is incomparable
    # when a frame has no defined conditional at all.
    if a.worst_width is None or b.worst_width is None: return False
    x=(a.cost,bool(a.ambiguous),bool(a.undefined),a.worst_width)
    y=(b.cost,bool(b.ambiguous),bool(b.undefined),b.worst_width)
    return all(u<=v for u,v in zip(x,y)) and x!=y


def plan(strata,offers,objective,*,candidate_budget=64,answer_budget=10000,max_package=2,cost_cap=None):
    rs=_frame(strata); offers=tuple(offers); frame=dict(rs)
    if (type(candidate_budget) is not int or candidate_budget<0 or type(answer_budget) is not int or answer_budget<0
        or type(max_package) is not int or not 1<=max_package<=4
        or (cost_cap is not None and (type(cost_cap) is not F or cost_cap<=0))):
        raise ValueError('explicit finite planning bounds required')
    if len({o.name for o in offers})!=len(offers): raise ValueError('duplicate offer identity')
    keys={o.name:_offer(o,frame) for o in offers}
    base=_objective(rs,objective); trials=[]; held=[]; inspected=0; spent=0
    total=sum(comb(len(offers),i) for i in range(1,min(len(offers),max_package)+1))
    # Interleave package orders; no hidden selection based on outcome.
    streams={i:iter(combinations(offers,i)) for i in range(1,min(len(offers),max_package)+1)}
    while streams and inspected<candidate_budget:
        for i in tuple(streams):
            pack=next(streams[i],None)
            if pack is None: del streams[i]; continue
            inspected+=1; ids=tuple(o.name for o in pack); cost=sum((o.cost for o in pack),F())
            if len({(o.context,o.pattern) for o in pack})!=len(pack): held.append((ids,'OVERLAPPING_PREIMAGE',0))
            elif cost_cap is not None and cost>cost_cap: held.append((ids,'COST_CAP',0))
            else:
                count=prod(comb(o.n+len(keys[o.name])-1,len(keys[o.name])-1) for o in pack)
                if count>answer_budget-spent: held.append((ids,'ANSWER_BUDGET',count))
                else:
                    spent+=count; amb=und=0; worst=None; ww=aw=uw=None
                    for answer in product(*(_compositions(o.n,len(keys[o.name])) for o in pack)):
                        r=_objective(apply(rs,pack,answer),objective)
                        if r.sign is None:
                            amb+=1
                            if aw is None: aw=(answer,r)
                        if r.may_undefined:
                            und+=1
                            if uw is None: uw=(answer,r)
                        if r.width is not None and (worst is None or r.width>worst): worst=r.width; ww=(answer,r)
                    trials.append(Trial(ids,cost,count,amb,und,worst,ww,aw,uw))
            if inspected==candidate_budget: break
    frontier=tuple(t for t in trials if not any(_dominates(u,t) for u in trials))
    return dict(baseline=base,trials=tuple(trials),frontier=frontier,held=tuple(held),
        inspected=inspected,unvisited=total-inspected,answer_trials=spent,
        grade='BOUNDED_MINIMAX_MODELED_MEASUREMENT_NOT_ISSUANCE')
