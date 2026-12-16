from dataclasses import dataclass, is_dataclass, replace
from types import ModuleType, SimpleNamespace
from pathlib import Path
from statistics import median
from time import perf_counter
from random import Random
import sys,gc
P=Path(__file__).parent
class DiscoveryHold(ValueError):pass

def mod(name,body):
    m=ModuleType(name);sys.modules[name]=m;m.__dict__.update(dataclass=dataclass,is_dataclass=is_dataclass)
    exec('from __future__ import annotations\n'+body,m.__dict__);return m
m=mod('C67_MATERIAL_DISCOVERY','''@dataclass(frozen=True)
class Recipe:
    practice: str
    resource: str
    uses: int
    yields: int
''')
for file in ('immutable.py','admission.py'):exec((P/file).read_text(),m.__dict__)
g=mod('C69_CONTROL_CONSTITUTION','''@dataclass(frozen=True)
class GateRule:
    coalitions: tuple[tuple[str, ...], ...]
@dataclass(frozen=True)
class GatePremise:
    site: str
    regime: str
    gate: str
    as_of: int
    actors: tuple[str, ...]
    warrant: str
@dataclass(frozen=True)
class GateDiscovery:
    premise: GatePremise
    decisions: tuple[Decision, ...]
    alternatives: tuple[GateRule, ...]
    forced_yes: tuple[tuple[str, ...], ...]
    forced_no: tuple[tuple[str, ...], ...]
    state: str
    visited: int
@dataclass(frozen=True)
class GateBinding:
    discovery: GateDiscovery
    opportunity: str
    grant_tick: int
    office: str
    warrant: str
@dataclass(frozen=True)
class Constitution:
    material: Discovery
    schedule: Schedule
    gates: tuple[GateBinding, ...]
    warrant: str
    filings: tuple[FilingMenu, ...] = ()
    reforms: tuple = ()
''')
h=mod('C72_HISTORICAL_FORMATION','''@dataclass(frozen=True)
class HistoryIntent:
    site: str
    epochs: tuple[Epoch, ...]
    max_changes: int
    correspondence: str
    product_warrant: str
    continuities: tuple[Continuity, ...] = ()
@dataclass(frozen=True)
class State:
    recipes: tuple
    rules: tuple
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
''')
t=mod('C73_RELATIONAL_POSITIONS','''@dataclass(frozen=True)
class TerminalIntent:
    formation: object
    constitution: object
    warrant: str
    derivation: object | None = None
@dataclass(frozen=True)
class LineageTerminalIntent:
    family: object
    constitution: object
    warrant: str
    derivation: object | None = None
@dataclass(frozen=True)
class LineageOrigin:
    lineage: tuple
    terminal_states: tuple
''')
l=mod('C86_LINEAGE_DISCOVERY','''@dataclass(frozen=True)
class Prepared:
    search: Search
    candidates: tuple[HistoryIntent, ...]
    visited_groups: int
    visited_nodes: int
    state: str
    grade: str='DERIVED_LINEAGE_HYPOTHESES__EXTERNAL_ADMISSION_REQUIRED'
@dataclass(frozen=True)
class Family:
    prepared: Prepared
    formations: tuple
    state: str
    grade: str='BOUNDED_LINEAGE_AND_HISTORY_SUPPORT__NO_ACTUAL_SELECTION'
''')
s=mod('C93_SITUATED_OPPORTUNITIES','''@dataclass(frozen=True)
class Prepared:
    search: Search
    assignments: tuple[tuple[Assignment,Opportunity], ...]
    schedule: Schedule | None
    constitution: Constitution | None
    visited: int
    collision_checks: int
    node_budget: int
    opportunity_budget: int
    collision_budget: int
    state: str
    grade: str = 'DERIVED_SITUATED_OPPORTUNITIES__EXTERNAL_ADMISSION_REQUIRED'
''')
exec((P/'qualify.py').read_text(),s.__dict__)
# Controlled unrelated carrier with the same class-strict generated equality ABI.
science=mod('C35_TARGET_FAMILY','''@dataclass(frozen=True)
class Snapshot:
    payload: object
''')
class Bomb:
    def __eq__(self,other):raise AssertionError('unrelated payload compared')
class Foreign:
    def __init__(self):self.calls=0
    def __eq__(self,other):self.calls+=1;return False

