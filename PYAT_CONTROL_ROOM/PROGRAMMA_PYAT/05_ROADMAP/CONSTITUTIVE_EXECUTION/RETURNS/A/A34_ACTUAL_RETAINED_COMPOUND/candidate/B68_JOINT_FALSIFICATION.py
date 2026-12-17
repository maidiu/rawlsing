"""B68: joint attainability of frozen-hypothesis conclusions.

Per-hypothesis sharp intervals may have incompatible witnesses. Enumerate
compressed integer allocations over shared eligible partial count cells, with
explicit caps. No population inference or choice of a completion.
"""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import prod,comb
from B67_PARTIAL_TRANSFER import assess
from B58_ROBUST_INQUIRY import _compositions


def joint(frozen,frame,rows,axes,mapping,*,eligible_n,signature_cap=65536,state_cap=100000,work_cap=1000000):
    if any(type(v) is not int or v<1 for v in (signature_cap,state_cap,work_cap)):
        raise ValueError('explicit positive joint caps required')
    axes=tuple(axes); rows=tuple((tuple(r),n) for r,n in rows)
    independent=assess(frozen,frame,rows,axes,mapping,eligible_n=eligible_n)
    hs=frozen.hypotheses; domains=dict(frozen.domains); needed=tuple(a for a in domains if a in mapping)
    for h in hs:
        if h.direction not in (-1,1) or any(v not in domains[a] for a,v in h.condition+h.event):
            raise ValueError('invalid frozen hypothesis')
    lookup={a:(axes.index(mapping[a][0]),dict(mapping[a][1])) for a in needed}
    partial=defaultdict(int)
    for row,n in rows:
        if n:
            partial[tuple(None if row[i] is None else m[row[i]] for i,m in lookup.values())]+=n
    signature_groups=defaultdict(int); sig_work=0
    def held(reason,**details):
        return dict(independent=independent,complete=False,hold=reason,**details,grade='JOINT_SEARCH_HELD_NO_EXCLUSION_CLAIM')
    for pattern,n in partial.items():
        choices=tuple(domains[a] if v is None else (v,) for a,v in zip(needed,pattern)); cardinality=prod(map(len,choices))
        if sig_work+cardinality>signature_cap: return held('SIGNATURE_CAP',signature_visited=sig_work)
        sig_work+=cardinality; signatures=set()
        for states in product(*choices):
            values=dict(zip(needed,states)); s=[]
            for h in hs:
                c=int(all(values[a]==v for a,v in h.condition)); y=c*int(all(values[a]==v for a,v in h.event)); s.extend((c,y))
            signatures.add(tuple(s))
        signature_groups[tuple(sorted(signatures))]+=n
    groups=tuple(signature_groups.items()); zero=(0,)*(2*len(hs)); frontier={zero:()}; work=0
    for signatures,n in groups:
        branches=comb(n+len(signatures)-1,len(signatures)-1)
        if branches*len(frontier)>work_cap-work: return held('WORK_CAP',work=work,frontier_size=len(frontier),next_allocations=branches)
        successor={}
        for allocation in _compositions(n,len(signatures)):
            delta=tuple(sum(a*s[i] for a,s in zip(allocation,signatures)) for i in range(len(zero)))
            for state,witness in frontier.items():
                work+=1; end=tuple(a+b for a,b in zip(state,delta))
                if end not in successor:
                    if len(successor)>=state_cap: return held('STATE_CAP',work=work,frontier_size=len(successor))
                    successor[end]=witness+(allocation,)
        frontier=successor
    outcomes={}; all_replicate=all_reverse=all_full_better=False
    for state,witness in frontier.items():
        labels=[]; winners=[]
        for i,h in enumerate(hs):
            n,y=state[2*i:2*i+2]
            if not n: labels.append('UNDEFINED'); winners.append('UNDEFINED'); continue
            r=F(y,n); d=(r-h.q)*h.direction
            labels.append('REPLICATE' if d>0 else 'REVERSE' if d<0 else 'ZERO')
            diff=h.p*h.p-h.q*h.q-2*(h.p-h.q)*r
            winners.append('FULL' if diff<0 else 'PROPER' if diff>0 else 'TIE')
        label=tuple(labels); winner=tuple(winners)
        outcomes.setdefault((label,winner),(state,witness))
        all_replicate|=bool(hs) and all(x=='REPLICATE' for x in label)
        all_reverse|=bool(hs) and all(x=='REVERSE' for x in label)
        all_full_better|=bool(hs) and all(x=='FULL' for x in winner)
    return dict(independent=independent,complete=True,signature_visited=sig_work,work=work,frontier_size=len(frontier),
                groups=groups,conclusions=tuple(outcomes.items()),all_replicate_possible=all_replicate,
                all_reverse_possible=all_reverse,all_full_better_possible=all_full_better,
                grade='JOINT_ATTAINABLE_COMPLETION_CONCLUSIONS_NOT_SOURCE_AUTHORITY')
