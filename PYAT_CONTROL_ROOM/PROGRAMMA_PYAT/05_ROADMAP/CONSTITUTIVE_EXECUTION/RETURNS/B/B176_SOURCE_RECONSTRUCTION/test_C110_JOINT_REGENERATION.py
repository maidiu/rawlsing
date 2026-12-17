from dataclasses import dataclass, replace
from types import SimpleNamespace as N
from itertools import product, combinations
import pytest
from C110_JOINT_REGENERATION import JointHold, _transport, _projected_cubes


@dataclass(frozen=True)
class Question:
    key: str
    kind: str
    target: tuple
    warrant: str = 'qualified'


@dataclass(frozen=True)
class Inquiry:
    questions: tuple


@dataclass(frozen=True)
class Receipt:
    inquiry: Inquiry
    question: Question
    value: object
    source: str = 'independent evidence'
    warrant: str = 'exact answer'


def test_transport_conserves_every_receipt_or_explicitly_discharges_it():
    oldscope=('old',); newsc=('new',)
    empirical=Question('count','empirical',('A',)); a=Question('a','access',(oldscope,'a')); b=Question('b','access',(oldscope,'b'))
    old=Inquiry((empirical,a,b)); new=Inquiry((empirical,replace(b,target=(newsc,'b'))))
    rs=(Receipt(old,empirical,((('1',),2),)),Receipt(old,a,False),Receipt(old,b,True))
    mapping={oldscope:(newsc,{'a':False})}; retired=((a,False),)
    carried, discharged, conflicts=_transport(old,new,rs,retired,mapping,rs,Receipt)
    assert carried==((rs[0],replace(rs[0],inquiry=new)),(rs[2],replace(rs[2],inquiry=new,question=new.questions[1])))
    assert discharged==((rs[1],False),) and not conflicts
    wrong=replace(rs[1],value=True)
    assert _transport(old,new,(wrong,),retired,mapping,(wrong,),Receipt)[2]==((wrong,False),)
    for receipts, admission in ((rs,rs[:2]),((*rs,rs[1]),rs),((replace(rs[1],value=0),),(replace(rs[1],value=0),))):
        with pytest.raises(JointHold):_transport(old,new,receipts,retired,mapping,admission,Receipt)
    for candidate, retirement in ((Inquiry((empirical,)),retired),(new,()),(new,((a,True),))):
        with pytest.raises(JointHold):_transport(old,candidate,rs,retirement,mapping,rs,Receipt)


def result(scopes,laws,cubes):
    return N(conditional=N(views=tuple((s,('hyp',s),keys) for s,keys in scopes),
                           laws=tuple(N(focus_counts=((('x',),j),),offer_counts=()) for j in laws)),cubes=tuple(cubes))


def test_projection_preserves_shared_scope_grants_and_semantic_law_identity():
    old=('old',); alt=('alt',); new=('new',); other=('other',)
    scopes=((old,('a','b')),(alt,('a',)))
    mapping={old:(new,{'a':False}),alt:(other,{})}
    worlds=tuple((j,(((old,'a'),False),((old,'b'),b),((alt,'a'),b))) for j in range(3) for b in (False,True))
    before=result(scopes,(0,1,2),worlds)
    projected=tuple((2-j,(((new,'b'),b),((other,'a'),b))) for j in range(3) for b in (False,True))
    after=result(((new,('b',)),(other,('a',))),(2,1,0),projected)
    assert _projected_cubes(before,after,mapping)==(6,6,6)
    smaller=result(((new,('b',)),(other,('a',))),(2,),tuple((0,c) for j,c in projected if j==0))
    assert _projected_cubes(before,smaller,mapping,allow_law_contraction=True)==(6,2,2)
    with pytest.raises(JointHold):_projected_cubes(before,smaller,mapping)
    for wrong in (replace_ns(after,cubes=projected[:-1]),replace_ns(after,cubes=(*projected,(0,(((new,'b'),True),((other,'a'),False))))),
                  replace_ns(after,cubes=((0,()),))):
        with pytest.raises(JointHold):_projected_cubes(before,wrong,mapping)
    bad=replace_ns(before,cubes=((0,(((old,'a'),True),((old,'b'),False),((alt,'a'),False))),))
    with pytest.raises(JointHold):_projected_cubes(bad,after,mapping)


def replace_ns(obj,**kw):return N(**{**vars(obj),**kw})


def test_exact_projection_oracle_over_all_law_subsets_and_resolutions():
    old=('old',); new=('new',); keys=('a','b','c'); laws=(0,1,2)
    for decisions in product((None,False,True),repeat=3):
        known={k:b for k,b in zip(keys,decisions) if b is not None}; free=tuple(k for k in keys if k not in known)
        oldrows=[]; worlds=[]
        for j in laws:
            for bits in product((False,True),repeat=len(free)):
                d={**known,**dict(zip(free,bits))}
                # Independently specified coupled institutional relation.
                if d['a'] and not d['b']:continue
                oldrows.append((j,tuple(((old,k),d[k]) for k in keys)))
                worlds.append((j,tuple(((new,k),d[k]) for k in free)))
        before=result(((old,keys),),laws,oldrows)
        for n in range(1,len(laws)+1):
            for subset in combinations(laws,n):
                ordered=tuple(reversed(subset))
                after=result(((new,free),),ordered,tuple((ordered.index(j),items) for j,items in worlds if j in ordered))
                expected=len({(j,items) for j,items in worlds if j in ordered})
                assert _projected_cubes(before,after,{old:(new,known)},allow_law_contraction=True)==(len(oldrows),expected,expected)
