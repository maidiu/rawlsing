from dataclasses import dataclass, field, replace
from types import ModuleType, SimpleNamespace as N
from typing import Mapping
from pathlib import Path
from statistics import median
from time import perf_counter
from itertools import product
from random import Random
import sys, gc
P=Path(__file__).parent
class DiscoveryHold(ValueError):pass
class AccessHold(ValueError):pass

def mod(name,body=''):
    m=ModuleType(name);sys.modules[name]=m;m.__dict__.update(dataclass=dataclass,field=field,Mapping=Mapping,DiscoveryHold=DiscoveryHold,AccessHold=AccessHold)
    exec('from __future__ import annotations\n'+body,m.__dict__);return m
m=mod('C67_MATERIAL_DISCOVERY','''@dataclass(frozen=True)
class Recipe:
    practice: str
    resource: str
    uses: int
    yields: int
''');m._nat=lambda x:type(x) is int and x>=0
g=mod('C69_CONTROL_CONSTITUTION','''@dataclass(frozen=True)
class GateRule:
    coalitions: tuple[tuple[str, ...], ...]
''')
h=mod('C72_HISTORICAL_FORMATION','''@dataclass(frozen=True)
class State:
    recipes: tuple
    rules: tuple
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
''');t.fields=lambda *a,**kw:None
mod('mastra')
f=mod('mastra.field','''@dataclass(frozen=True)
class Activity:
    key: str
    at: int
    parties: tuple[str, ...]
    source: str
    uses: Mapping[str, int] = field(default_factory=dict)
    yields: Mapping[str, int] = field(default_factory=dict)
    requires: Mapping[str, int] = field(default_factory=dict)
    burdens: Mapping[str, int] = field(default_factory=dict)
    veto: tuple[str, ...] = ()
    # One controller can withhold this activity. A legally protected route
    # need have no veto, even if the same institution supplies it.
    admitted: bool | None = True
    admission_known_at: int = 0
    excludes: tuple[str, ...] = ()
''')
# Controlled Field constructor only; all C74 normalization, conjunction and
# composition is incumbent source. No solver or historical replay claimed.
class Field:
    def __init__(self,site,edition,as_of,stock,activities,committed=()):
        self.scope=(site,edition,as_of,'controlled-field');self.initial=dict(stock);self.rules={a.key:a for a in activities};self.obligations=tuple(committed);self.prefix=None
    def __eq__(self,other):return type(other) is Field and vars(self)==vars(other)
f.Field=Field
c107=mod('C107_JOINED_ACCESS');exec((P/'direct_admission.py').read_text(),c107.__dict__)
c89=mod('C89_JOINT_HISTORY_DISCOVERY')
c=mod('C74_INTERPENETRATION');exec((P/'owner.py').read_text(),c.__dict__)
# Use one class universe across both actual compose functions.
ns_pre=dict(c.__dict__);exec((P/'c74_pre.py').read_text(),ns_pre)
ns_post=dict(c.__dict__);exec((P/'c74_post.py').read_text(),ns_post)
foreign_events=[]
class Foreign:
    def __init__(self,value):self.value=value
    def __hash__(self):foreign_events.append(('hash',self.value));return hash(self.value)
    def __eq__(self,other):foreign_events.append(('eq',self.value));return self.value==(other.value if type(other) is Foreign else other)


