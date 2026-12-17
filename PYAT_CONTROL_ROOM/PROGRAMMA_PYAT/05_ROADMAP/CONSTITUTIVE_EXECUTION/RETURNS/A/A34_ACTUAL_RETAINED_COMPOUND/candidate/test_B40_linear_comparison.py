"""Independent equivalence of finite conditional comparisons, no float rates."""
from fractions import Fraction
from itertools import product
import z3 as z
from C41_PRACTICE_CHANGE import _rate_flags


def test_rate_flags_match_every_small_count_pair():
    # Exhaust the entire two-cohort input domain in one negative court.
    n,m=3,5
    a,b,d,e=(z.FreshInt(k) for k in ('a','b','d','e'))
    solver=z.Solver()
    solver.add(a>=0,b>=0,a<=d,b<=e)
    changed,unmatched=_rate_flags(solver,a,b,d,e,n,m)
    cases=[]
    for x,y in product(range(n+1),range(m+1)):
        for u,v in product(range(x+1),range(y+1)):
            c=x>0 and y>0 and Fraction(u,x)!=Fraction(v,y)
            k=(x==0)!=(y==0)
            cases.append(z.And(a==u,b==v,d==x,e==y,z.Or(changed!=c,unmatched!=k)))
    assert len(cases)==210
    assert solver.check(z.Or(*cases))==z.unsat
    assert solver.check()==z.sat


def test_large_unequal_denominators_exact_and_zero_support():
    n,m=100_003,200_006
    # Unlike approximate ratios, close but distinct integer fractions differ.
    for a,b,d,e,c,u in ((1,2,n,m,False,False),(50001,100003,n,m,True,False),
                         (0,0,0,m,False,True),(0,0,0,0,False,False)):
        solver=z.Solver()
        x,y,s,t=(z.FreshInt(k) for k in ('a','b','d','e'))
        solver.add(x==a,y==b,s==d,t==e)
        changed,unmatched=_rate_flags(solver,x,y,s,t,n,m)
        assert solver.check()==z.sat
        assert solver.check(z.Or(changed!=c,unmatched!=u))==z.unsat
