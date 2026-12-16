from itertools import combinations
from types import SimpleNamespace as S
from B130_RIVAL_GEOMETRY import STATES,pair_scope,summarize,observed,symbolic,decode,select_pair
rivals=[{'id':'L'},{'id':'R'}]
for mask in range(1,1<<len(STATES)):
    states=tuple(s for i,s in enumerate(STATES) if mask>>i&1)
    proofs=[]
    for q in STATES:
        if q in states and len(states)>1:
            p=S(conflict=(q,next(s for s in states if s!=q)),selected=('joint',),example=states[0])
        else:
            p=S(conflict=(),selected=(),example=states[0])
        proofs.append(p)
    proofs.append(S(conflict=states[:2] if len(states)>1 else (),selected=('joint',) if len(states)>1 else (),example=states[0]))
    d=decode(rivals,((0,1),),proofs,lambda x:x,(('joint',),))[0]
    assert tuple(map(tuple,d['states']))==states
    assert d['both_survive']==((2,2) in states)
    assert d['status_equivalent']==all(a==b for a,b in states)
    assert d['novel_discriminant_needed']==((2,2) in states and not any((a==2)!=(b==2) for a,b in states))
    assert select_pair([d],(('joint',),))==(('joint',) if d['left_only'] and d['right_only'] else None)
    for state in states:
        got=symbolic(state,((0,1),),S(And=lambda *x:all(x)))
        assert got[:-1]==tuple(state==q for q in STATES) and got[-1]==3*state[0]+state[1]
assert pair_scope(8,8)[1]==20
print('511 nonempty status-pair families, exact indicator decoder/selection, 2304 concrete symbolic indicator evaluations; PASS')
