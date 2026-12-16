from itertools import combinations
from math import comb
from B131_HIGHER_ORDER_DISCOVERY import unrank,plan
for n in range(11):
    a=tuple(range(n))
    for k in range(n+1):
        for i,v in enumerate(combinations(a,k)):
            assert unrank(a,k,i)==v
axes=tuple('ABCDE'); domains={a:(0,1) for a in axes}
for mask in range(1<<10):
    panels=tuple(p for i,p in enumerate(combinations(axes,2)) if mask>>i&1)
    result,coverage=plan(axes,panels,domains,{},budget=256,max_order=4,face_cap=64)
    expect=tuple(q for q in combinations(axes,3) if all(p in panels for p in combinations(q,2)))
    assert tuple(q for q,_ in result)==expect
    for c in coverage:
        assert c['attempted']==sum(c[k] for k in ('observed','missing_face','held_face_cap','nominated'))
        assert c['remaining']==0
    offsets={}; joined=[]
    while True:
        q,c=plan(axes,panels,domains,offsets,budget=3,max_order=4,face_cap=64)
        joined.extend(q);offsets={v['order']:v['offset'] for v in c}
        if not any(v['remaining'] for v in c):break
    assert tuple(q for q,_ in joined)==expect
full=tuple(combinations(axes,2))
x,c=plan(axes,full,domains,{},budget=256,max_order=3,face_cap=3)
assert not x and c[0]['held_face_cap']==10
print('2047 combination ranks; 1024 complete hypergraph oracles and budgeted resumptions; cap hold PASS')
