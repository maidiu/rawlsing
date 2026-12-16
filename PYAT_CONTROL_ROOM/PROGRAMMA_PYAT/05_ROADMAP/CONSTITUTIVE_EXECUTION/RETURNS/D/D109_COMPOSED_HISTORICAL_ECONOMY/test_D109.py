"""Composed C86 -> C93 prepare/receive/verify -> C73 fields, with actual historical owners."""
from dataclasses import dataclass, replace
from types import SimpleNamespace as N
from pathlib import Path
from itertools import product, combinations
from statistics import median
from time import perf_counter
from random import Random
import gc
import test_D107 as d
from records_more import material as m, gate as g, history as h, lineage as l, terminal as t, role as r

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
    counts=d.load(version)
    if version=='pre':
        exec((P/'incumbent.py').read_text(),m.__dict__);l.digest=m.digest
        exec((P/'c86_pre.py').read_text(),l.__dict__)
    counts.update(family=0,opportunity=0,terminal=0,compose=0)
    def counted(fn,key):
        def call(*a,**kw):counts[key]+=1;return fn(*a,**kw)
        return call
    l.receive=counted(l.receive,'family')
    exec((P/'terminal.py').read_text(),h.__dict__);exec((P/'identity.py').read_text(),l.__dict__)
    r.__dict__.update(DiscoveryHold=d.DiscoveryHold,_nat=d._nat,digest=m.digest,replace=replace,product=product,combinations=combinations,Family=l.Family,Formation=h.Formation,source_dependencies=l.source_dependencies,candidate_dependencies=l.candidate_dependencies,receive_lineages=l.receive,discover_history=h.discover_history,LineageTerminalIntent=t.LineageTerminalIntent,TerminalIntent=t.TerminalIntent,Opportunity=m.Opportunity,Schedule=m.Schedule,Filing=g.Filing,GateBinding=g.GateBinding,FilingMenu=g.FilingMenu,Constitution=g.Constitution)
    exec((P/'c93_owner.py').read_text(),r.__dict__);exec((P/'role_rows.py').read_text(),r.__dict__);exec((P/f'c93_{version}.py').read_text(),r.__dict__);exec((P/'c93_receive.py').read_text(),r.__dict__)
    r.prepare=counted(r.prepare,'opportunity')
    def compose(c,*,admitted,**limits):
        counts['compose']+=1
        if c not in admitted:raise d.DiscoveryHold('unadmitted controlled constitution')
        # Actual C73 receives every candidate terminal material law. The
        # prospective Field solver itself is the one controlled boundary.
        cases=tuple(Case(rs,tuple((b.opportunity,rule) for b in c.gates),('field',i)) for i,(rs,rule) in enumerate(product(c.material.alternatives,c.gates[0].discovery.alternatives)))
        return N(state='COMPLETE_BOUNDED_PRODUCT_HYPOTHESIS',cases=cases)
    ns=dict(globals(),TerminalIntent=t.TerminalIntent,LineageTerminalIntent=t.LineageTerminalIntent,DiscoveryHold=d.DiscoveryHold,terminal_states=counted(h.terminal_states,'terminal'),compose=compose)
    exec((P/f'c73_{version}.py').read_text(),ns)
    return ns['fields'],counts


def source(f,seed,width,windows):
    rnd=Random(seed);m0,gs=f.formations[0].discoveries[-1];actors=gs[0].premise.actors
    filing=g.Filing('filing',actors,'independent channel',uses=(('r0',1),))
    templates=tuple(r.Template(k,'work',('worker','assistant'),(('worker','assistant'),) if seed%2 else (),('worker',),(('r0',1),),(('worker',1),('assistant',2)),'gate','office',(filing,),'template') for k in ('t','u'))
    ws=tuple(r.Window(t.key,4+i,3,seed%3==0,'window') for t in templates for i in range(windows))
    menus=tuple(r.RoleMenu(w.template,w.tick,role,tuple(r.Access('b'+str(j),rnd.choice((True,False,None)),'receipt','qualified') for j in range(width)),'inventory') for w in ws for role in ('worker','assistant'))
    cs=tuple(r.Constraint(w.template,w.tick,('worker','assistant'),tuple((a.bearer,b.bearer) for a,b in product(menus[2*i].candidates,menus[2*i+1].candidates) if rnd.randrange(3)),'relation') for i,w in enumerate(ws)) if seed%4==0 else ()
    collisions=(r.Collision('collision',(('t','worker'),('u','assistant')),'role conflict'),)
    return r.Search(f,'edition',tuple((v.key,10) for v in m0.premise.resources),templates,ws,menus,cs,collisions,'source')


