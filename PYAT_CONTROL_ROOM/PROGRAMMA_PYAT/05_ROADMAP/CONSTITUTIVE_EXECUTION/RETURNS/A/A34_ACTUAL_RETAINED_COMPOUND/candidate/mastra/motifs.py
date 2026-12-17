"""Overlapping empirical positions in one exact S04 full-case joint.

Enumerate distinct supported conjunctions up to equality of their case sets.
This can recover a fracture no sequence of positive unary splits will reach.
"""
from collections import deque
from dataclasses import dataclass
from fractions import Fraction as F
from json import loads
from math import comb, prod
from rawlsing_next.pre553_empirical_objects import canonical_json
from rawlsing_next.pre553_s04_general_joint_algebra import S04Projection
from mastra.families import Held


@dataclass(frozen=True)
class Motif:
    generator: tuple
    closure: tuple
    n: int
    event_n: int
    # A reference null, conditional on the target total. Not survey inference.
    exchangeable_tail: F | None

    @property
    def rate(self):
        return F(self.event_n,self.n)


@dataclass(frozen=True)
class Map:
    receipt: object
    predictors: tuple
    target: int
    event: str
    motifs: tuple
    complete: bool
    syntactic_questions: int
    intersections: int

    def adjusted(self,m):
        if m.exchangeable_tail is None:
            return None
        # Search must be prespecified independently of target values.
        # On a truncated search bound by the entire syntactic opportunity set.
        multiplicity = len(self.motifs)-1 if self.complete else self.syntactic_questions
        return min(F(1),max(multiplicity,1)*m.exchangeable_tail)


def _tail(total,success,n,k):
    """Hypergeometric upper tail under explicit exchangeable-label null."""
    if k <= max(0,n+success-total):
        return F(1)
    if min(n,success)-k <= k-max(0,n+success-total):
        return F(sum(comb(success,i)*comb(total-success,n-i)
                     for i in range(k,min(n,success)+1)),comb(total,n))
    return 1-F(sum(comb(success,i)*comb(total-success,n-i)
                   for i in range(max(0,n+success-total),k)),comb(total,n))


def discover(w, *, target, value, predictors, budget, exchangeable=False):
    """Breadth first over distinct extents, no outcome-dependent pruning.

    Receipt-bound row numbers are internal positive **cells**, never people.
    No record identifiers are returned. Generator and closure keep ALL
    equivalent predicates addressable without materializing every spelling.
    """
    predictors = tuple(predictors)
    if (not predictors or len(set(predictors))!=len(predictors) or target in predictors
            or any(type(i) is not int or i<0 or i>=len(w._domains) for i in (*predictors,target))
            or type(budget) is not int or budget<1):
        raise ValueError("distinct source axes and positive extent budget required")
    anchor = w.query(S04Projection((target,),{}))
    if anchor.material()["state"]!="OBSERVED_FULL_CASE_SUPPORT":
        raise Held("no supported target")
    key = canonical_json(value)
    if key not in w._domain_keys[target]:
        raise ValueError("outside target domain")
    success = w._postings.get((target,key),frozenset())
    literals = sorted((k,v) for k,v in w._postings.items() if k[0] in predictors)
    opportunity = prod(len(w._domains[i])+1 for i in predictors)-1
    count = lambda rows: sum(w._positive_cells[i][1] for i in rows)
    total,yes = count(w._all), count(success)
    seen = {w._all}
    queue = deque([(w._all,())])
    outputs = []
    complete = True
    intersections = 0
    while queue:
        rows, antecedent = queue.popleft()
        closure = tuple(k for k,post in literals if rows <= post)
        n,k = count(rows),count(rows & success)
        outputs.append(Motif(antecedent,closure,n,k,_tail(total,yes,n,k) if exchangeable else None))
        if not complete:
            continue
        fixed = {i for i,_ in closure}
        for literal,post in literals:
            if literal[0] in fixed:
                continue
            intersections += 1
            child = rows & post
            if not child or child in seen:
                continue
            if len(seen)==budget:
                complete = False
                break
            seen.add(child)
            queue.append((child,(*antecedent,literal)))
    if w.query(S04Projection((target,),{})).ref != anchor.ref:
        raise Held("changed source")
    return Map(anchor.ref,predictors,target,key,tuple(outputs),complete,opportunity,intersections)


def challenge(w, atlas, motif, outputs):
    """Reenter actual owner both ways. Preserve counterexamples and base rates."""
    if motif not in atlas.motifs or w.query(S04Projection((atlas.target,),{})).ref!=atlas.receipt:
        raise Held("different source or concept")
    context = {i:loads(v) for i,v in motif.generator}
    forward = w.query(S04Projection((atlas.target,),context))
    reverse = w.query(S04Projection(atlas.predictors,{atlas.target:loads(atlas.event)}))
    follow = w.query(S04Projection(tuple(outputs),{**context,atlas.target:loads(atlas.event)}))
    return forward,reverse,follow
