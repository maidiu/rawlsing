from itertools import product
from B92_FIXED_DENOMINATOR_FEASIBILITY import prepare,query,verify,classify
from B70_EXCLUSION_CERTIFICATES import prove_box,verify_box
from B88_JOINT_CONTEXT_CONCLUSIONS import SIGNS
from test_B88_JOINT_CONTEXT_CONCLUSIONS import fixture,run,AX,D,S,R


def build(a,b,**kw):
    return prepare(a,b,AX,('C','D'),'X','Y',D,(1,),(1,),S,R,left_n=sum(n for _,n in a),right_n=sum(n for _,n in b),**kw)


def test_exact_sign_vectors_against_enumeration():
    a,b=fixture()
    for n,m in product(range(1,4),repeat=2):
        aa=[(r,n*c) for r,c in a]; bb=[(r,m*c) for r,c in b]
        bb.append(((0,1,1,None),1))
        p,_=build(aa,bb); expected={v for v,_ in run(aa,bb)['conclusions']}
        for signs in product(SIGNS,repeat=2):
            q=query(p,tuple(enumerate(signs)))
            assert q['status']==('FEASIBLE' if signs in expected else 'INFEASIBLE')
            assert verify(p,q)
        assert [s for _,s,_,_ in classify(p)['classification']]==[s for _,s,_,_ in run(aa,bb)['classification']]


def test_trillion_counts_with_one_shared_unknown_cell():
    a,b=fixture(); a=[(r,n*10**12) for r,n in a]; b=[(r,n*10**12) for r,n in b]
    assert run(a,b)['status']=='HELD'
    p,_=build(a,b); assert p.bounds==(10**12,)
    q=classify(p); assert q['status']=='ASSESSED' and q['queries']<12
    assert [s for _,s,_,_ in q['classification']]==['CONTINGENT','CONTINGENT','IMPOSSIBLE']
    assert verify(p,q['classification'][2][2])


def test_undefined_and_holds_are_distinct():
    a=[((0,0,0,None),2)]; b=[((0,0,0,0),1),((0,0,1,1),1)]
    p,_=build(a,b); q=query(p,((0,'UNDEFINED'),(1,'UNDEFINED')))
    assert q['status']=='FEASIBLE' and verify(p,q)
    q=query(p,((0,'ZERO'),)); assert q['status']=='INFEASIBLE' and verify(p,q)
    p,m=build([((None,0,0,None),2)],b); assert p is None and m['reason']=='NONOUTCOME_UNKNOWN'
    p,m=build(*fixture(),compile_cap=1); assert p is None and m['reason']=='COMPILE_CAP'
    p,_=build(*fixture()); q=classify(p,query_cap=1); assert q['status']=='HELD' and q['queries']==1


def test_certificate_and_witness_forgery():
    p,_=build(*fixture()); q=query(p,((0,'POSITIVE'),(1,'NEGATIVE')))
    assert q['status']=='INFEASIBLE' and verify(p,q)
    assert not verify(p,dict(q,certificate=q['certificate'][:-1]))
    assert not verify(p,dict(q,requirements=((0,'POSITIVE'),)))
    q=query(p,((0,'POSITIVE'),)); assert q['status']=='FEASIBLE' and verify(p,q)
    assert not verify(p,dict(q,witness=(2,)))
    assert not verify(p,dict(q,witness=(1,)))


def test_generic_box_replay_on_small_integer_grid():
    bounds=(3,4); rows=((1,2),(-2,1),(0,-1),(0,0))
    for c,d in product(rows,repeat=2):
        cs=((c,2),(d,1)); expected=any(all(sum(a*x for a,x in zip(v,w))>=b for v,b in cs) for w in product(range(4),range(5)))
        q=prove_box(bounds,cs)
        assert q['status']==('FEASIBLE' if expected else 'INFEASIBLE')
        if expected: assert all(sum(a*x for a,x in zip(v,q['witness']))>=b for v,b in cs)
        else: assert verify_box(bounds,cs,q['certificate'])