def fixture(n,per_origin=4,scopes=2,seed=0,*,mode='native',shared=True,plural=True):
    rng=Random(seed);components=[];by_terminal={};domains=[];ad=[]
    for j in range(2):
        name=('work','care')[j];actor='person';gate='gate';activity='task';stock='water'
        material=N(premise=N(resources=(N(key=stock,unit='litre'),)))
        schedule=N(opportunities=(N(key=activity,parties=(actor,),veto=(actor,),burdens=((actor,1),)),))
        constitution=N(material=material,schedule=schedule,gates=(),filings=(),reforms=())
        terminal=t.LineageTerminalIntent(('family',name),constitution,'warrant') if plural else t.TerminalIntent(('formation',name),constitution,'warrant')
        identity=c.IdentityMap(name,((stock,'water'),),((activity,'shared' if shared else name),),((actor,'person'),),((actor,'person'),),'independent map')
        component=c.Component(terminal,identity);components.append(component);ad.extend((terminal,identity,component));fields=[];points=[]
        for k in range(scopes):
            a=f.Activity(activity,2,(actor,),name,uses={stock:1},yields={},requires={},burdens={actor:1},veto=(actor,),admitted=(True,None)[j],admission_known_at=0)
            local=Field(name,'local',1,{stock:10},(a,));local.scope=(name,'local',1,str(k));hist=[]
            for i in range(k,n,scopes):
                state=h.State((m.Recipe('task',stock,1,0),),((gate,g.GateRule(((str(i%7),),))),))
                # In the single-history fixture distinct state values make
                # the origin census unique even when the lineage is None.
                if not plural:state=replace(state,recipes=(m.Recipe('task',stock,i,0),))
                key=str(i)
                if mode=='foreign_domain' and j==0 and i==0:key=Foreign(key)
                lineage=((0,1,(('resources',(((key,),('after',)),)),)),) if plural else None
                points.append(c.OriginChoice(local.scope,lineage,state))
                hist.append(t.LineageOrigin(lineage,(state,)) if plural else state)
            fields.append((N(field=local),tuple(hist)))
        by_terminal[id(terminal)]=tuple(fields);domains.append(tuple(points))
    conjunctions=(c.SharedAuthority('shared',('work','care'),'both independent authorities'),) if shared else ()
    # Bounded sparse relation, each local origin appears with multiple
    # distinct partner origins. Reverse selected rows to detect order loss.
    rows=[]
    for i,a in enumerate(domains[0]):
        for k in range(min(per_origin,n)):
            b=domains[1][(i*13+k)%n]
            if mode=='copies':
                a=replace(a,terminal_state=replace(a.terminal_state));b=replace(b,terminal_state=replace(b.terminal_state))
            rows.append(c.JointOrigin((a,b)))
    rng.shuffle(rows)
    if mode=='foreign_row' and plural:
        q=rows[0].choices[0];v=q.lineage[0][2][0][1][0][0][0]
        lineage=((0,1,(('resources',(((Foreign(v),),('after',)),)),)),)
        rows[0]=c.JointOrigin((replace(q,lineage=lineage),rows[0].choices[1]))
    rel=c.HistoricalCompatibility(tuple(rows),'independent exact historical relation')
    root=c.JoinIntent('joined','edition',1,tuple(components),None,'join',conjunctions,rel);ad.extend((*conjunctions,rel,root))
    return root,tuple(ad),by_terminal


def alter(fixture,kind):
    root,ad,fs=fixture;relation=root.historical_compatibility;rows=relation.rows
    if kind=='duplicate':rel=replace(relation,rows=(*rows,rows[0]))
    elif kind=='missing_origin':
        q=replace(rows[0].choices[0],scope=('wrong','local',1,'0'));rel=replace(relation,rows=(c.JointOrigin((q,rows[0].choices[1])),*rows[1:]))
    elif kind=='wrong_state':
        q=rows[0].choices[0];q=replace(q,terminal_state=replace(q.terminal_state,recipes=(m.Recipe('task','water',999,0),)));rel=replace(relation,rows=(c.JointOrigin((q,rows[0].choices[1])),*rows[1:]))
    elif kind=='wrong_length':rel=replace(relation,rows=(c.JointOrigin((rows[0].choices[0],)),*rows[1:]))
    elif kind=='wrong_type':rel=replace(relation,rows=(('foreign row',),*rows[1:]))
    elif kind=='empty':rel=replace(relation,rows=())
    elif kind=='list_rows':rel=replace(relation,rows=list(rows))
    elif kind=='derived':rel=replace(relation,derivation='receipt')
    elif kind=='unadmitted':return root,tuple(x for x in ad if x is not relation),fs
    elif kind=='no_relation':rel=None
    elif kind=='projection':
        root=replace(root,compatibility=(tuple(q.scope for q in rows[0].choices),));return root,(*ad,root),fs
    else:raise AssertionError(kind)
    root=replace(root,historical_compatibility=rel);return root,(*ad,rel,root),fs


