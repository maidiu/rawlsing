"""Differential and independent oracle for the actual C108 audit excerpt."""
from types import SimpleNamespace as N
from random import Random
from time import perf_counter
from statistics import median
from itertools import product
import preimage as old
import candidate as new


def reading(rows, supports, rng, regroup=False):
    cases=[];groups=[]
    for scope, withdrawal in sorted({k[:2] for k in rows}):
        outcomes=[];byvalue={}
        for k,v in rows.items():
            if k[:2]==(scope,withdrawal):byvalue.setdefault(v,[]).append(k)
        for v,ids in byvalue.items():
            rng.shuffle(ids)
            chunks=[ids] if regroup else [ids[i:i+3] for i in range(0,len(ids),3)]
            for chunk in chunks:
                outcomes.append(N(attained=v[0],gross=v[1],burdens=v[2],controllers=v[3],unresolved=v[4],schedules=tuple(k[2] for k in chunk)))
                groups.append(chunk)
        cases.append(N(scope=scope,withdrawn=withdrawal,outcomes=tuple(outcomes)))
    laws=[]
    for j,keep in supports.items():
        laws.append(N(focus_counts=((('a',),j),(('b',),100-j)),offer_counts=(),schedules=tuple(tuple(k[2] for k in g if k in keep) for g in groups)))
    rng.shuffle(laws)
    return N(material=N(cases=tuple(cases)),laws=tuple(laws))


def generate(seed):
    rng=Random(seed);rows={};mapping={};newrows={};survives=set()
    acts=tuple('abcdef'[:2+seed%5])
    for i in range(1+seed%3):
        scope=(f's{i}',);dest=(f't{i}',)
        unknown=set(rng.sample(acts,1+seed%len(acts)))
        settled={k:rng.choice((True,False)) for k in unknown if rng.randrange(2)}
        mapping[scope]=(dest,settled)
        for w in ((),('boss',)):
            for bits in product((False,True),repeat=len(acts)):
                schedule=tuple(a for a,b in zip(acts,bits) if b)
                if rng.randrange(4)==0:continue
                k=(scope,w,schedule)
                unresolved=tuple(sorted(unknown&set(schedule)))
                v=(('income',) if len(schedule)%2 else (), (('cash',len(schedule)%3),), (), (), unresolved)
                rows[k]=v
                if any(settled.get(a) is False for a in schedule):continue
                survives.add(k);newrows[(dest,w,schedule)]=(*v[:4],tuple(a for a in unresolved if a not in settled))
    supports={j:{k for k in rows if rng.randrange(3)} for j in range(1+seed%9)}
    new_supports={j:{(mapping[k[0]][0],*k[1:]) for k in keep&survives} for j,keep in supports.items()}
    before=reading(rows,supports,rng);after=reading(newrows,new_supports,rng,regroup=True)
    oracle=(len(rows),len(newrows),len(supports),sum(map(len,supports.values())),sum(map(len,new_supports.values())))
    return before,after,mapping,oracle


def fail(a,b,m):
    for owner in (old,new):
        try:owner._audit(a,b,m)
        except owner.AccessHold:continue
        raise AssertionError('malformed audit accepted')


def adverse():
    a,b,m,_=generate(8)
    # Duplicate exact schedules, unsupported schedule within wrong outcome,
    # scientific law alias, lost law support, modified material consequences,
    # and aliased field mapping.
    c=b.material.cases[0];o=c.outcomes[0];l=b.laws[0]
    def altered(case):return N(material=N(cases=(case,*b.material.cases[1:])),laws=b.laws)
    def outcome(**kw):return N(**{**vars(o),**kw})
    def case(outs):return N(**{**vars(c),'outcomes':outs})
    def law(**kw):return N(**{**vars(l),**kw})
    fail(a,altered(case((outcome(schedules=(*o.schedules,o.schedules[0])),*c.outcomes[1:]))),m)
    fail(a,N(material=b.material,laws=(law(schedules=((('unbound',),),*l.schedules[1:])),*b.laws[1:])),m)
    fail(a,N(material=b.material,laws=(*b.laws,b.laws[0])),m)
    fail(a,N(material=b.material,laws=b.laws[1:]),m)
    fail(a,altered(case((outcome(burdens=(('worker',999),)),*c.outcomes[1:]))),m)
    mm=dict(m);ks=list(mm);mm[ks[1]]=(mm[ks[0]][0],mm[ks[1]][1]);fail(a,b,mm)
    # The empty-group case allows empty support, but no nonempty support.
    e=N(schedules=(),attained=(),gross=(),burdens=(),controllers=(),unresolved=())
    def empty(scope):return N(material=N(cases=(N(scope=scope,withdrawn=(),outcomes=(e,)),)),laws=(N(focus_counts=(),offer_counts=(),schedules=((),)),))
    a,b=empty(('old',)),empty(('new',));m={('old',):(('new',),{})}
    assert old._audit(a,b,m)==new._audit(a,b,m)==(0,0,1,0,0)
    b.laws[0].schedules=((('a',),),);fail(a,b,m)


def bench():
    rng=Random(77);scope=('old',);dest=('new',);rows={(scope,(),(f'a{i}',)):((),(),(),(),()) for i in range(1800)}
    supports={j:set(rows) for j in range(12)}
    newrows={(dest,*k[1:]):v for k,v in rows.items()};ns={j:set(newrows) for j in supports}
    a=reading(rows,supports,rng,True);b=reading(newrows,ns,rng,True);m={scope:(dest,{})}
    times=[[],[]]
    for _ in range(3):
        for j,fn in enumerate((old._audit,new._audit)):
            t=perf_counter();r=fn(a,b,m);times[j].append(perf_counter()-t)
            assert r==(1800,1800,12,21600,21600)
    print(f'1800 schedules / 12 laws / 43200 support memberships; 3 trials: median {median(times[0]):.6f} -> {median(times[1]):.6f}s')


def main():
    for seed in range(240):
        a,b,m,oracle=generate(seed)
        assert old._audit(a,b,m)==new._audit(a,b,m)==oracle,seed
    adverse()
    print('240 exact generated contraction comparisons against independent row/support oracle; 7 malformed cases rejected; empty-group parity')
    bench()

if __name__=='__main__':main()
