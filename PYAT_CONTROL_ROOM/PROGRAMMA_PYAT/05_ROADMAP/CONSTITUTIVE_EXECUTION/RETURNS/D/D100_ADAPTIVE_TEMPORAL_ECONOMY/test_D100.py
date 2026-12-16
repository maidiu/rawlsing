"""Adaptive index selection: large repeated, small, and one-use groups."""
from random import Random
from dataclasses import replace
import test_D98 as t

calls=[]
original=t.b._MiddleIndex
class Counting(original):
    def __init__(self,options,budget):
        calls.append(len(options));super().__init__(options,budget)
t.b._MiddleIndex=Counting


def group(seed,n,left_count,width):
    rng=Random(seed);pool=tuple(t.row(1,0,i) for i in range(4*n));left=t.row(0,0,0);right=t.row(2,0,0)
    def sample():return tuple(replace(w) if rng.randrange(2) else w for w in rng.choices(pool,k=width))
    return (t.pair(t.edge(0,0,0,(left,),sample(),i) for i in range(left_count)),
            t.pair(t.edge(1,0,0,sample(),(right,),j) for j in range(n)))

n=0;oracles=0;indexed=0;direct=0
for seed in range(144):
    # Includes 7/8 option threshold, one-use and 3/4 left-row threshold,
    # as well as repeated wider groups. Vary cap across rejected gaps.
    size=(1,7,8,16,24,32)[seed%6];uses=(1,2,8,24)[seed//6%4];width=(3,4,12)[seed//24%3]
    pairs=group(seed,size,uses,width)
    for cap in (1,7,size,size*uses-1 or 1,size*uses,65536):
        calls.clear();out=t.check(pairs,cap,4096);n+=1
        if size<8 or uses<2 or width<4:
            assert not calls;direct+=1
        else:
            assert calls==[size];indexed+=1
        if cap==65536:t.oracle(pairs,out);oracles+=1
print(f'{n} adaptive complete chain/budget comparisons; {oracles} exhaustive oracles; {direct} direct selections, {indexed} indexed selections; exact threshold/cap boundaries')