def run(ver,fx,**limits):
    root,ad,fs=fx;counts={'fields':[],'normalization':0,'verify':0,'deps':0,'index':False};foreign_events.clear()
    def fields(terminal,*,admitted,**kw):
        counts['fields'].append(kw)
        if terminal not in admitted:raise DiscoveryHold('unadmitted controlled terminal')
        return fs[id(terminal)]
    def verify(relation,components,domains,*,admitted):
        counts['verify']+=1
        if relation.derivation not in admitted:raise DiscoveryHold('controlled derivation revoked')
    def deps(relation):counts['deps']+=1;return (relation,) if relation.derivation is None else (relation,relation.derivation)
    c89.verify=verify;c89.relation_dependencies=deps
    def norm(*args):counts['normalization']+=1;return c._normalized(*args)
    ns=ns_pre if ver=='pre' else ns_post;ns['fields']=fields;ns['_normalized']=norm
    if ver=='post':
        original=ns['_original_index']
        def index(domains,rows):
            out=original(domains,rows);counts['index']=out is not domains;return out
        ns['_origin_membership_domains']=index
    try:out=ns['compose'](root,admitted=ad,**limits)
    except DiscoveryHold as e:out=('held',str(e))
    except TypeError as e:out=('type_error',str(e))
    hits=counts.pop('index');return out,counts,tuple(foreign_events),hits
ns_post['_original_index']=ns_post['_origin_membership_domains']


def compare(fx,*,expected=None,index=None,**limits):
    a=run('pre',fx,**limits);b=run('post',fx,**limits)
    assert a[:3]==b[:3],(a[0],b[0]);
    if expected is not None:assert (b[0][0] if type(b[0]) is tuple else b[0].state)==expected
    if index is not None:assert b[3]==index,(index,b[3])
    return b


def court():
    n=0
    for seed in range(20):
        for mode in ('native','copies'):
            for scopes in (1,3):
                for shared in (True,False):
                    compare(fixture(64,3,scopes,seed,mode=mode,shared=shared),expected='COMPLETE_BOUNDED_INTERPENETRATION',index=scopes==1);n+=1
    for kind in ('duplicate','missing_origin','wrong_state','wrong_length','wrong_type','empty','list_rows','derived','unadmitted','no_relation','projection'):
        expected={'empty':'NO_COMPATIBLE_JOINT_CONSTITUTION','list_rows':'COMPLETE_BOUNDED_INTERPENETRATION'}.get(kind,'held')
        compare(alter(fixture(64,3,1),kind),expected=expected);n+=1
    fx=alter(fixture(64,3,1),'derived');compare((fx[0],(*fx[1],'receipt'),fx[2]),expected='COMPLETE_BOUNDED_INTERPENETRATION',index=True);n+=1
    for mode in ('foreign_row','foreign_domain'):
        result=compare(fixture(64,3,1,mode=mode),expected='COMPLETE_BOUNDED_INTERPENETRATION',index=False);assert result[2];n+=1
    for b in (1,2,3,4,8,9,10):
        compare(fixture(96,4,3),budget=b,expected='UNSEARCHED' if b<9 else 'COMPLETE_BOUNDED_INTERPENETRATION');n+=1
    for b in (1,63,191,192,193):
        compare(fixture(64,3,1),historical_budget=b,expected='UNSEARCHED' if b<192 else 'COMPLETE_BOUNDED_INTERPENETRATION',index=b>=192);n+=1
    compare(fixture(64,3,1,plural=False),expected='COMPLETE_BOUNDED_INTERPENETRATION',index=True);n+=1
    compare(fixture(8,3,1),expected='COMPLETE_BOUNDED_INTERPENETRATION',index=False);n+=1
    print(n,'complete C74 composition differential cases, exact fields/normalization/verification counters, ordered foreign effects, budgets and holds')
    for n,partners,scopes in ((64,8,1),(576,32,4)):
        fx=fixture(n,partners,scopes);a=compare(fx,index=True);rows=tuple(r for case in a[0].cases for r in case.origins)
        assert len(rows)==n*partners and set(rows)==set(fx[0].historical_compatibility.rows)
        # Each shared physical activity remains one actual joined activity,
        # and its unresolved permission is not converted to known consent.
        assert all(len(x.field.rules)==1 and x.field.rules['shared'].admitted is None for x in a[0].cases)
        times=[[],[]]
        for trial in range(4):
            for i in ((0,1) if trial%2==0 else (1,0)):
                gc.collect();start=perf_counter();out=run(('pre','post')[i],fx);times[i].append(perf_counter()-start);assert out[:3]==a[:3]
        print(n,'origins/component,',n*partners,'joint rows,',len(a[0].cases),'physical cases, balanced four trials',*[round(median(t),6) for t in times],'raw',times)
if __name__=='__main__':court()
