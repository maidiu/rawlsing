"""Conserve the complete native graph qualification within one C73 read."""
from pathlib import Path
from statistics import median
from time import perf_counter
import gc
import test_D113 as d
from records_more import material as m
P=Path(__file__).parent
base=d.load

def load(version):
    fields,counts=base('D111' if version=='D111' else 'D113')
    if version=='D114':
        ns=fields.__globals__;exec((P/'c73_post_D114.py').read_text(),ns);fields=ns['fields']
    return fields,counts

def court():
    d.load=lambda v:load('D111' if v=='D111' else 'D114')
    try:d.court()
    finally:d.load=base
    # Count only whole-formation normalization invocations from the C73
    # reader; the genuine whole-graph guard remains mandatory.
    for v in ('D113','D114'):
        fields,c=load(v);p,ad=d.d.d110.d.fixture(3);normal=m._immutable_digest_value;scans=[]
        def counted(x):
            if type(x).__name__=='Formation':scans.append(x)
            return normal(x)
        m._immutable_digest_value=counted
        try:out,c=d.d.d110.prior.run('post',p,ad,2,4,3,loaded=(fields,c))
        finally:m._immutable_digest_value=normal
        assert len(scans)==(36 if v=='D113' else 0),(v,len(scans))
        if v=='D113':expected=(out,c)
        else:assert (out,c)==expected
    print('36 repeated per-formation graph normalizations -> 0, exact outputs and counters conserved',flush=True)

def bench(n,trials):
    load('D111');p,ad=d.d.d110.d.fixture(n);expected=None;times=[[],[],[]];counts=[]
    for trial in range(trials):
        for i in ((0,1,2) if trial%2==0 else (2,1,0)):
            loaded=load(('D111','D113','D114')[i]);gc.collect();start=perf_counter();out,c=d.d.d110.prior.run('post',p,ad,2,4,3,loaded=loaded);times[i].append(perf_counter()-start)
            if expected is None:expected=out
            assert out==expected;counts.append((i,c));del out
    print('composed',len(p.candidates),'lineages',len(expected[1].assignments),'assignments, trials',trials,'D111/D113/D114',*[round(median(v),6) for v in times],'raw',times,'counters',counts[:3],flush=True)

if __name__=='__main__':court();bench(3,4)
