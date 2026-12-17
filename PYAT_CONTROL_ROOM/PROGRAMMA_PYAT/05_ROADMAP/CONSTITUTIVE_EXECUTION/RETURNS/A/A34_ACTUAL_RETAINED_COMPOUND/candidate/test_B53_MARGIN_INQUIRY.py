from fractions import Fraction as F
from itertools import product
import pytest
from B53_MARGIN_INQUIRY import MarginProblem, _problem, opportunities


def parity():
    return MarginProblem(('X','Y'),tuple((v,4,2,2) for v in product((0,1),repeat=2)),4)


def test_equal_pairwise_margins_hide_opposing_higher_order():
    p=parity()
    for d in ('forward','reverse'):
        lo,hi=p.factorial(d)
        assert (lo.value,hi.value)==(-4,4)
        assert p.observed(lo.joint)==(0,2,2,0)
        assert p.observed(hi.joint)==(2,0,0,2)
        assert sum(p.observed(lo.joint))==sum(p.observed(hi.joint))==4


def test_greedy_extrema_against_exhaustive_integer_laws():
    p=MarginProblem(('X','Y'),(((0,0),7,3,4),((0,1),9,5,2),((1,0),4,1,3),((1,1),8,6,2)),5)
    lo,hi=p.limits(); laws=[x for x in product(*(range(l,h+1) for l,h in zip(lo,hi))) if sum(x)==5]
    assert len(laws)>1
    for d,w in product(('forward','reverse'),((F(1),F(-1),F(-1),F(1)),(F(0),F(2,7),F(-3,4),F(0)))):
        c,b=p.linear(d,w); vals=[sum(i*j for i,j in zip(c,x))+b for x in laws]
        l,h=p.bounds(d,w)
        assert (l.value,h.value)==(min(vals),max(vals))
        assert p.observed(l.joint) in laws and p.observed(h.joint) in laws


def test_inconsistent_margins_undefined_and_point():
    with pytest.raises(ValueError,match='inconsistent'):
        MarginProblem(('C',),(((0,),2,2,2),((1,),2,0,0)),1)
    p=MarginProblem(('C',),(((0,),4,0,2),((1,),4,2,2)),1)
    assert p.factorial('forward') is None
    assert p.factorial('reverse') is not None
    assert p.bounds('forward',(F(0),F(1)))[0].value==0
    with pytest.raises(ValueError,match='invalid witness cells'):
        p.observed((((0,),(True,0,0,0)),((1,),(1,1,1,1))))
    with pytest.raises(ValueError,match='outside measured margins'):
        p.observed((((0,),(1,1,1,1)),((1,),(1,1,1,1))))


def test_projection_conservation_and_automatic_nomination():
    ab={(0,0):4,(0,1):4,(1,0):4,(1,1):4}
    ac={(a,x,y):2 for a,x,y in product((0,1),repeat=3)}
    assert _problem(('A','B'),('X','Y'),ab,ac,ac)==parity()
    with pytest.raises(ValueError,match='different context'):
        _problem(('A','B'),('X','Y'),ab,ac,{**ac,(0,0,0):3})
    qs,census=opportunities('ABXY',('AB','AXY','BXY'),budget=100,max_order=2)
    assert (('A','B'),('X','Y')) in qs
    assert sum(n[-1] for n in census)==0
    assert all(n[1]==n[2]+n[3]+n[4] for n in census)
    qs,census=opportunities('ABXY',('AB','AXY','BXY'),budget=2,max_order=2)
    assert qs==((('A','B'),('X',)),(('A','B'),('X','Y')))
    assert tuple(n[-1] for n in census)==(11,5)
    assert opportunities('ABXY',('ABXY',),budget=100,max_order=2)[0]==()


def test_integer_witnesses_not_interpolated():
    p=MarginProblem(('C',),(((0,),2,1,1),((1,),2,1,1)),1)
    lo,hi=p.factorial('forward')
    assert (lo.value,hi.value)==(-2,2)
    # Interval contains zero; no integer compatible law attains it.
    assert {p.linear('forward',(F(-1),F(1)))[1]+sum(c*j for c,j in zip(p.linear('forward',(F(-1),F(1)))[0],x)) for x in ((1,0),(0,1))}=={-2,2}


def test_actual_retained_automatic_question_and_solver(tmp_path):
    from B08_ECONOMY_FIXTURE import acquire, issue_followup
    from mastra.test_cycle import study
    from B53_MARGIN_INQUIRY import nominate, adjudicate
    e=acquire(tmp_path,'ALIGNED'); s=study(e)
    s.learn('XWYZ'); s.learn('XWPQ')
    cold,_,_=issue_followup(e,targets=('Z','Q')); s.acquired.append(cold); s.learn(('Z','Q'))
    cold,_,_=issue_followup(e,targets=('Y','Q')); s.acquired.append(cold); s.learn(('Y','Q'))
    e['path'].unlink()
    results,_=nominate(s,budget=1000,max_order=2)
    q=next(q for q in results if q['focus']==('Z','Q','X','W'))
    # In this fixture Q=1-Z everywhere, hence fixed opposition even from margins.
    assert q['proposal'] is None
    assert all(v[0].value==v[1].value==0 for v in q['limits'])
    proof=adjudicate(s,q)
    assert all(p.selected==() for p in proof['proof']) and s.calls==0
    q=next(q for q in results if q['focus']==('Y','Q','X','W'))
    assert q['proposal']==q['focus']
    assert all((v[0].value,v[1].value)==(-4,4) for v in q['limits'])
    # Existing Z,Q observation and observed X,W,Y,Z can resolve this relation
    # without asking for the apparently missing four-way joint.
    proof=adjudicate(s,q)
    assert all(p.selected==() for p in proof['proof']) and s.calls==0