def fixture(n,seed=0,mode='identity'):
    rnd=Random(seed);rules=tuple(g.GateRule(((str(i),),)) for i in range(4));gp=g.GatePremise('site','regime','gate',1,('a',),'warrant');gd=g.GateDiscovery(gp,(),rules,(),(),'PLURAL',1)
    c=g.Constitution('material','schedule',(g.GateBinding(gd,'activity',2,'office','warrant'),),'warrant')
    states=tuple(h.State((m.Recipe('work','r',i,1),),(('gate',rule),)) for i in range(4) for rule in rules)
    forms=[]
    for i in range(n):
        intent=h.HistoryIntent('site',(),0,'corr','product',(str(i),))
        chosen=tuple(states[j] for j in sorted(rnd.sample(range(len(states)),1+i%4)))
        forms.append(h.Formation(intent,(('material',(gd,)),),(chosen,), (tuple((j,0) for j in range(len(chosen))),),(),0,len(chosen),'COMPATIBLE_BOUNDED_FORMATIONS'))
    f=l.Family(l.Prepared('search',tuple(x.intent for x in forms),1,1,'COMPLETE'),tuple(forms),'COMPATIBLE_LINEAGE_HISTORIES')
    p=s.Prepared('search',(),None,c,1,1,100,100,100,'COMPLETE_BOUNDED_SITUATED_OPPORTUNITIES')
    root=t.LineageTerminalIntent(f,c,'warrant',p)
    entries=tuple(replace(x) if mode=='copies' or (mode=='mixed' and i%2) else x for i,x in enumerate(forms))
    if mode=='missing':entries=entries[:-1]
    foreign=Foreign() if mode=='foreign' else None
    ad=(root,f,f.prepared,p,c,science.Snapshot(Bomb()),*entries)
    if foreign:ad=(foreign,*ad)
    if mode=='list':ad=list(ad)
    cases=tuple(h.State(x.recipes,(('activity',x.rules[0][1]),)) for x in states)
    return root,ad,cases,foreign

def execute(ver,fixture):
    root,ad,cases,foreign=fixture;counts={'verify':0,'receive':0,'compose':0,'cold_terminal':0,'qualified':False}
    if foreign:foreign.calls=0
    def verify(root,*,admitted,**kw):
        counts['verify']+=1;counts['qualified']=s._qualify_family_replay(root,admitted)
        return root.family if counts['qualified'] else None
    def receive(*a,**kw):counts['receive']+=1;return root.family
    def terminal(h0,*,admitted,**kw):
        counts['cold_terminal']+=1
        if h0 not in admitted:raise DiscoveryHold('independent historical formation admission required')
        return tuple(h0.states[-1][i] for i in sorted({i for i,_ in h0.layers[-1]}))
    def compose(*a,**kw):counts['compose']+=1;return SimpleNamespace(state='COMPLETE_BOUNDED_PRODUCT_HYPOTHESIS',cases=cases)
    s._verify_with_family=verify;s.dependencies=lambda p:(p,);l.receive=receive;l.identity=lambda intent:intent.continuities
    ns=dict(TerminalIntent=t.TerminalIntent,LineageTerminalIntent=t.LineageTerminalIntent,LineageOrigin=t.LineageOrigin,DiscoveryHold=DiscoveryHold,terminal_states=terminal,compose=compose,lineage_dependencies=lambda i:(i,i.family,i.family.prepared,*i.family.formations))
    exec((P/(ver+'.py')).read_text(),ns)
    try:result=ns['fields'](root,admitted=ad)
    except DiscoveryHold as e:result=('held',str(e))
    return result,counts,foreign.calls if foreign else 0

def court():
    n=0
    for seed in range(30):
        for mode in ('identity','copies','mixed','missing','foreign','list'):
            f=fixture(4+seed%12,seed,mode);a=execute('pre',f);b=execute('post',f);assert a==b,(mode,a,b)
            assert b[1]['qualified']==(mode not in ('foreign','list'))
            if mode=='missing':assert b[0][0]=='held'
            else:assert b[1]['compose']==1
            n+=1
    for size,modes in ((96,('identity','copies','mixed','missing','foreign','list')),(576,('copies','mixed'))):
        for mode in modes:
            f=fixture(size,42,mode);a=execute('pre',f);b=execute('post',f);assert a==b,(size,mode)
            assert b[1]['qualified']==(mode not in ('foreign','list'))
            if mode=='missing':assert b[0][0]=='held'
            else:assert b[1]['compose']==1
            n+=1
    print(n,'complete fields projection comparisons; identity/copy/mixed/missing/foreign/list, exact counters and foreign equality effects')
    f=fixture(576);a=execute('pre',f);b=execute('post',f);assert a==b
    ids={o.lineage for _,support in b[0] for o in support};assert len(ids)==576
    print('576 distinct lineages conserved across 16 law cases; exact output and reconstruction counters')
    for n in (36,576):
        f=fixture(n);expected=execute('pre',f);times=[[],[]]
        for trial in range(4):
            for i in ((0,1) if trial%2==0 else (1,0)):
                gc.collect();start=perf_counter();out=execute(('pre','post')[i],f);times[i].append(perf_counter()-start);assert out==expected
        print(n,'lineages, 16 laws, balanced four trials',*[round(median(t),6) for t in times], 'raw',times)
if __name__=='__main__':court()
