from dataclasses import dataclass, replace, asdict, is_dataclass
from hashlib import sha256
from json import dumps
from pathlib import Path
from types import ModuleType, SimpleNamespace as N
from statistics import median
from time import perf_counter
from itertools import product
import sys,gc

class DiscoveryHold(ValueError):pass
def _nat(x):return type(x) is int and x>=0
P=Path(__file__).parent
exec((P/'digest.py').read_text())
exec((P/'course_paths.py').read_text())

@dataclass(frozen=True)
class Stage:
    alternatives:tuple;first:int;last:int;warrant:str
@dataclass(frozen=True)
class Continuity:
    earlier:int;later:int;earlier_role:str;later_role:str;same:bool;warrant:str
@dataclass(frozen=True)
class Need:
    key:str;bearer:str;stages:tuple;continuity:tuple;warrant:str
@dataclass(frozen=True)
class Template:
    key:str;roles:tuple
@dataclass(frozen=True)
class Assignment:
    template:str;tick:int;roles:tuple
@dataclass(frozen=True)
class Opportunity:
    key:str
@dataclass(frozen=True)
class LocalSearch:
    templates:tuple
@dataclass(frozen=True)
class Terminal:
    search:LocalSearch;assignments:tuple;receipt:str
@dataclass(frozen=True)
class IdentityMap:
    component:str;activities:tuple;parties:tuple
@dataclass(frozen=True)
class Component:
    terminal:Terminal;identities:IdentityMap
@dataclass(frozen=True)
class JoinIntent:
    components:tuple;conjunctions:tuple;historical_compatibility:tuple
@dataclass(frozen=True)
class CourseSearch:
    root:JoinIntent;needs:tuple;warrant:str
@dataclass(frozen=True)
class Claim:
    key:str;bearer:str;alternatives:tuple;warrant:str
@dataclass(frozen=True)
class Courses:
    search:object;claims:tuple;absent:tuple;visited:int;node_budget:int;course_budget:int;state:str
    grade:str='DERIVED_BOUNDED_REPRODUCTIVE_COURSES__EXTERNAL_ADMISSION_REQUIRED'
@dataclass(frozen=True)
class Axis:
    name:str;ref:str;reading:str;states:tuple
@dataclass(frozen=True)
class Snapshot:
    axes:tuple
@dataclass(frozen=True)
class Event:
    axes:tuple;cells:tuple
@dataclass(frozen=True)
class Participation:
    activity:str;bearer:str;profile:Event;source:str
@dataclass(frozen=True)
class Condition:
    key:str;template:str;role:str;first:int;last:int;bearers:tuple|None;profile:object;axes:tuple;warrant:str;component:str|None=None
@dataclass(frozen=True)
class Search:
    courses:Courses;snapshot:Snapshot;conditions:tuple;minimum:int;offers:tuple;withdrawals:tuple;warrant:str
@dataclass(frozen=True)
class Prepared:
    search:Search;links:tuple;link_budget:int;state:str;grade:str='DERIVED_SITUATED_PROFILE_CORRESPONDENCE__EXTERNAL_ADMISSION_REQUIRED'
@dataclass(frozen=True)
class ParticipationIntent:
    joined:object;snapshot:object;claims:tuple;links:tuple;minimum:int;offers:tuple;withdrawals:tuple;warrant:str;derivation:object=None

class Study:
    def __init__(self,snapshot,change=None):self.snapshot=snapshot;self.change=change;self.calls=0
    def _roles(self,axes):
        self.calls+=1
        if self.change=='snapshot':self.snapshot=Snapshot(())
        if self.change=='admission':self.ad[:]=[x for x in self.ad if x!=self.drop]


def module(name,**kw):
    m=ModuleType(name);m.__dict__.update(kw);sys.modules[name]=m;return m

