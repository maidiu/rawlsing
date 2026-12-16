from fractions import Fraction as F
from itertools import product
from B78_COMPOSITION_TRANSFER import Interval
from B79_RELATIONAL_TRANSFER import compare
from B81_PARTIAL_CONTEXT_TRANSFER import assess,METRICS

D={a:(0,1) for a in 'CXY'}
def run(a,b,**kw): return assess(a,b,tuple('CXY'),('C',),'X','Y',D,(1,),(1,),left_n=sum(n for _,n in a),right_n=sum(n for _,n in b),**kw)
def complete(a,b): return compare(a,b,tuple('CXY'),('C',),'X','Y',D,(1,),(1,),left_n=sum(n for _,n in a),right_n=sum(n for _,n in b))


def test_unknown_context_and_exposure_exact_joint_allocations():
    a=[((0,0,0),1),((1,1,1),1),((None,None,1),2)]
    b=[((0,0,0),1),((1,1,1),1),((None,1,None),1)]
    r=run(a,b); assert r['status']=='ASSESSED' and r['distinct_frames']==(10,2)
    qs=[]
    for x,y,z in product(product(range(2),repeat=2),product(range(2),repeat=2),range(2)):
        qs.append(complete(a[:2]+[(x+(1,),1),(y+(1,),1)],b[:2]+[((z,1,None),1)]))
    for k in METRICS:
        vs=[q[k] for q in qs if q[k] is not None]
        assert r['bounds'][k]==(Interval(min(v.low for v in vs),max(v.high for v in vs)) if vs else None)
        if vs:
            l,h,v=r['witnesses'][k,'lower']; assert complete(l,h)[k].low==v
            l,h,v=r['witnesses'][k,'upper']; assert complete(l,h)[k].high==v


def test_possible_undefined_is_not_excluded():
    r=run([((0,None,1),2)],[((0,0,0),1),((0,1,1),1)])
    assert r['compared']==3 and r['undefined_pairs']==2 and r['may_be_undefined']
    assert r['undefined_witness'] and not r['guaranteed_attenuation']
    assert r['bounds']['pooled_change']==Interval(F(1),F(1))


def test_analytic_outcome_unknowns_do_not_expand_trillion_cases():
    a=[((0,0,None),10**12),((0,1,1),10**12)]
    b=[((0,0,0),10**12),((0,1,None),10**12)]
    r=run(a,b); assert r['compared']==1
    assert r['bounds']['pooled_change']==Interval(F(-1),F(1))


def test_large_unknown_context_cap_is_hold():
    r=run([((None,0,0),10**12),((0,1,1),1)],[((0,0,0),1),((0,1,1),1)])
    assert r['status']=='HELD' and r['left']['reason']=='ALLOCATION_CAP'
    r=run([((None,0,0),2),((0,1,1),1)],[((None,0,0),2),((0,1,1),1)],pair_cap=8)
    assert r['status']=='HELD' and r['reason']=='PAIR_CAP'


def test_robust_composition_result_when_membership_complete():
    a=[((0,0,0),9),((0,1,0),1),((1,0,1),1),((1,1,1),9)]
    b=[((0,0,0),1),((0,1,0),9),((1,0,1),9),((1,1,1),1)]
    r=run(a,b); assert r['guaranteed_attenuation'] and r['attenuation_outer']==Interval(F(8,5),F(8,5))
