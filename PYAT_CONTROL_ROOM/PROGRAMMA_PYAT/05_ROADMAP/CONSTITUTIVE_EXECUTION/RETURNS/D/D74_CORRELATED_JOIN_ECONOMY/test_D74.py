import random, itertools, time, statistics
from preimage import _join as old
from patch import _join as new

def make(seed):
    rng=random.Random(seed); gs=tuple('abcdef'); axes=('A','B','C')
    counts=tuple({a:rng.randrange(3) for a in axes} for _ in range(1+rng.randrange(7)))
    laws=tuple(j for j in range(len(counts)) if rng.randrange(2))
    known={g:rng.choice((True,False)) for g in gs if rng.randrange(4)==0}
    relations=[]
    for _ in range(rng.randrange(6)):
        a=tuple(rng.sample(axes,rng.randrange(4)));g=tuple(rng.sample(gs,rng.randrange(5)))
        rows=tuple(dict.fromkeys((tuple(rng.randrange(3) for _ in a),tuple(rng.choice((False,True)) for _ in g)) for _ in range(1+rng.randrange(18))))
        relations.append((a,g,rows))
    return laws,tuple(relations),known,counts

def oracle(args,cubes):
    laws,relations,known,counts=args
    keys=tuple(sorted(set(known)|{g for _,gs,_ in relations for g in gs}))
    expected=set()
    for j in laws:
        for bits in itertools.product((False,True),repeat=len(keys)):
            d=dict(zip(keys,bits))
            if any(d[k]!=v for k,v in known.items()):continue
            if all((tuple(counts[j][a] for a in axes),tuple(d[g] for g in gs)) in rows for axes,gs,rows in relations):expected.add((j,tuple(sorted(d.items()))))
    assert set(cubes)==expected

def main():
    cases=0;oracles=0
    for seed in range(300):
        args=make(seed)
        for budget in (1,2,7,13,31,100,1000,100000):
            a=old(*args,budget);b=new(*args,budget);assert a==b,(seed,budget,a,b);cases+=1
        a=new(*args,100000);assert a is not None;oracle(args,a);oracles+=1
    # Shared access identities, repeated empirical margin projections, many
    # incompatible Cartesian pairs; logical charge remains unmodified.
    gs=tuple(f'g{i}' for i in range(9));values=tuple(itertools.product((False,True),repeat=len(gs)))
    rows=tuple(((),v) for v in values)
    rel=( ((),gs,rows), ((),gs,rows) )
    args=(tuple(range(4)),rel,{},tuple({} for _ in range(4)))
    budget=4*(len(rows)*3+len(rows)**2)
    ts=[[],[]]
    for _ in range(3):
        for k,fn in enumerate((old,new)):
            t=time.perf_counter();r=fn(*args,budget);ts[k].append(time.perf_counter()-t)
            if k==0:expected=r
            else:assert r==expected
    assert len(r)==2048 and old(*args,budget-1) is None and new(*args,budget-1) is None
    print(f'{cases} exact budget/result comparisons; {oracles} exhaustive grant-world comparisons')
    print(f'4 laws / 2 relations / 512 rows each / {budget} logical charges; {len(r)} exact cubes; one-below budget held')
    print(f'3 timing trials, median {statistics.median(ts[0]):.6f} -> {statistics.median(ts[1]):.6f}s')
if __name__=='__main__':main()