def setup(version,fields=1,change=None):
    counts={'roots':0,'limits':[]};owner={}
    module('mastra.families',Event=Event);module('mastra.participation',Participation=Participation)
    module('C74_INTERPENETRATION',JoinIntent=JoinIntent)
    def _root_fields(root,admitted,limits):
        counts['roots']+=1;counts['limits'].append(limits)
        if any(x not in admitted for x in (root,*root.conjunctions,*root.historical_compatibility,*(z for c in root.components for z in (c,c.identities,c.terminal,c.terminal.receipt)))):raise DiscoveryHold('missing live root admission')
        rules={}
        for c in root.components:
            for a,o in c.terminal.assignments:
                key=dict(c.identities.activities)[o.key];parties=tuple(dict(c.identities.parties)[v] for _,v in a.roles)
                rules[key]=N(at=a.tick,parties=parties)
        if change=='field':rules.pop(next(iter(rules)))
        return tuple((N(rules=dict(rules)),(),(),()) for _ in range(fields)),set()
    def source_deps(s):return owner['c99'].source_dependencies(s)
    c94=module('C94_SITUATED_REPRODUCTION',Prepared=Courses,DiscoveryHold=DiscoveryHold,dependencies=lambda p:(p,*source_deps(p.search),*p.claims),prepare=lambda *a,**k:owner['c99'].prepare(*a,**k))
    exec((P/f'c94_{version}.py').read_text(),c94.__dict__)
    c99=module('C99_INTERINSTITUTIONAL_REPRODUCTION',Search=CourseSearch,Stage=Stage,Need=Need,Continuity=Continuity,Prepared=Courses,Claim=Claim,JoinIntent=JoinIntent,DiscoveryHold=DiscoveryHold,_nat=_nat,digest=digest,_course_paths=_course_paths,relation_dependencies=lambda x:x,_terminal_dependencies=lambda t:(t,t.receipt),basis=lambda x:x,_root_fields=_root_fields)
    owner['c99']=c99
    exec((P/'c99_owner.py').read_text(),c99.__dict__);exec((P/f'c99_{version}.py').read_text(),c99.__dict__)
    c97=module('C97_SITUATED_PARTICIPATION',Search=Search,Prepared=Prepared,Courses=Courses,Snapshot=Snapshot,Condition=Condition,ParticipationIntent=ParticipationIntent,DiscoveryHold=DiscoveryHold,_nat=_nat,capture=lambda s:s.snapshot,verify_courses=c94.verify,course_dependencies=c94.dependencies,basis=lambda x:x)
    exec((P/f'c97_{version}.py').read_text(),c97.__dict__);exec((P/'c97_owner.py').read_text(),c97.__dict__)
    return c94,c99,c97,counts


def fixture(width,stages=2,absent=False):
    components=[];deps=[];stage=[];conditions=[]
    axis=Axis('Y','ref','meaning',('0','1'));snap=Snapshot((axis,));ev=Event(('Y',),(('1',),))
    for j in range(stages):
        name='c'+str(j);t=Template('work',('worker',));assignments=tuple((Assignment('work',j+1,(('worker','worker'),)),Opportunity(f'{name}:{i}')) for i in range(width));terminal=Terminal(LocalSearch((t,)),assignments,'receipt:'+name)
        identities=IdentityMap(name,tuple((o.key,o.key) for a,o in assignments),(('worker','worker'),));c=Component(terminal,identities);components.append(c);deps.extend((c,identities,terminal,terminal.receipt))
        stage.append(Stage(((name,'work','worker'),),j+1,j+1,'need'))
        conditions.append(Condition(name,'work','worker',j+1,j+1,('worker',),ev,((axis.name,axis.ref,axis.reading),),'profile',name))
    continuity=tuple(Continuity(i,i+1,'worker','worker',True,'same bearer') for i in range(stages-1));need=Need('need','absent' if absent else 'worker',tuple(stage),continuity,'need')
    root=JoinIntent(tuple(components),('conjunction',),('history',));q=CourseSearch(root,(need,),'courses')
    ad=(*deps,root,*root.conjunctions,*root.historical_compatibility,*stage,*continuity,need,q)
    return q,ad,snap,tuple(conditions)


def prepare_fixture(version,width,stages=2,fields=1,absent=False):
    c94,c99,c97,counts=setup(version,fields);q,ad,snap,conditions=fixture(width,stages,absent)
    courses=c99.prepare(q,admitted=ad);assert courses.state=='COMPLETE_BOUNDED_REPRODUCTIVE_COURSES'
    ad=(*ad,*c94.dependencies(courses),snap,*conditions);s=Search(courses,snap,conditions,1,(('Y',),),((),),'profile');ad=(*ad,s)
    counts['roots']=0;counts['limits'].clear()
    return c94,c99,c97,counts,s,ad,Study(snap)


