from pathlib import Path
from dataclasses import replace
from types import SimpleNamespace as N
from time import perf_counter
from statistics import median
import gc
import test_D118 as prev
P=Path(__file__).parent
d=prev.d;c=d.c;h=d.h;t=d.t;m=d.m
# Exact native data declarations; controlled historical discovery and material construction.
exec('''from __future__ import annotations
@dataclass(frozen=True)
class Lineage:
    before: tuple[str, ...]
    after: tuple[str, ...]
    warrant: str
@dataclass(frozen=True)
class Continuity:
    before: int
    after: int
    resources: tuple[Lineage, ...]
    accounts: tuple[Lineage, ...]
    practices: tuple[Lineage, ...]
    gates: tuple[Lineage, ...]
    controllers: tuple[Lineage, ...]
    warrant: str
@dataclass(frozen=True)
class HistoryIntent:
    site: str
    epochs: tuple[Epoch, ...]
    max_changes: int
    correspondence: str
    product_warrant: str
    continuities: tuple[Continuity, ...] = ()
@dataclass(frozen=True)
class Formation:
    intent: HistoryIntent
    discoveries: tuple
    states: tuple
    layers: tuple
    edges: tuple
    minimum_changes: int | None
    path_count: int | None
    state: str
    grade: str = 'BOUNDED_COMPATIBLE_HISTORIES__NOT_ACTUAL_DETERMINATION'
    identity_changes: tuple[TransitionShape, ...] = ()
''',h.__dict__)
l=d.mod('C86_LINEAGE_DISCOVERY','''KINDS=('resources','accounts','practices','gates','controllers')
@dataclass(frozen=True)
class Family:
    prepared: Prepared
    formations: tuple
    state: str
    grade: str='BOUNDED_LINEAGE_AND_HISTORY_SUPPORT__NO_ACTUAL_SELECTION'
def identity(h):
    """Structural lineage key, independent of a subsequent evidence receipt."""
    return tuple((c.before,c.after,tuple((k,tuple((g.before,g.after) for g in getattr(c,k))) for k in KINDS))
                 for c in h.continuities)
''')
# C89 actual precompiled evidence search, identical for both variants.
d.c89._search=prev.versions['post']['_actual_search'];d.c89.prepare=prev.versions['post']['prepare']
c90=d.mod('C90_JOINT_TRAJECTORIES');src=(P/'c90_pre.py').read_text();prefix,tail=src.split('def _formation(',1);exec(prefix,c90.__dict__)
versions={}
for v in ('pre','post'):
    ns=dict(c90.__dict__);exec('def _formation('+(P/f'c90_{v}.py').read_text().split('def _formation(',1)[1],ns);versions[v]=ns

def fixture(n,partners=4,*,multiple=False,foreign=False):
    root,_,_=d.fixture(n,2,1,plural=True);components=[];domains=[];ad=[]
    epochs=(N(tick=0,gates=()),N(tick=1,gates=()))
    for comp in root.components:
        formations=[];points=[]
        for i in range(n):
            key=d.Foreign(str(i)) if foreign and i==0 else str(i)
            continuity=h.Continuity(0,1,(h.Lineage((key,),('water',),'independent'),),(),(),(),(),'continuity')
            intent=h.HistoryIntent('site',epochs,1,'correspondence','product',(continuity,))
            a=h.State((m.Recipe('task','water',0,0),),());b=h.State((m.Recipe('task','water',i,0),),())
            layers=(((0,0),),((0,0),));edges=((((0,0),(0,0)),),)
            f=h.Formation(intent,(),((a,),(b,)),layers,edges,0,1,'COMPATIBLE_BOUNDED_FORMATIONS')
            formations.append(f);points.append(c.OriginChoice(('site','local',1,'x'),l.identity(intent),b))
        # Noncompatible same-identity dispositions are not matches.
        forms=(*formations,replace(formations[0],state='NO_BOUNDED_HISTORIES'))
        family=l.Family(N(search=N(epochs=epochs)),forms,'COMPLETE_BOUNDED_LINEAGE_SUPPORT')
        term=replace(comp.terminal,family=family);comp=replace(comp,terminal=term);components.append(comp);domains.append(tuple(points));ad.extend((term,comp.identities,comp))
    a=d.c89.Feature('work','gross-use',('task','water'),'feature');b=d.c89.Feature('care','gross-use',('task','water'),'feature')
    allowed=tuple((i,(i*13+j)%n) for i in range(n) for j in range(min(partners,n)))
    e=d.c89.Evidence('joint',(a,b),allowed,'receipt','independent relation');s=d.c89.Search(tuple(components),(e,),'search');ad.extend((a,b,e,s))
    domains=tuple(domains);p=d.c89._search(s,domains,admitted=tuple(ad),node_budget=10000000,row_budget=65536);ad.append(p)
    cuts=(c90.Cut((0,0),'aligned'),c90.Cut((1,1),'aligned'))
    a=c90.Feature('work','gross-use',('task','water'),'feature');b=c90.Feature('care','cumulative-changes',(),'feature')
    e=c90.Evidence('initial',0,(a,b),((0,0),),'receipt','warrant');es=[e];ad.extend((*cuts,a,b,e))
    if multiple:
        f=c90.Feature('care','transition-change',(),'feature');e=c90.Evidence('end',1,(a,f),tuple((i,0) for i in range(0,n,2)),'receipt','warrant');es.append(e);ad.extend((f,e))
    q=c90.Search(p,cuts,tuple(es),'warrant');ad.append(q)
    return q,domains,tuple(ad)

