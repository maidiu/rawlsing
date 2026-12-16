import test_D112 as d
from time import perf_counter
import gc
print('fixture start',flush=True);d.load('D111');p,ad=d.d111.d110.d.fixture(4);print('fixture',len(p.candidates),len(ad),flush=True)
for v in ('D112','D111'):
    loaded=d.load(v);gc.collect();s=perf_counter();out,c=d.d111.d110.prior.run('post',p,ad,2,4,3,loaded=loaded);print(v,perf_counter()-s,len(out[1].assignments),c,flush=True)
    if v=='D112':expected=(out,c)
    else:assert (out,c)==expected;print('full value and counter parity',flush=True)
