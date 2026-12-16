"""Route cache-hit admission checks without caching their results."""
from pathlib import Path
from time import perf_counter
from statistics import median
import gc
import test_D111 as d111
from records_more import material as m, gate as g, history as h, lineage as l, role as r
P=Path(__file__).parent
base=d111.load

def load(version):
    fields,counts=base('D111')
    if version=='D112':
        # Reload exact validators only; search wrappers and their original
        # counter instrumentation stay intact.
        for mod,filename,start,end,key in ((m,'material_D112.py','def _validate(','\ndef _possible(','material_validation'),(g,'gate_D112.py','def _gate_inputs(','\ndef discover_gate(','gate_validation')):
            s=(P/filename).read_text();exec(s[s.index(start):s.index(end)],mod.__dict__)
            name=start.split('(')[0][4:];fn=getattr(mod,name)
            def counted(fn,key):
                def call(*a,**kw):counts[key]+=1;return fn(*a,**kw)
                return call
            setattr(mod,name,counted(fn,key))
        exec((P/'gate_replay_D112.py').read_text(),g.__dict__)
        exec((P/'c72_post_D112.py').read_text(),h.__dict__)
        l.discover_history=r.discover_history=h.discover_history
    return fields,counts

def court():
    d111.load=lambda version:load('D111' if version=='D110' else 'D112')
    try:d111.court()
    finally:d111.load=base
    # Explicit different admission carrier on an existing completed replay:
    # cached mathematical work can remain, but the routing closure must not
    # answer membership for another admission tuple.
    _,counts=load('D112');p,ad=d111.d110.d.fixture(3);e=p.search.epochs[0]
    contains=m._admission_contains(ad);mr=h._material_replayer(ad,contains);gr=g._gate_replayer(ad,contains)
    for replay,src,rows in ((mr,e.material,e.ledgers),(gr,e.gates[0].premise,e.gates[0].decisions)):
        a=replay(src,rows,admitted=ad);b=replay(src,rows,admitted=ad);assert a==b and a is not b
        for drop in (src,rows[0]):
            try:replay(src,rows,admitted=tuple(x for x in ad if x!=drop))
            except d111.d110.d.DiscoveryHold:pass
            else:raise AssertionError('stale routed admission')
    print('four different-admission cache-hit refusals; fresh wrappers and complete validation')

def bench():
    for n,trials in ((3,4),(4,2)):
        load('D111');p,ad=d111.d110.d.fixture(n);expected=None;times=[[],[]]
        for trial in range(trials):
            for i in ((0,1) if trial%2==0 else (1,0)):
                loaded=load(('D111','D112')[i]);gc.collect();start=perf_counter();out,c=d111.d110.prior.run('post',p,ad,2,4,3,loaded=loaded);times[i].append(perf_counter()-start)
                if expected is None:expected=(out,c)
                assert (out,c)==expected;del out,c
        print('composed',len(p.candidates),'lineages',len(expected[0][1].assignments),'assignments; balanced',trials,'trials',*[round(median(v),6) for v in times], 'raw',times,'counters',expected[1],flush=True)

if __name__=='__main__':court();bench()
