"""D69 exact B69 query differential, dense B70 ABI retained."""
import importlib.util, itertools, random, statistics, sys, time
from fractions import Fraction as F
from pathlib import Path
from B66_FROZEN_TRANSFER import Hypothesis
import B69_CONCLUSION_FEASIBILITY as candidate

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,Path(__file__).with_name(path));m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
base=load('preimage','preimage.py')
def hs(n):return tuple(Hypothesis((),(('A',i),),(),F((i%7)+1,8),F(1,2),1 if i%2 else -1,10,5,3,3) for i in range(n))
def problem(m,h,groups):return m.Problem(h,groups,sum(len(ss) for ss,_ in groups))
def compare(h,groups,claims,**kw):
    p=problem(base,h,groups);q=problem(candidate,h,groups)
    assert base._compile(p,claims)==candidate._compile(q,claims)
    a=base.query(p,claims,**kw);b=candidate.query(q,claims,**kw);assert a==b,(a,b);return a

def main():
    rng=random.Random(69);h=hs(3);checks=0;states=set()
    for _ in range(250):
        groups=tuple((tuple(sorted(set(tuple(v for _ in h for v in rng.choice(((0,0),(1,0),(1,1)))) for _ in range(rng.randrange(1,5))))),rng.randrange(1,7)) for _ in range(rng.randrange(0,7)))
        claims=tuple((i,rng.choice((None,'REPLICATE','REVERSE','ZERO','UNDEFINED')),rng.choice(('FULL','PROPER','TIE','UNDEFINED'))) for i in rng.sample(range(len(h)),rng.randrange(len(h)+1)))
        for opts in ({},{'work_cap':rng.randrange(1,1000)},{'node_cap':1},{'variable_cap':1}):
            r=compare(h,groups,claims,**opts);states.add(r['status']);checks+=1
    assert states=={'FEASIBLE','INFEASIBLE','HELD'}
    h=hs(12);groups=[]
    for i in range(180):
        fixed=tuple(v for j in range(11) for v in (1,(i>>j)&1))
        groups.append(((fixed+(1,0),fixed+(1,1)),i+1))
    groups=tuple(groups);claims=((11,None,'PROPER'),);p=problem(base,h,groups);q=problem(candidate,h,groups)
    timings=[[],[]]
    for _ in range(5):
        for i,(m,obj) in enumerate(((base,p),(candidate,q))):
            start=time.perf_counter();r=m.query(obj,claims);timings[i].append(time.perf_counter()-start)
            if i==0:expected=r
            else:assert r==expected
    assert r['status']=='FEASIBLE';assert base._compile(p,claims)==candidate._compile(q,claims)
    print(f'{checks} exact differential courts including all statuses and cap holds; 5 workload parity trials')
    print(f'180 groups / 360 variables / 12 hypotheses; logical work {r["work"]}, nodes {r["nodes"]}, status {r["status"]}')
    print(f'query medians {statistics.median(timings[0]):.6f} -> {statistics.median(timings[1]):.6f}s')
    for m,obj in ((base,p),(candidate,q)):
        try:m.query(obj,((0,'BAD',None),));raise AssertionError('invalid claim accepted')
        except ValueError:pass
    print('invalid claim refused; dense compile output exact in all courts')
if __name__=='__main__':main()