def run(ver,fx,nb=100000,eb=1000000):
    ns=versions[ver];q,domains,ad=fx;calls=[0];d.foreign_events.clear()
    def identity(x):calls[0]+=1;return l.identity(x)
    ns['identity']=identity
    try:result=ns['_search'](q,domains,admitted=ad,node_budget=nb,edge_budget=eb)
    except d.DiscoveryHold as e:result=('held',str(e))
    return result,calls[0],tuple(d.foreign_events)

def court():
    k=0
    for n in (3,15,16,17,24,40):
        for partners in (1,3):
            for multiple in (False,True):
                fx=fixture(n,partners,multiple=multiple)
                for nb,eb in ((100000,1000000),(1,1000),(20,1000),(1000,1),(1000,20)):
                    a,b=run('pre',fx,nb,eb),run('post',fx,nb,eb);assert a[0]==b[0] and a[2]==b[2];k+=1
                a,b=run('pre',fx),run('post',fx);assert a[0].visited_nodes==b[0].visited_nodes and a[0].visited_edges==b[0].visited_edges
                if n>=16:assert b[1]<a[1]
    # Native exact lookup, duplicate, missing, unqualified lineage, mutable family, foreign carrier.
    fx=fixture(20);q=fx[0];comp=q.terminal.search.components[0];point=fx[1][0][0];forms=comp.terminal.family.formations
    for mode in ('same','copy','duplicate','missing','foreign','list','single'):
        x,y=comp,point
        if mode=='copy':y=replace(point,lineage=tuple(list(point.lineage)))
        elif mode=='duplicate':x=replace(comp,terminal=replace(comp.terminal,family=replace(comp.terminal.family,formations=(*forms,forms[0]))))
        elif mode=='missing':y=replace(point,lineage=())
        elif mode=='foreign':
            v=point.lineage[0];groups=v[2][0][1];lineage=((v[0],v[1],((v[2][0][0],(((d.Foreign('0'),),groups[0][1]),)),*v[2][1:])),);y=replace(point,lineage=lineage)
        elif mode=='list':x=replace(comp,terminal=replace(comp.terminal,family=replace(comp.terminal.family,formations=list(forms))))
        elif mode=='single':x=replace(comp,terminal=t.TerminalIntent(forms[0],None,'warrant'));y=replace(point,lineage=None)
        outcomes=[]
        for ver in ('pre','post'):
            ns=versions[ver];ns['identity']=l.identity;read=ns['_formation'] if ver=='pre' else ns['_formation_reader']();d.foreign_events.clear()
            try:r=read(x,y)
            except d.DiscoveryHold as e:r=('held',str(e))
            outcomes.append((r,tuple(d.foreign_events)))
        assert outcomes[0]==outcomes[1],mode;k+=1
    fx=fixture(20,foreign=True);a,b=run('pre',fx),run('post',fx);assert a==b;k+=1
    print('PASS',k,'comparisons including exact logical budgets, duplicate/missing lineage, foreign and mutable fallbacks')

def bench():
    fx=fixture(160,6,multiple=True);a,b=run('pre',fx),run('post',fx);assert a[0]==b[0] and a[2]==b[2];print('paths',sum(g.path_count for g in a[0].graphs),'graphs',len(a[0].graphs),'nodes',a[0].visited_nodes,'edges',a[0].visited_edges,'identity calls',a[1],b[1]);times=[[],[]]
    for order in ((0,1),(1,0),(0,1)):
        for i in order:
            gc.collect();start=perf_counter();out=run(('pre','post')[i],fx);times[i].append(perf_counter()-start);assert out[0]==a[0]
    print('seconds',times,'medians',tuple(map(median,times)))
if __name__=='__main__':court();bench()
