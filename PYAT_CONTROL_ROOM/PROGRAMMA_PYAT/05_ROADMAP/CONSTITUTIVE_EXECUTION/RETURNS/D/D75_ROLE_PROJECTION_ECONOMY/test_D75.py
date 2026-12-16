import random,itertools,time,statistics
from preimage import _project as old, AccessHold as OldHold
from candidate import _project as new, AccessHold as NewHold
from join_preimage import _join as old_join
from join_candidate import _join as new_join

def fixture(seed):
    rng=random.Random(seed);cells=tuple(range(1+seed%8));before={k:rng.choice((None,None,True,False)) for k in cells}
    after={k:(rng.choice((None,True,False)) if v is None else v) for k,v in before.items()}
    eligible=tuple(k for k,v in before.items() if v is not False);req={}
    for j in range(seed%9):
        if not eligible:break
        ks=tuple(rng.sample(eligible,rng.randrange(1,len(eligible)+1)))
        if any(before[k] is None for k in ks):req[(j%3,str(j))]=ks
    return req,before,after

def joined(groups):
    relations=tuple(((),grants,tuple(((),row) for row in rows)) for grants,rows in groups)
    args=((0,1),relations,{},({},{}),1000000)
    a=old_join(*args);b=new_join(*args);assert a==b and a is not None
    return a

def oracle(req,after):
    free=tuple(k for k in after if after[k] is None)
    return {tuple(sorted((g,all(d[k] is True for k in r)) for g,r in req.items()))
            for bits in itertools.product((False,True),repeat=len(free)) for d in ({**after,**dict(zip(free,bits))},)}

def main():
    courts=0
    for seed in range(300):
        args=fixture(seed)
        for cap in (1,2,3,7,16,31,64,255,4096):
            assert old(*args,cap)==new(*args,cap),(seed,cap);courts+=1
        groups,visited=new(*args,4096);assert groups is not None
        cubes=joined(groups)
        assert {c for j,c in cubes if j==0}==oracle(args[0],args[2]),seed
    # Known-denial, strict Boolean and original identity guards.
    for args in (({'g':('a',)},{'a':False},{'a':False},4),({'g':('a',)},{'a':None},{'a':1},4),({'g':('a',)},{'a':True},{'a':False},4),({'g':('a','a')},{'a':None},{'a':None},4)):
        for fn,H in ((old,OldHold),(new,NewHold)):
            try:fn(*args);raise AssertionError('invalid input accepted')
            except H:pass
    # Many shared free role cells yield only two access vectors.
    cells=tuple(range(17));before=dict.fromkeys(cells);req={(i,'activity'):cells for i in range(12)}
    args=(req,before,before,1<<len(cells));ts=[[],[]]
    for _ in range(3):
        for i,fn in enumerate((old,new)):
            t=time.perf_counter();r=fn(*args);ts[i].append(time.perf_counter()-t)
            if i==0:expected=r
            else:assert r==expected
    assert r[1]==131072 and len(r[0][0][1])==2
    assert new(req,before,before,131071)==old(req,before,before,131071)==(None,131071)
    print(f'{courts} exact projection/budget comparisons; 300 joined C106-to-C105 exhaustive grant-world comparisons; 4 invalid input cases refused')
    print('17 shared free role cells / 12 activities; 131072 logical assignments / 2 exact joint grant rows; one-below budget held')
    print(f'3 timing trials, median {statistics.median(ts[0]):.6f} -> {statistics.median(ts[1]):.6f}s')
if __name__=='__main__':main()
