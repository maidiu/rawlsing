from itertools import product
from B88_JOINT_CONTEXT_CONCLUSIONS import joint,LocalScope,Rival
from B79_RELATIONAL_TRANSFER import compare
from B86_FROZEN_CONTEXT_LAWS import _direction,_local

AX=tuple('CDXY'); D={a:(0,1) for a in AX}
S=(LocalScope('c',(('C',0),)),LocalScope('d',(('D',0),)))
R=(Rival('c+',((0,'POSITIVE'),)),Rival('d-',((1,'NEGATIVE'),)),Rival('both',((0,'POSITIVE'),(1,'NEGATIVE'))))


def run(a,b,**opts):
    return joint(a,b,AX,('C','D'),'X','Y',D,(1,),(1,),S,R,left_n=sum(n for _,n in a),right_n=sum(n for _,n in b),**opts)


def fixture():
    a=[((0,0,0,0),1),((0,0,1,None),1),((0,1,0,0),1),((0,1,1,0),1),((1,0,0,0),1),((1,0,1,0),1)]
    b=[((0,0,0,0),1),((0,0,1,0),1),((0,0,1,1),1),((0,1,0,0),1),((0,1,1,0),2),((1,0,0,0),1),((1,0,1,0),2)]
    return a,b


def test_individually_possible_jointly_impossible_local_changes():
    q=run(*fixture()); assert q['status']=='ASSESSED'
    assert q['possible']==(('NEGATIVE','POSITIVE'),('NEGATIVE','POSITIVE'))
    assert {v for v,_ in q['conclusions']}=={('POSITIVE','POSITIVE'),('NEGATIVE','NEGATIVE')}
    assert [s for _,s,_,_ in q['classification']]==['CONTINGENT','CONTINGENT','IMPOSSIBLE']


def test_matches_explicit_completions_for_context_and_outcome_unknowns():
    a,b=fixture(); a=a+[((None,0,None,None),1)]
    q=run(a,b); found=set()
    for c,x,y,z in product(range(2),repeat=4):
        aa=[(r,n) if r[3] is not None else ((r[0],r[1],r[2],z),n) for r,n in a[:-1]]+[((c,0,x,y),1)]
        v=[]
        for ctx in ('C','D'):
            p=compare(aa,b,AX,(ctx,),'X','Y',{k:D[k] for k in (ctx,'X','Y')},(1,),(1,),left_n=sum(n for _,n in aa),right_n=sum(n for _,n in b))
            v.append(_direction(_local(p)[(0,)]))
        found.add(tuple(v))
    assert {v for v,_ in q['conclusions']}==found
    for v,(x,y,xlaw,ylaw) in q['conclusions']:
        assert tuple(sum(n*s[i] for s,n in xlaw) for i in range(len(x)))==x
        assert tuple(sum(n*s[i] for s,n in ylaw) for i in range(len(y)))==y


def test_undefined_is_attainable_not_zero():
    a=[((0,0,None,0),2)]; b=[((0,0,0,0),1),((0,0,1,1),1)]
    q=run(a,b); assert q['possible']==(('POSITIVE','UNDEFINED'),('POSITIVE','UNDEFINED'))
    assert ('UNDEFINED','UNDEFINED') in {v for v,_ in q['conclusions']}


def test_large_complete_counts_no_expansion_and_caps_hold():
    a,b=fixture(); a=[(tuple(0 if x is None else x for x in r),n*10**12) for r,n in a]; b=[(r,n*10**12) for r,n in b]
    q=run(a,b); assert q['compared']==1
    a,b=fixture(); a=a+[((None,None,None,None),10**12)]
    q=run(a,b); assert q['status']=='HELD' and q['census'][0]['reason']=='ALLOCATION_CAP'
    assert 'classification' not in q
    q=run(*fixture(),pair_cap=1); assert q['status']=='HELD' and q['reason']=='PAIR_CAP'