def run(version,p,ad,seed,width,windows,*,budgets=None,drop=None,loaded=None):
    fields,counts=load(version) if loaded is None else loaded
    f=l.receive(p,admitted=ad)
    assert f.state=='COMPATIBLE_LINEAGE_HISTORIES'
    s=source(f,seed,width,windows);ad=(*ad,*r._source_dependencies(s))
    prepared=r.prepare(s,admitted=ad,**(budgets or {}))
    if prepared.state!='COMPLETE_BOUNDED_SITUATED_OPPORTUNITIES':return (f,prepared),counts
    ad=(*ad,*r.dependencies(prepared));root=r.receive(prepared,admitted=ad,warrant='independent prospective root');ad=(*ad,root)
    if drop:
        obj={'formation':f.formations[0],'ledger':f.prepared.search.epochs[0].ledgers[0],'access':s.menus[0].candidates[0],'binding':root.constitution.gates[0]}[drop]
        ad=tuple(x for x in ad if x!=obj)
    try:out=fields(root,admitted=ad)
    except d.DiscoveryHold as e:out=('held',str(e))
    return (f,prepared,root,out),counts


def court():
    load('pre');n=0
    for seed in range(10):
        p,ad=d.fixture(2+seed%2,seed,wide=seed%3==0)
        for budgets in (None,{'node_budget':1},{'opportunity_budget':1},{'collision_budget':1}):
            a,ac=run('pre',p,ad,seed,2+seed%3,2,budgets=budgets);b,bc=run('post',p,ad,seed,2+seed%3,2,budgets=budgets)
            assert a==b,(seed,budgets);assert ac['family']==bc['family'] and ac['opportunity']==bc['opportunity'] and ac['compose']==bc['compose'];n+=1
    p,ad=d.fixture(3)
    for drop in ('formation','ledger','access','binding'):
        a,_=run('pre',p,ad,1,3,2,drop=drop);b,_=run('post',p,ad,1,3,2,drop=drop);assert a==b and a[-1][0]=='held';n+=1
    print(n,'complete composed positive/held/revoked comparisons; identical lineage, opportunity, constitution and terminal support')


def bench():
    for n,width,windows in ((2,3,2),(3,4,3)):
        load('pre');p,ad=d.fixture(n);expected,ac=run('pre',p,ad,2,width,windows);actual,bc=run('post',p,ad,2,width,windows);assert expected==actual
        assert len(expected)==4 and len(expected[-1])==1 and len(expected[-1][0][1])==len(p.candidates)
        times=[[],[]]
        # Includes actual lineage receiving, opportunity construction and
        # verification, field projection. Excludes independent source setup.
        for trial in range(4):
            for i in ((0,1) if trial%2==0 else (1,0)):
                loaded=load(('pre','post')[i]);gc.collect();start=perf_counter();out,c=run(('pre','post')[i],p,ad,2,width,windows,loaded=loaded);times[i].append(perf_counter()-start);assert out==expected;del out,c
        print('complete C86/C93/C73',len(p.candidates),'lineages',len(expected[1].assignments),'assignments',len(expected[-1]),'law cases; counters',ac,bc,'balanced four trials',*[round(median(t),6) for t in times],'raw',times)

if __name__=='__main__':court();bench()
