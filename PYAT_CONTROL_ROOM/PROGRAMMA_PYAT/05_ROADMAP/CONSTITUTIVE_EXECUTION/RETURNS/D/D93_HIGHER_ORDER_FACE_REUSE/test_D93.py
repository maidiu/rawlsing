"""Complete B131 scan differential; immutable retained owner fixture."""
from collections import Counter
from itertools import combinations, product
from math import prod
from random import Random
from types import ModuleType, SimpleNamespace
from statistics import median
from time import perf_counter
import sys
import pre,post,digest_owner as digest_module

class Held(Exception):pass
class Rows(tuple):
    def __iter__(self):
        self.scans+=1
        return super().__iter__()
    def __new__(cls,data):
        x=super().__new__(cls,data);x.scans=0;return x

m=ModuleType('mastra.families');m.Held=Held;sys.modules[m.__name__]=m
sys.modules['B125_SEMANTIC_ORIGINATION']=digest_module

class Study:
    def __init__(self,axes,panels,domains,worlds,*,epoch='old',revoked=False,short=False):
        self.refs=axes;self.panels=panels;self.calls=0;self.reads=Counter();self.rows={};self.pins={};self.revoked=revoked
        for panel in panels:
            ix=tuple(axes.index(a) for a in panel)
            counts=Counter(tuple(row[i] for i in ix) for row in worlds)
            if short:counts[next(iter(counts))]-=1
            self.rows[panel]=Rows(sorted(counts.items()))
            self.pins[panel]=(epoch,panel,'retained-product')
        self.cut=dict(domains=domains,pins=tuple((p,*self.pins[p]) for p in panels),meanings={a:'qualified' for a in axes},
                      basis=SimpleNamespace(frame=('frame',len(worlds))),cut=epoch)
    def _scientific_panel(self,panel):
        self.reads[panel]+=1
        if self.revoked:raise Held('retained panel revoked')
        return self.pins[panel],self.rows[panel]
    def run(self,mod,prior=None,**opts):return mod.scan(self,self.cut,prior or {},**opts)
    def reset(self):
        self.reads.clear()
        for rows in self.rows.values():rows.scans=0
    def counts(self):return sum(self.reads.values()),sum(x.scans for x in self.rows.values())


def fixture(seed):
    rng=Random(seed);axes=tuple('a'+str(i) for i in range(3+seed%7));domains={a:tuple('abc'[:rng.randint(2,3)]) for a in axes}
    panels=tuple(dict.fromkeys(tuple(a for a in axes if rng.randrange(3)) for _ in range(3+seed%12)))
    panels=tuple(p for p in panels if p)
    worlds=tuple(tuple(rng.choice(domains[a]) for a in axes) for _ in range(60))
    return Study(axes,panels,domains,worlds),worlds


def check(result,study,worlds,opts):
    signals,coverage,offsets=result
    panels=tuple(sorted(study.panels,key=len))
    for signal in signals:
        scope=tuple(signal['scope']);assert not any(set(scope)<=set(p) for p in panels)
        faces=tuple(combinations(scope,len(scope)-1));assert len(faces)==len(signal['observed_faces'])
        for face,row in zip(faces,signal['observed_faces']):
            owner=next(p for p in panels if set(face)<=set(p));assert row['axes']==list(face) and row['panel']==list(owner)
            expected=Counter(tuple(w[study.refs.index(a)] for a in face) for w in worlds)
            assert row['cells']==[[list(k),n] for k,n in sorted(expected.items())]
            assert row['receipt']==digest_module.digest(study.pins[owner])
            assert prod(len(study.cut['domains'][a]) for a in face)<=opts['face_cap']
        x=dict(signal);sig=x.pop('id');assert sig==digest_module.digest((study.cut['cut'],x))
    assert sum(c['attempted'] for c in coverage)<=opts['budget']
    assert sum(c['nominated'] for c in coverage)==len(signals)
    assert all(c['attempted']==sum(c[k] for k in ('observed','missing_face','held_face_cap','nominated')) for c in coverage)
    assert study.calls==0


def court():
    comparisons=nom=0
    for seed in range(180):
        s,worlds=fixture(seed)
        for budget in (0,1,12,64,256):
            opts=dict(budget=budget,max_order=3+seed%3,face_cap=(4,16,81)[seed%3]);prior={}
            for _ in range(2):
                s.reset();a=s.run(pre,prior,**opts);counts=s.counts();s.reset();b=s.run(post,prior,**opts);newcounts=s.counts()
                assert a==b and counts[0]==newcounts[0] and counts[1]>=newcounts[1]
                check(b,s,worlds,opts);comparisons+=1;nom+=len(b[0]);prior=b[2]
    print(f'{comparisons} exact complete scan and cursor-resume comparisons; {nom} independently checked nominated signals')


def overlapping(epoch='old',*,short=False,revoked=False,n=7,nuisance=6):
    core=tuple('c'+str(i) for i in range(n));extra=tuple('u'+str(i) for i in range(nuisance));axes=core+extra
    panels=tuple(p+extra for p in combinations(core,2));domains={a:('0','1') for a in axes}
    worlds=tuple(product(('0','1'),repeat=len(axes)))
    return Study(axes,panels,domains,worlds,epoch=epoch,short=short,revoked=revoked),worlds


def adverse():
    opts=dict(budget=256,max_order=3,face_cap=16)
    for reason in ('short','revoked'):
        s,_=overlapping(**{reason:True},n=4,nuisance=2)
        for mod in (pre,post):
            try:s.run(mod,**opts)
            except Held:pass
            else:raise AssertionError('owner hold lost')
    s,_=overlapping(n=5,nuisance=2);a=s.run(post,**opts)
    # Same face occurs in independent signals; mutating one outgoing payload
    # must not mutate the other, or the next invocation.
    shared={}
    for sig in a[0]:
        for face in sig['observed_faces']:
            key=tuple(face['axes']),tuple(face['panel'])
            if key in shared:
                previous=shared[key];v=face['cells'][0][1];previous['cells'][0][1]=-123
                assert face['cells'][0][1]==v
                previous['cells'][0][1]=v
            else:shared[key]=face
    s.reset();assert a==s.run(post,**opts)
    t,_=overlapping('new',n=5,nuisance=2);b=t.run(post,**opts)
    assert a!=b and b==t.run(pre,**opts)
    assert t.run(post,a[2],**opts)==b # changed cut resets cursor IDs
    print('four denominator/revocation refusals; independent payloads; fresh cut and cursor isolation')


def bench():
    s,worlds=overlapping(n=10,nuisance=6);opts=dict(budget=256,max_order=3,face_cap=16)
    times=[[],[]];counts=[]
    for trial in range(3):
        for i,mod in enumerate((pre,post)):
            s.reset();start=perf_counter();r=s.run(mod,**opts);times[i].append(perf_counter()-start)
            if trial==0:counts.append(s.counts())
            if i==0:expected=r
            else:assert r==expected
    check(r,s,worlds,opts)
    print(f'whole higher-order scan: {sum(c["attempted"] for c in r[1])} inspected scopes, {len(r[0])} nominations, {len(s.panels)} retained panels; owner reads/projection scans {counts[0]} -> {counts[1]}; 3 trials median {median(times[0]):.6f} -> {median(times[1]):.6f}s')

if __name__=='__main__':court();adverse();bench()
