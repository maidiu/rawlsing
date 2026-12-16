"""Exact C80 paired patterns, pair order and real retained modeled read."""
from itertools import combinations
from random import Random
from time import perf_counter
from statistics import median
from types import FunctionType
from dataclasses import asdict
import json
import pytest
import C80_COMMON_COHORT_CONTRAST as c
import D42_BASELINE_C80 as b
from test_C80_COMMON_COHORT_CONTRAST import problem,target
from fractions import Fraction as F

old=FunctionType(b.read.__code__,c.__dict__,b.read.__name__,b.read.__defaults__,b.read.__closure__);old.__kwdefaults__=b.read.__kwdefaults__

def old_patterns(rows,width):
    return tuple((a,b,tuple(sorted({(r[a],r[b]) for r in rows}))) for a,b in combinations(range(width),2))
def old_pairs(rows):return tuple((a,b) for a,b in combinations(range(len(rows)),2) if rows[a]!=rows[b])

@pytest.mark.parametrize('seed',range(25))
def test_pattern_and_pair_order(seed):
    rng=Random(seed);width=rng.randint(1,12);pool=tuple(tuple(rng.choice((False,True)) for _ in range(width)) for _ in range(rng.randint(1,8)))
    rows=tuple(rng.choice(pool) for _ in range(rng.randint(1,80)))
    assert tuple(c._paired_patterns(rows,width))==old_patterns(rows,width)
    assert tuple(c._different_outcome_pairs(rows))==old_pairs(rows)

@pytest.mark.parametrize('offers',[ (('A',),('B',),('A','B')), (('A',),('B',)), (('A','B'),) ])
@pytest.mark.parametrize('pair_budget',[1,10])
def test_actual_cohort_full_receipt(offers,pair_budget):
    s,_=target();q,ad=problem(s,offers)
    before=old(s,q,admitted=ad,pair_budget=pair_budget);after=c.read(s,q,admitted=ad,pair_budget=pair_budget)
    assert asdict(before)==asdict(after)


def test_actual_one_vector_and_early_budget():
    s,_=target((F(0),));q,ad=problem(s,(('A','B'),))
    for limits in ({},{'table_budget':1},{'contrast_budget':1}):assert asdict(old(s,q,admitted=ad,**limits))==asdict(c.read(s,q,admitted=ad,**limits))


def measure():
    # Explicit projection-tail workload (no solver timings implied): many
    # full offered margins share a feasibility outcome vector.
    rng=Random(82);width=128;pool=tuple(tuple(rng.choice((False,True)) for _ in range(width)) for _ in range(16));rows=tuple(pool[i%16] for i in range(4096));result=[]
    for name,fn in [('old',old_patterns),('new',lambda rows,w:tuple(c._paired_patterns(rows,w)))]:
        times=[]
        for _ in range(3):t=perf_counter();v=fn(rows,width);times.append(perf_counter()-t)
        if name=='old':expected=v
        else:assert v==expected
        result.append(dict(operation='all paired patterns',version=name,seconds=times,median=median(times),patterns=len(v),witnesses=len(rows),distinct_vectors=len(set(rows))))
    # All identical outcomes: exact zero differing pairs, old scans N^2.
    rows=(pool[0],)*4096
    for name,fn in [('old',old_pairs),('new',lambda rows:tuple(c._different_outcome_pairs(rows)))]:
        times=[]
        for _ in range(3):t=perf_counter();v=fn(rows);times.append(perf_counter()-t);assert v==()
        result.append(dict(operation='same-outcome pair scan',version=name,seconds=times,median=median(times),pairs=len(v),witnesses=len(rows)))
    print(json.dumps(result,indent=2))
if __name__=='__main__':measure()
