"""Balanced timing, with allocation/cleanup outside the timed region."""
from pathlib import Path
import gc
import test_D97 as t
# Both candidate helpers use the same D94 canonical function in this court.
exec(Path(__file__).with_name('canonical_D94.py').read_text(), t.__dict__)
t.old,t.Old=t.load('pre');t.new,t.New=t.load('post')
t.courts()
pairs=t.records(12000)
for name,fn in [('export',lambda o:o.as_dict()),('export_hash',lambda o:t.semantic_hash(o.as_dict()))]:
    expected=tuple(fn(p[0]) for p in pairs)
    times=[[],[]]
    for trial in range(6):
        for i in ((0,1) if trial%2==0 else (1,0)):
            gc.collect()
            start=t.perf_counter();res=tuple(fn(p[i]) for p in pairs);times[i].append(t.perf_counter()-start)
            assert res==expected
            del res
    print(f'12000 D94 record {name}, balanced 6 trials median {t.median(times[0]):.6f} -> {t.median(times[1]):.6f}s; raw {times}')
