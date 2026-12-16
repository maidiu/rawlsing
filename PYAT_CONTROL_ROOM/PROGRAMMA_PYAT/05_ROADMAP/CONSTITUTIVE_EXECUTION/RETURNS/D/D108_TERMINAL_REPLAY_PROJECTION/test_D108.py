"""Complete C73.fields, actual C86/D107 history replay; controlled constitution Field owner."""
from dataclasses import dataclass, replace
from types import SimpleNamespace as N
from pathlib import Path
from itertools import product
from statistics import median
from time import perf_counter
import gc
import test_D107 as d
from records_more import material as m, gate as g, history as h, lineage as l, terminal as t

P=Path(__file__).parent
@dataclass(frozen=True)
class LineageOrigin:
    lineage:tuple
    terminal_states:tuple
@dataclass(frozen=True)
class Case:
    recipes:tuple
    rules:tuple
    field:tuple


def load(version):
    counts=d.load('post');counts['terminal']=0;counts['compose']=0
    exec((P/'terminal.py').read_text(),h.__dict__);exec((P/'identity.py').read_text(),l.__dict__)
    def terminal_states(*args,**kwargs):counts['terminal']+=1;return h.terminal_states(*args,**kwargs)
    def compose(c,*,admitted,**limits):
        counts['compose']+=1
        if c not in admitted:raise d.DiscoveryHold('unadmitted controlled constitution')
        cases=tuple(Case(rs,tuple((b.opportunity,r) for b,r in zip(c.gates,rr)),('field',i)) for i,(rs,rr) in enumerate(product(c.material.alternatives,product(*(b.discovery.alternatives for b in c.gates)))))
        return N(state='COMPLETE_BOUNDED_PRODUCT_HYPOTHESIS',cases=cases)
    ns=dict(globals(),TerminalIntent=t.TerminalIntent,LineageTerminalIntent=t.LineageTerminalIntent,DiscoveryHold=d.DiscoveryHold,terminal_states=terminal_states,compose=compose)
    exec((P/f'c73_{version}.py').read_text(),ns)
    return ns['fields'],counts


def fixture(n,seed=0,wide=False,changed=False,identity_copy=False):
    d.load('post');p,ad=d.fixture(n,seed,wide=wide,changed=changed)
    f=l.receive(p,admitted=ad)
    if identity_copy:
        f=replace(f,formations=tuple(replace(x,intent=replace(x.intent)) for x in f.formations))
    m0,gs=f.formations[0].discoveries[-1]
    schedule=m.Schedule(m0.premise,'prospective',tuple((r.key,10) for r in m0.premise.resources),(), 'schedule')
    gates=tuple(g.GateBinding(x,'opportunity'+str(i),3,'office','binding') for i,x in enumerate(gs))
    c=g.Constitution(m0,schedule,gates,'independent constitution')
    i=t.LineageTerminalIntent(f,c,'prospective intent')
    return i,(*ad,f,*f.formations,c,i)


def run(version,i,ad,**limits):
    fn,counts=load(version)
    try:return fn(i,admitted=ad,**limits),counts
    except d.DiscoveryHold as e:return ('held',str(e)),counts


def court():
    total=0
    for seed in range(12):
        i,ad=fixture(2+seed%2,seed,wide=seed%4==0,changed=seed%3==0)
        for limits in ({},{'history_limits':{'state_budget':1}},{'history_limits':{'edge_budget':1}},{'lineage_limits':{'group_budget':1}}):
            a,ac=run('pre',i,ad,**limits);b,bc=run('post',i,ad,**limits);assert a==b and ac['compose']==bc['compose'];total+=1
    i,ad=fixture(3)
    a,ac=run('pre',i,list(ad));b,bc=run('post',i,list(ad));assert a==b and ac==bc
    i2,ad2=fixture(3,identity_copy=True);a,ac=run('pre',i2,ad2);b,bc=run('post',i2,ad2);assert a==b and ac==bc and ac['terminal']==len(i2.family.formations)
    # Independently admitted formation and underlying source remain required.
    for drop in (i,i.family,i.family.formations[-1],i.family.prepared.search.epochs[0].ledgers[0],i.constitution):
        sub=tuple(x for x in ad if x!=drop);a,_=run('pre',i,sub);b,_=run('post',i,sub);assert a==b and a[0]=='held';total+=1
    # Equal-looking foreign result is not a licence to skip the cold read.
    class Text(str):pass
    f=i.family;z=f.formations[0];altered=replace(z,grade=Text(z.grade));f=replace(f,formations=(altered,*f.formations[1:]));j=replace(i,family=f);ad3=(*ad,f,altered,j)
    a,ac=run('pre',j,ad3);b,bc=run('post',j,ad3);assert a==b and bc['terminal']==1
    # Direct single formation path remains untouched.
    j=t.TerminalIntent(i.family.formations[0],i.constitution,'single');ad4=(*ad,j)
    a,ac=run('pre',j,ad4);b,bc=run('post',j,ad4);assert a==b and ac==bc and ac['terminal']==1
    print(total,'complete C73 fields/limit/refusal comparisons; list/equal-but-distinct/foreign/single cold controls')


def bench():
    for n in (2,4):
        i,ad=fixture(n);a,ac=run('pre',i,ad);b,bc=run('post',i,ad);assert a==b
        assert ac['terminal']==len(i.family.formations) and bc['terminal']==0
        assert sum(len(origins) for _,origins in a)==len(i.family.formations)
        # Retain exact admitted terminal state objects, not the replayed copies.
        orig={l.identity(x.intent):x.states[-1][0] for x in i.family.formations}
        assert all(s is orig[o.lineage] for _,os in b for o in os for s in o.terminal_states)
        times=[[],[]]
        for trial in range(4):
            for k in ((0,1) if trial%2==0 else (1,0)):
                fn,_=load(('pre','post')[k]);gc.collect();start=perf_counter();out=fn(i,admitted=ad);times[k].append(perf_counter()-start);assert out==a;del out
        print('C73 complete fields',len(i.family.formations),'lineages',len(a),'law cases; counters',ac,bc,'balanced four trials',*[round(median(v),6) for v in times],'raw',times)

if __name__=='__main__':court();bench()
