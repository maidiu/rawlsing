"""Mixed scientific/material admission qualification, no scientific evidence reuse."""
from pathlib import Path
from statistics import median
from time import perf_counter
import gc
import test_D114 as d
from records_more import material as m,role as r,lineage as l
from mixed_records import science,participation,inquiry
P=Path(__file__).parent
base=d.load

def load(version):
    fields,counts=base('D111' if version=='D111' else 'D114')
    if version=='D115':exec((P/'c93_receive_D115.py').read_text(),r.__dict__)
    return fields,counts

class Bomb:
    def __eq__(self,other):raise AssertionError('unrelated scientific descendant compared')
    def __deepcopy__(self,memo):raise AssertionError('unrelated scientific descendant copied')

def mixed():
    # Exact source-native class declarations; deliberately noncanonical
    # unrelated payloads are never examined by material verification.
    x=Bomb()
    return (science.Snapshot(x,(),()),participation.Condition('Y','work','worker',1,2,None,x,(),'independent','work'),inquiry.Receipt(x,x,[x],'source','warrant'))

def run(v,p,ad,**kw):return d.d.d.d110.prior.run('post',p,ad,2,4,3,loaded=load(v),**kw)

def court():
    original=d.d.load
    d.d.load=lambda v:load('D111' if v=='D111' else 'D115')
    try:d.d.court()
    finally:d.d.load=original
    for seed in range(12):
        load('D114');p,ad=d.d.d.d110.d.fixture(2+seed%2,seed,wide=seed%3==0);ad=(*ad,*mixed())
        a,ac=run('D114',p,ad);b,bc=run('D115',p,ad);assert a==b and ac['family']==bc['family']+1,(ac,bc)
        for drop in ('formation','ledger','access','binding'):
            x,xc=run('D114',p,ad,drop=drop);y,yc=run('D115',p,ad,drop=drop);assert x==y and x[-1][0]=='held'
    print('60 mixed-carrier composed/revocation comparisons, actual source-native class declarations; unrelated descendant equality/copy not invoked')
    fields,c=load('D115');p,ad=d.d.d.d110.d.fixture(3);f=l.receive(p,admitted=ad);s=d.d.d.d110.prior.source(f,2,3,2);ad=(*ad,*r._source_dependencies(s));q=r.prepare(s,admitted=ad);ad=(*ad,*r.dependencies(q));root=r.receive(q,admitted=ad,warrant='independent');ad=(*ad,root)
    assert r._qualify_family_replay(root,(*ad,*mixed()))
    assert not r._qualify_family_replay(root,(*ad,m.Resource(['mutable'],'unit','account')))
    assert not r._qualify_family_replay(root,(*ad,Bomb()))
    class Meta(type):
        __hash__=None
        def __eq__(self,other):raise AssertionError('metaclass equality')
    class Foreign(metaclass=Meta):pass
    assert not r._qualify_family_replay(root,(*ad,Foreign()))
    old=science.Snapshot.__eq__
    try:
        science.Snapshot.__eq__=lambda a,b:True
        assert not r._qualify_family_replay(root,(*ad,*mixed()))
    finally:science.Snapshot.__eq__=old
    print('four mutable relevant/foreign/custom equality/metaclass cold guards')

def bench(n,trials):
    load('D114');p,ad=d.d.d.d110.d.fixture(n);ad=(*ad,*mixed());expected=None;times=[[],[]];counts=[]
    for trial in range(trials):
        for i in ((0,1) if trial%2==0 else (1,0)):
            loaded=load(('D114','D115')[i]);gc.collect();start=perf_counter();out,c=d.d.d.d110.prior.run('post',p,ad,2,4,3,loaded=loaded);times[i].append(perf_counter()-start)
            if expected is None:expected=out
            assert out==expected;counts.append(c);del out
    print('mixed composed',len(p.candidates),'lineages',len(expected[1].assignments),'assignments, trials',trials,'D114/D115',*[round(median(v),6) for v in times],'raw',times,'counters',counts[:2],flush=True)

if __name__=='__main__':court();bench(3,4)
