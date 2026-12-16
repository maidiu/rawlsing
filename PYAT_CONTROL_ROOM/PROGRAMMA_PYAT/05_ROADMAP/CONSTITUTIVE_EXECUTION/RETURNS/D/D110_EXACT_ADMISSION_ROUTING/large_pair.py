import test_D110 as t
from time import perf_counter
import gc
t.prior.load('post');p,ad=t.d.fixture(4);print('paired fixture',len(p.candidates),'lineages',len(ad),'independent admissions')
results=[]
for ver in ('D105-108','D110'):
    loaded=t.load(ver);gc.collect();start=perf_counter();out,c=t.prior.run('post',p,ad,2,4,3,loaded=loaded);elapsed=perf_counter()-start;results.append((out,c));print(ver,elapsed,len(out[1].assignments),'assignments',len(out[-1][0][1]),'origin lineages',c,flush=True)
assert results[0]==results[1];print('complete full-value and all-counter equality')
