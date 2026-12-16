"""D78: additive evidence, exact support and cube-contraction courts."""
from dataclasses import dataclass, replace
from fractions import Fraction as F
from types import SimpleNamespace as N
from itertools import product
from random import Random
from statistics import median
from time import perf_counter
import preimage as old
import patch as new
from owner_types import Basis, Bound, Event, match


def result(m, name, *args):
    try:
        return ('ok', getattr(m, name)(*args))
    except m.EmpiricalHold as e:
        return ('held', str(e))


def same(name, *args):
    a = result(old, name, *args)
    b = result(new, name, *args)
    assert a == b, (name, a, b)
    return b


def snapshot(basis, bounds):
    return N(basis=basis, axes=('A',), bounds=tuple(bounds))


def evidence():
    basis = Basis('cohort', '2020', 'count', 'same', ('frame', 2))
    bounds = tuple(Bound(basis, str(j), match(A=j%2), F(0), F(1)) for j in range(20))
    rng = Random(78)
    for _ in range(500):
        aa = [rng.choice(bounds) for _ in range(rng.randrange(30))]
        bb = aa + [rng.choice(bounds) for _ in range(rng.randrange(1,10))]
        rng.shuffle(bb)
        if rng.randrange(3)==0 and bb: bb.pop()
        a,b = snapshot(basis, aa), snapshot(basis,bb)
        same('_addition',a,b)
        # Independent multiplicity oracle plus first-occurrence removal order.
        pending = list(aa); residual=[]
        for v in bb:
            if v in pending: pending.remove(v)
            else: residual.append(v)
        assert result(new,'_addition',a,b) == (('held','nonadditive evidence revision requires separate inquiry') if pending else ('ok',tuple(residual)) if residual else ('held','no qualified additive evidence'))
    # Unhashable compatibility path: order and object identity of retained duplicate.
    x=N(basis=basis, source='x'); y=N(basis=basis,source='y'); x2=N(basis=basis,source='x')
    a,b=snapshot(basis,[x]),snapshot(basis,[x,y,x2]); r=same('_addition',a,b)
    assert r[1][1] is x2
    for a,b in ((a,snapshot(basis,[y])),(a,a),(a,snapshot(basis,[x,N(basis=basis,source='')])),(a,N(**{**vars(b),'axes':('B',)}))):
        assert same('_addition',a,b)[0]=='held'
    print('500 evidence differential/oracle comparisons; unhashable ordered fallback; 4 evidence holds')
    return basis


def make(seed):
    rng=Random(seed); cases=[]; groups=[]; rows={}; scope=('world',seed)
    for w in ((),('boss',)):
        outcomes=[]
        for g in range(1+seed%4):
            schedules=tuple((f'a{g}',str(j)) for j in range(1+rng.randrange(8)))
            o=N(schedules=schedules,attained=('claim',),gross=(('cash',g),),burdens=(),controllers=w,unresolved=())
            outcomes.append(o); groups.append((scope,w,schedules))
            for s in schedules:rows[scope,w,s]=(o.attained,o.gross,o.burdens,o.controllers,o.unresolved)
        cases.append(N(scope=scope,withdrawn=w,outcomes=tuple(outcomes)))
    laws=[]; support={}
    for j in range(1+seed%9):
        ss=tuple(tuple(s for s in g if rng.randrange(2)) for _,_,g in groups)
        l=N(focus_counts=((('A',),j),),offer_counts=((((0,),j),),),schedules=ss)
        laws.append(l);support[j]=frozenset((sc,w,s) for (sc,w,_),chosen in zip(groups,ss) for s in chosen)
    a=N(material=N(cases=tuple(cases)),laws=tuple(laws),views=((scope,('hyp',),()),))
    keep=tuple(j for j in range(len(laws)) if rng.randrange(2)) or (0,)
    keep=keep[::-1]; b=N(**{**vars(a),'laws':tuple(laws[j] for j in keep)})
    expected=(len(rows),len(laws),len(keep),sum(map(len,support.values())),sum(len(support[j]) for j in keep))
    cubes=tuple((j,tuple(zip(('g','h'),bits))) for j in range(len(laws)) for bits in product((True,False),repeat=2))
    remap={j:k for k,j in enumerate(keep)}
    before=N(conditional=a,cubes=cubes);after=N(conditional=b,cubes=tuple((remap[j],d) for j,d in cubes if j in remap))
    return a,b,expected,before,after


def contraction():
    for seed in range(300):
        a,b,expected,prior,after=make(seed)
        assert same('_audit',a,b)==('ok',expected)
        assert same('_cube_audit',prior,after)==('ok',None)
        assert same('_cube_keys',after)[0]=='ok'
    a,b,expected,prior,after=make(8)
    l=b.laws[0]
    malformed=N(**{**vars(l),'schedules':((('unbound',),),*l.schedules[1:])})
    for wrong in (N(**{**vars(b),'laws':(malformed,)}),N(**{**vars(b),'laws':(l,l)}),N(**{**vars(b),'laws':()}),N(**{**vars(b),'views':()})):
        assert same('_audit',a,wrong)[0]=='held'
    assert same('_cube_audit',prior,N(conditional=b,cubes=after.cubes[:-1]))[0]=='held'
    print('300 exact material-law audits against independent row/support oracle; 300 receipt cube contractions; 5 malformed cases held')


def time_pair(name,args):
    times=[[],[]]
    for _ in range(3):
        for j,m in enumerate((old,new)):
            t=perf_counter(); r=getattr(m,name)(*args);times[j].append(perf_counter()-t)
            if j==0: expected=r
            else: assert r==expected
    return f'{median(times[0]):.6f} -> {median(times[1]):.6f}s'


def bench(basis):
    bs=tuple(Bound(basis,f'source-{j}',match(A=j%2),F(0),F(1)) for j in range(6000))
    a,b=snapshot(basis,bs),snapshot(basis,(*reversed(bs),Bound(basis,'additional',match(A=0),F(0),F(1))))
    print('6000 distinct incumbent bounds, reversed successor order, 3 trials:',time_pair('_addition',(a,b)))
    ss=tuple((str(j),) for j in range(1800));o=N(schedules=ss,attained=(),gross=(),burdens=(),controllers=(),unresolved=())
    mat=N(cases=(N(scope=('world',),withdrawn=(),outcomes=(o,)),));laws=tuple(N(focus_counts=((('A',),j),),offer_counts=(),schedules=(ss,)) for j in range(12))
    a=N(material=mat,laws=laws,views=());b=N(material=mat,laws=laws[::-2],views=())
    print('1800 schedules, 12 prior/6 surviving laws, 3 trials:',time_pair('_audit',(a,b)))
    laws=tuple(N(focus_counts=tuple(((k,),j) for k in range(512)),offer_counts=(),schedules=()) for j in range(12))
    cubes=tuple((j,tuple(zip(range(9),bits))) for j in range(12) for bits in product((True,False),repeat=9))
    a=N(conditional=N(laws=laws),cubes=cubes)
    print('12 laws, 512-cell profiles, 6144 grant cubes, 3 trials:',time_pair('_cube_keys',(a,)))

if __name__=='__main__':
    basis=evidence();contraction();bench(basis)
