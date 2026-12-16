from itertools import product
from dataclasses import replace
from fractions import Fraction as F
from B114_CONSERVATIVE_QUANTITATIVE_BOUNDS import certify_counts,verify
from B105_PARTIAL_QUANTITATIVE_LAWS import assess
from B99_FROZEN_QUANTITATIVE_BANDS import Band
from B78_COMPOSITION_TRANSFER import Interval
from test_B105_PARTIAL_QUANTITATIVE_LAWS import fixture


def run(f,a,b,**kw):return certify_counts(f,('v0','v1'),a,b,tuple('CXY'),left_n=sum(n for _,n in a),right_n=sum(n for _,n in b),**kw)


def test_relevant_trillion_context_without_enumeration():
    f=fixture();f=replace(f,bands=(Band(((0,F(1)),),Interval(F(1),F(1)),()),))
    N=10**12;a=[((0,0,0),1),((0,1,0),1),((None,0,0),N)];b=[((0,0,0),1),((0,1,1),1),((None,1,1),N)]
    q=run(f,a,b);assert q['status']=='ASSESSED';assert dict(q['labels'])=={'band0:inside':'NECESSARY','band0:below':'IMPOSSIBLE','band0:above':'IMPOSSIBLE','band0:undefined':'IMPOSSIBLE'}
    args=(f,('v0','v1'),a,b,tuple('CXY'));opts=dict(left_n=N+2,right_n=N+2)
    assert assess(*args,**opts)['status']=='HELD'
    assert verify(q['receipt'],*args,**opts)==q['labels']
    assert verify(q['receipt'],*args,**opts,work_cap=1) is None
    assert verify(q['receipt'],f,args[1],a[::-1],b[::-1],args[-1],**opts)==q['labels']
    assert verify(q['receipt'],f,args[1],a,b[:-1]+[((None,1,0),N)],args[-1],**opts) is None


def test_every_definite_claim_agrees_with_exact_small_completions():
    f=fixture();a=[((c,x,0),1) for c,x in product(range(2),repeat=2)];b=[((c,x,x^c),1) for c,x in product(range(2),repeat=2)]
    options=((None,0,None),(0,None,None),(None,None,1),(None,1,0))
    for u,v in product(options,repeat=2):
        aa=a+[(u,1)];bb=b+[(v,1)];q=run(f,aa,bb);r=assess(f,('v0','v1'),aa,bb,tuple('CXY'),left_n=5,right_n=5)
        exact={r.name:s for r,s,_,_ in r['classification']}
        assert all(s=='HELD' or s==exact[k] for k,s in q['labels'])


def test_undefined_not_zero_or_contingency():
    f=fixture();f=replace(f,bands=(Band(((0,F(1)),),Interval(F(0),F(0)),()),));a=[((0,0,0),1),((None,1,1),1)];b=[((0,0,0),1),((0,1,1),1)]
    q=run(f,a,b);assert dict(q['labels'])=={'band0:inside':'HELD','band0:below':'IMPOSSIBLE','band0:above':'IMPOSSIBLE','band0:undefined':'HELD'}
    q=run(f,[((1,0,0),1)],b);assert dict(q['labels'])['band0:undefined']=='NECESSARY';assert dict(q['labels'])['band0:inside']=='IMPOSSIBLE'
