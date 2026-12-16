"""B69: exact bounded integer feasibility of joint frozen conclusions.

Reuse B67 validation and B68 signature quotient. Prove feasibility by an
attained allocation, or infeasibility by exhaustive interval-box pruning.
A cap is a hold, never an exclusion. No completion is chosen as fact.
"""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from math import prod
from B67_PARTIAL_TRANSFER import assess

@dataclass(frozen=True)
class Problem:
    hypotheses: tuple
    groups: tuple
    signature_work: int


def prepare(frozen,frame,rows,axes,mapping,*,eligible_n,signature_cap=65536):
    if type(signature_cap) is not int or signature_cap<1: raise ValueError('positive signature cap required')
    axes=tuple(axes); rows=tuple((tuple(r),n) for r,n in rows)
    mapping={a:(b,tuple(pairs)) for a,(b,pairs) in mapping.items()}
    independent=assess(frozen,frame,rows,axes,mapping,eligible_n=eligible_n)
    hs=frozen.hypotheses; domains=dict(frozen.domains); needed=tuple(a for a in domains if a in mapping)
    for h in hs:
        if (type(h.direction) is not int or h.direction not in (-1,1)
            or any(type(v) is not F or not 0<=v<=1 for v in (h.p,h.q))
            or any(v not in domains[a] for a,v in h.condition+h.event)):
            raise ValueError('invalid frozen hypothesis')
    lookup={a:(axes.index(mapping[a][0]),dict(mapping[a][1])) for a in needed}
    partial=defaultdict(int)
    for row,n in rows:
        if n: partial[tuple(None if row[i] is None else m[row[i]] for i,m in lookup.values())]+=n

    groups=defaultdict(int); work=0
    for pattern,n in partial.items():
        choices=tuple(domains[a] if v is None else (v,) for a,v in zip(needed,pattern)); cardinality=prod(map(len,choices))
        if work+cardinality>signature_cap:
            return None,dict(independent=independent,hold='SIGNATURE_CAP',signature_work=work)
        work+=cardinality; signatures=set()
        for states in product(*choices):
            values=dict(zip(needed,states)); s=[]
            for h in hs:
                c=int(all(values[a]==v for a,v in h.condition)); y=c*int(all(values[a]==v for a,v in h.event)); s.extend((c,y))
            signatures.add(tuple(s))
        groups[tuple(sorted(signatures))]+=n

    return Problem(hs,tuple(groups.items()),work),dict(independent=independent)