def execute(version,width,stages,fields,cap,*,mutable=False,change=None):
    c94,c99,c97,counts,s,ad,study=prepare_fixture(version,width,stages,fields)
    if change=='root':ad=tuple(x for x in ad if x!='history')
    if change=='field':
        def fail(*a,**k):raise DiscoveryHold('situated role differs from joined physical identity')
        c99._root_fields=fail
    if change=='profile':
        c=replace(s.conditions[0],axes=(('Y','bad','meaning'),));s=replace(s,conditions=(c,*s.conditions[1:]));ad=(*ad,c,s)
    if change=='course':
        p=replace(s.courses,visited=s.courses.visited+1);s=replace(s,courses=p);ad=(*ad,p,s)
    if mutable:ad=list(ad)
    if change=='admission':study.ad=ad;study.drop='history';study.change='admission'
    if change=='snapshot':study.change='snapshot'
    try:
        p=c97.prepare(study,s,admitted=ad,link_budget=cap,history_limits={'budget':100},lineage_limits={'budget':200})
        if p.state!='COMPLETE_BOUNDED_SITUATED_PROFILE_CORRESPONDENCE':return p,counts,study.calls
        full=(*ad,*c97.dependencies(p)) if not mutable else [*ad,*c97.dependencies(p)]
        i=c97.receive(study,p,admitted=full,warrant='independent',history_limits={'budget':100},lineage_limits={'budget':200})
        c97.verify(study,i,admitted=full,history_limits={'budget':100},lineage_limits={'budget':200})
        return (p,i),counts,study.calls
    except DiscoveryHold as e:return ('held',str(e)),counts,study.calls


def court():
    n=0
    for width in range(1,7):
        for stages in (2,3):
            for fields in (1,3,7):
                for cap in (1,width*stages-1,width*stages,width*stages+1):
                    a,ac,aa=execute('pre',width,stages,fields,cap);b,bc,bb=execute('post',width,stages,fields,cap)
                    assert a==b and aa==bb
                    assert ac['roots']==bc['roots']*2
                    assert ac['limits']==[x for v in bc['limits'] for x in (v,v)]
                    n+=1
    print(n,'complete prepare/receive/verify and link-budget comparisons; exact limits and scientific role calls; half root reconstructions')
    for change in ('root','field','profile','course','snapshot','admission'):
        a,ac,aa=execute('pre',3,2,2,100,mutable=change=='admission',change=change);b,bc,bb=execute('post',3,2,2,100,mutable=change=='admission',change=change)
        assert a==b and a[0]=='held' and aa==bb,(change,a,b)
    a,ac,aa=execute('pre',3,2,2,100,mutable=True);b,bc,bb=execute('post',3,2,2,100,mutable=True);assert a==b and ac==bc and aa==bb
    for version in ('pre','post'):
        c94,c99,c97,counts,s,ad,study=prepare_fixture(version,3,absent=True)
        try:c97.prepare(study,s,admitted=ad)
        except DiscoveryHold as e:assert str(e).startswith('absent bounded courses')
        else:raise AssertionError('absent claim promoted')
        c94,c99,c97,counts,s,ad,study=prepare_fixture(version,3)
        assert c99.prepare(s.courses.search,admitted=ad,node_budget=1).state=='UNSEARCHED'
    print('six changed-root/field/profile/course/snapshot/admission refusals, mutable admission cold parity, absent claim and course budget controls')


def bench():
    times=[[],[]];expected=None
    for trial in range(6):
        for i in ((0,1) if trial%2==0 else (1,0)):
            c94,c99,c97,counts,s,ad,study=prepare_fixture(('pre','post')[i],12,2,96)
            gc.collect();start=perf_counter()
            p=c97.prepare(study,s,admitted=ad,link_budget=1000)
            full=(*ad,*c97.dependencies(p));intent=c97.receive(study,p,admitted=full,warrant='independent')
            c97.verify(study,intent,admitted=full);times[i].append(perf_counter()-start)
            out=(p,intent)
            if expected is None:expected=out
            else:assert out==expected
            assert counts['roots']==(6,3)[i]
    print('generated prepare/receive/verify, 24 activities, 96 field cases per reconstruction, root calls 6 -> 3; six balanced trials medians',*[round(median(t),6) for t in times], 'raw',times)
if __name__=='__main__':court();bench()
