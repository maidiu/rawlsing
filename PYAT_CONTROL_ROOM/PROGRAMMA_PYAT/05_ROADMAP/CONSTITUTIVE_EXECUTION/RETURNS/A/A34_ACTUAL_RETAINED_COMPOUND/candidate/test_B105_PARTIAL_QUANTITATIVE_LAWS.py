from fractions import Fraction as F
from itertools import product
from dataclasses import replace
from B105_PARTIAL_QUANTITATIVE_LAWS import assess
from B99_FROZEN_QUANTITATIVE_BANDS import rivals,Band
from B78_COMPOSITION_TRANSFER import Interval
from B98_QUANTITATIVE_RIVALS import _satisfied
from test_B99_FROZEN_QUANTITATIVE_BANDS import setup,train


def fixture():
    g,a,b=setup(); f=train(g,a,b)['frozen']; return f


def run(f,a,b,**opts): return assess(f,('v0','v1'),a,b,tuple('CXY'),left_n=sum(n for _,n in a),right_n=sum(n for _,n in b),**opts)


def test_partial_context_and_exposure_matches_direct_complete_rows():
    f=fixture(); a=[((c,x,0),1) for c,x in product(range(2),repeat=2)]+[((None,None,None),1)]
    b=[((c,x,x^c),1) for c,x in product(range(2),repeat=2)]+[((None,1,None),1)]
    q=run(f,a,b); assert q['status']=='ASSESSED' and q['pairs']==8
    rs=rivals(f); cases=[]
    def rd(rows,c):
        arms=tuple([r[2] for r,n in rows if r[:2]==(c,x) for _ in range(n)] for x in (0,1))
        return F(sum(arms[1]),len(arms[1]))-F(sum(arms[0]),len(arms[0]))
    for c,x,y,d,z in product(range(2),repeat=5):
        aa=a[:-1]+[((c,x,y),1)]; bb=b[:-1]+[((d,1,z),1)]; ds=tuple(rd(bb,i)-rd(aa,i) for i in (0,1))
        cases.append(tuple(all(_satisfied(k,sum(w*ds[i] for i,w in k.weights)) for k in r.claims) for r in rs))
    expected=tuple('NECESSARY' if all(v) else 'IMPOSSIBLE' if not any(v) else 'CONTINGENT' for v in zip(*cases))
    assert tuple(s for _,s,_,_ in q['classification'])==expected
    assert run(f,a[::-1],b[::-1])==q


def test_undefined_and_defined_assignments_are_not_merged():
    f=fixture(); f=replace(f,bands=(Band(((0,F(1)),),Interval(F(0),F(0)),()),))
    a=[((0,0,0),1),((None,1,1),1)]; b=[((0,0,0),1),((0,1,1),1)]
    q=run(f,a,b); d={r.name:s for r,s,_,_ in q['classification']}
    assert d=={'band0:inside':'CONTINGENT','band0:below':'IMPOSSIBLE','band0:above':'IMPOSSIBLE','band0:undefined':'CONTINGENT'}
    for r,s,y,z in q['classification']:
        if s=='CONTINGENT':
            assert y and z and y['frames']!=z['frames']
            assert all(_satisfied(c,v) for c,v in zip(r.claims,y['values']))
            assert not all(_satisfied(c,v) for c,v in zip(r.claims,z['values']))


def test_large_outcome_unknown_stays_analytic_and_large_context_holds():
    f=fixture(); n=10**12; a=[((c,x,None),n) for c,x in product(range(2),repeat=2)]; b=[((c,x,x^c),n) for c,x in product(range(2),repeat=2)]
    q=run(f,a,b); assert q['pairs']==q['visited']==1 and q['status']=='ASSESSED'
    q=run(f,[((None,0,0),n)],b); assert q['status']=='HELD' and q['census'][0]['reason']=='ALLOCATION_CAP'


def test_caps_do_not_certify_unvisited_exclusions():
    f=fixture(); a=[((0,0,0),1),((None,1,1),1)]; b=[((0,0,0),1),((0,1,1),1)]
    q=run(f,a,b,pair_cap=1); assert q['reason']=='PAIR_CAP'
    q=run(f,a,b,proof_options={'query_cap':1}); assert q['status']=='HELD' and q['visited']==1 and q['unvisited']==1
    assert any(s=='HELD' for _,s,_,_ in q['classification'])
