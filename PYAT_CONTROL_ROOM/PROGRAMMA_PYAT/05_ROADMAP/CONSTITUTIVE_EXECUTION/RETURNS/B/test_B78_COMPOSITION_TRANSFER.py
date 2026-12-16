from fractions import Fraction as F
from itertools import product
import pytest
from B78_COMPOSITION_TRANSFER import compare,Interval


def run(a,b,**opts):
    return compare(a,b,('C','Y'),('C',),'Y',{'C':(0,1),'Y':(0,1)},(1,),left_n=sum(n for _,n in a),right_n=sum(n for _,n in b),**opts)


def point(x): return Interval(F(x),F(x))


def test_pure_composition_reversal_of_pooled_prevalence():
    a=[((0,0),9),((1,1),1)]; b=[((0,0),1),((1,1),9)]
    q=run(a,b); assert q['total']==q['composition']==point(F(4,5))
    assert q['within']==point(0) and q['common_standardized']==(point(F(1,2)),point(F(1,2)),point(0))


def test_pure_within_context_change():
    a=[((0,0),5),((1,1),5)]; b=[((0,1),5),((1,1),5)]
    q=run(a,b); assert q['total']==q['within']==point(F(1,2)) and q['composition']==point(0)


def test_no_overlap_does_not_fabricate_standardized_result():
    q=run([((0,0),10)],[((1,1),10)])
    assert q['total']==point(1) and q['common_standardized'] is None and q['excluded']==(10,10)
    assert q['composition']==q['within']==Interval(F(0),F(1))


def test_unknown_outcomes_exact_component_bounds_and_incompatible_endpoints():
    a=[((0,1),2),((1,None),1)]; b=[((0,None),1),((1,1),2)]
    q=run(a,b); possible=[]
    for y,z in product(range(2),repeat=2):
        t=run([((0,1),2),((1,1),y),((1,0),1-y)],[((0,1),z),((0,0),1-z),((1,1),2)])
        possible.append(t)
    for k in ('total','composition','within'):
        assert q[k]==Interval(min(t[k].low for t in possible),max(t[k].high for t in possible))
    assert q['composition'].high+q['within'].high>q['total'].high


def test_refusals_and_large_counts():
    with pytest.raises(ValueError,match='context'): run([((None,0),2)],[((0,1),2)])
    with pytest.raises(ValueError,match='unmapped'): run([((0,2),2)],[((0,1),2)])
    with pytest.raises(ValueError,match='cap'): run([((0,0),2)],[((0,1),2)],cell_cap=1)
    q=run([((0,0),10**12)],[((0,1),10**12)]); assert q['total']==point(1)
