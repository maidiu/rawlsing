"""D68: generated projected truth counts; incumbent B67 and B69.prepare.
B66 only exact used declarations, B69 exact prepare source excerpt, no Study IO."""
import dataclasses, importlib.util, itertools, random, statistics, sys, time
from fractions import Fraction as F
from pathlib import Path
from B66_FROZEN_TRANSFER import Frozen,Hypothesis
from B69_CONCLUSION_FEASIBILITY import prepare
import B69_CONCLUSION_FEASIBILITY as owner
import B67_PARTIAL_TRANSFER as candidate

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,Path(__file__).with_name(path)); m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
base=load('preimage','preimage.py')
def normal(x):
    if dataclasses.is_dataclass(x): return (type(x).__name__,normal(dataclasses.asdict(x)))
    if isinstance(x,dict):return {k:normal(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return tuple(normal(v) for v in x)
    return x

def fixture(domain=(0,1),singleton=False):
    bs=(1,) if singleton else (0,1)
    hs=tuple(Hypothesis((('A',a),),(('B',b),),(),F((i%7)+1,8),F(1,2),1 if i%2 else -1,10,5,3,3) for i,(a,b) in enumerate(itertools.islice(itertools.cycle(itertools.product(domain,bs)),32)))
    f=Frozen('source','digest',(('A',domain),('B',bs)),hs)
    m={'B':('b',tuple((v,v) for v in bs)),'A':('a',tuple((v,v) for v in domain))}
    return f,m

def run(fn,f,m,rows):return fn(f,'target',rows,('extra','a','b'),m,eligible_n=sum(n for _,n in rows))
def same(f,m,rows):
    a=run(base.assess,f,m,rows);b=run(candidate.assess,f,m,rows);assert normal(a)==normal(b)
    return a

def main():
    rng=random.Random(821);checks=0
    for single in (False,True):
        f,m=fixture(singleton=single)
        for _ in range(100):
            rows=[((i,rng.choice((0,1,None)),rng.choice((1,None) if single else (0,1,None))),rng.randrange(5)) for i in range(rng.randrange(50))]
            same(f,m,rows);checks+=1
    f,m=fixture(tuple(range(4500)));rows=[((i,i,1),1) for i in range(4500)]+[((i,0,None),2) for i in range(50)]
    same(f,m,rows);checks+=1
    f,m=fixture();rows=[((i,i%2,(i//2)%2 if i%3 else None),i%5+1) for i in range(40000)]
    t=[[],[]]
    for _ in range(3):
        for k,fn in enumerate((base.assess,candidate.assess)):
            st=time.perf_counter();r=run(fn,f,m,rows);t[k].append(time.perf_counter()-st)
            if k==0:expected=normal(r)
            else:assert normal(r)==expected
    print(f'{checks} generated parity courts; 3 large-workload parity trials: 40000 rows, 32 hypotheses, 6 projected patterns')
    print(f'assess medians {statistics.median(t[0]):.6f} -> {statistics.median(t[1]):.6f}s')
    for cap in (1,100):
        owner.assess=base.assess;a=prepare(f,'target',rows,('extra','a','b'),m,eligible_n=sum(n for _,n in rows),signature_cap=cap)
        owner.assess=candidate.assess;b=prepare(f,'target',rows,('extra','a','b'),m,eligible_n=sum(n for _,n in rows),signature_cap=cap)
        assert normal(a)==normal(b)
    print('actual B69.prepare complete and signature-cap-held parity')
    for row in ((0,True,1),(0,9,1),(0,1),):
        for fn in (base.assess,candidate.assess):
            try:run(fn,f,m,[(row,1)]);raise AssertionError('bad positive row accepted')
            except ValueError:pass
    print('malformed, unmapped and bool positive rows refused')
if __name__=='__main__':main()
