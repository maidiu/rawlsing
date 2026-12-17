from itertools import product
from B64_SCOPE_DISCOVERY import discover,scopes


def generated(flip=()):
    return [((y,z,t,c,a,b),10) for y,t,c,a,b in product(range(2),range(2),range(2),range(2),range(4)) for z in [y if c^(b in flip)==0 else t]]


def run(rows,**options):
    args=dict(order=1,scope_budget=4,partition_budget=3,forest_budget=3)
    args.update(options)
    return discover(rows,('Y','Z','T','C','A','B'),('Y','Z','T'),('C','A'),('B',),{**{a:range(2) for a in 'YZTCA'},'B':range(4)},**args)


def test_discovers_context_and_rejects_nuisance():
    r=run(generated())
    assert r['cases']==640
    for f in r['folds']:
        a=f['selected']['ADAPTIVE']; assert a['scope']==(('C',),())
        assert tuple(v[1][1] for v in a['context_graphs'])==((('Y','Z'),('T',)),(('Y',),('Z','T')))
    assert r['losses']['ADAPTIVE']<=r['losses']['FULL']<r['baseline']


def test_outer_reversal_does_not_change_selection():
    a,b=run(generated()),run(generated((3,)))
    x,y=a['folds'][3],b['folds'][3]
    assert x['inner']==y['inner']
    assert x['selected']['ADAPTIVE']['scope']==y['selected']['ADAPTIVE']['scope']
    assert y['selected']['ADAPTIVE']['loss']>x['selected']['ADAPTIVE']['loss']


def test_scope_census_and_cap():
    s,v,r=scopes(3,2,100); assert len(s)==1+6+12 and all(n==0 for _,n in r)
    s,v,r=scopes(3,2,2); assert len(s)==3 and sum(n for _,n in r)==16
    out=run(generated(),context_cap=1); assert len(out['scope_held'])==2
    assert all(not q[0] for q in out['scopes'])


def test_unseen_context_falls_back():
    rs=[(r,n) for r,n in generated() if r[4]==0 or r[-1]==3]
    out=run(rs); assert out['cases']==400
    assert all(sum(v[1] for v in f['selected']['ADAPTIVE']['held'])==f['n'] for f in out['folds'])


def test_high_order_context_without_unary_signal():
    rows=[((y,y if c^a==0 else t,t,c,a,b),10) for y,t,c,a,b in product(range(2),range(2),range(2),range(2),range(4))]
    r=run(rows,order=2,scope_budget=8)
    assert all(f['selected']['ADAPTIVE']['scope']==(('C','A'),()) for f in r['folds'])
    assert r['losses']['ADAPTIVE']<r['baseline']


def test_unseen_context_kernel_uses_pooled_training():
    from fractions import Fraction as F
    from B63_OVERLAPPING_RIVALS import Kernel, grammar
    from B62_CONTEXTUAL_PARTITIONS import _score
    k=Kernel(tuple(product(range(2),repeat=2)),grammar(2,0,0)[0],F(1))
    result=_score(k,{(0,):[5,0,0,5]},{(1,):[0,1,1,0]},1)
    assert result[1,][0]==2 and result[1,][3]==2
