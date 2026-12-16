"""C93 exact role-prefix pruning and full prepare controlled-boundary test."""
from dataclasses import dataclass,replace
from itertools import product
from types import ModuleType,SimpleNamespace as N
import sys,importlib.util,hashlib,random,time,statistics

class DiscoveryHold(RuntimeError):pass
@dataclass(frozen=True)
class Opportunity:
    key:str
    practice:str
    tick:int
    parties:tuple
    veto:tuple
    source:str
    admitted:object
    excludes:tuple
    requires:tuple
    burdens:tuple
@dataclass(frozen=True)
class Schedule:
    premise:object
    edition:str
    stocks:tuple
    opportunities:tuple
    warrant:str
@dataclass(frozen=True)
class GateBinding:
    discovery:object
    opportunity:str
    tick:int
    office:str
    warrant:str
@dataclass(frozen=True)
class FilingMenu:
    binding:object
    filings:tuple
    warrant:str
@dataclass(frozen=True)
class Constitution:
    material:object
    schedule:object
    gates:tuple
    warrant:str
    filings:tuple
class Filing:pass
class Formation:pass
class Family:pass
class TerminalIntent:pass
class LineageTerminalIntent:pass

def module(name,**attrs):
    m=ModuleType(name);m.__dict__.update(attrs);sys.modules[name]=m

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m

def digest(x):return hashlib.sha256(repr(x).encode()).hexdigest()
module('C67_MATERIAL_DISCOVERY',DiscoveryHold=DiscoveryHold,_nat=lambda n:type(n) is int and n>=0,digest=digest,Opportunity=Opportunity,Schedule=Schedule)
module('C69_CONTROL_CONSTITUTION',Constitution=Constitution,GateBinding=GateBinding,Filing=Filing,FilingMenu=FilingMenu)
module('C72_HISTORICAL_FORMATION',Formation=Formation,discover_history=lambda *a,**k:None)
module('C86_LINEAGE_DISCOVERY',Family=Family,receive=lambda *a,**k:None,source_dependencies=lambda x:(),candidate_dependencies=lambda x:())
module('C73_RELATIONAL_POSITIONS',TerminalIntent=TerminalIntent,LineageTerminalIntent=LineageTerminalIntent)
a=load('C93_SITUATED_OPPORTUNITIES','C93_pre.py');b=load('C93_SITUATED_OPPORTUNITIES','C93_post.py')

def baseline(roles,menus,distinct,constraints,visited,budget):
    for chosen in product(*menus):
        if visited>=budget:
            yield None,visited,True;return
        visited+=1;values=dict(zip(roles,(a.bearer for a in chosen)))
        if any(values[x]==values[y] for x,y in distinct) or any(tuple(values[r] for r in c.roles) not in c.allowed for c in constraints):continue
        yield chosen,visited,False
    yield None,visited,False

def arguments(seed):
    rng=random.Random(seed);roles=tuple(f'r{i}' for i in range(seed%6));names=tuple('abcd')
    menus=tuple(tuple(N(bearer=k,available=rng.choice((False,True,None)),receipt='source') for k in rng.sample(names,rng.randrange(5))) for _ in roles)
    distinct=tuple((x,y) for i,x in enumerate(roles) for y in roles[i+1:] if rng.randrange(4)==0)
    constraints=[]
    for _ in range(seed%4 if roles else 0):
        rs=tuple(rng.sample(roles,rng.randrange(1,len(roles)+1)))
        allowed=tuple(row for row in product(*(tuple(a.bearer for a in menus[roles.index(r)]) for r in rs)) if rng.randrange(3)==0)
        constraints.append(N(roles=rs,allowed=allowed))
    return roles,menus,distinct,tuple(constraints)

def helper_courts():
    n=0
    for seed in range(800):
        args=arguments(seed)
        for budget in (1,3,7,24,128,4096):
            for visited in (0,budget//2,budget):
                assert tuple(baseline(*args,visited,budget))==tuple(b._role_rows(*args,visited,budget)),(seed,visited,budget)
                n+=1
    # Noncanonical identities use the original path, including false/unknown evidence.
    args=((1,2),((N(bearer=1,available=False),),(N(bearer=2,available=None),)),((1,2),),())
    assert tuple(baseline(*args,0,1))==tuple(b._role_rows(*args,0,1))
    print(f'{n} exact ordered role-assignment/logical-cap comparisons; noncanonical fallback parity')

def search(m,seed):
    rng=random.Random(seed);n=1+seed%4;roles=tuple(f'r{i}' for i in range(n));history=N(source='historical')
    t=m.Template('p','work',roles,tuple((roles[i],roles[i+1]) for i in range(n-1) if rng.randrange(2)),roles[:1],(('cash',1),),tuple((r,1) for r in roles),'gate','office',(),'qualified')
    windows=tuple(m.Window('p',tick,tick-1,bool(rng.randrange(2)),'qualified') for tick in (2,3))
    menus=tuple(m.RoleMenu('p',w.tick,r,tuple(m.Access(k,rng.choice((None,True,False)),f'receipt-{k}','qualified') for k in rng.sample(tuple('abcd'),rng.randrange(5))),'qualified') for w in windows for r in roles)
    lookup={(v.tick,v.role):v.candidates for v in menus};constraints=[]
    for w in windows:
        for _ in range(seed%3):
            rs=tuple(rng.sample(roles,rng.randrange(1,n+1)))
            allowed=tuple(row for row in product(*(tuple(a.bearer for a in lookup[w.tick,r]) for r in rs)) if rng.randrange(3)==0)
            constraints.append(m.Constraint('p',w.tick,rs,allowed,'qualified'))
    collisions=(m.Collision('busy',tuple(('p',r) for r in roles),'qualified'),)
    s=m.Search(history,'edition',(('cash',1),),(t,),windows,menus,tuple(constraints),collisions,'qualified')
    # Historical owner boundary, not an actual formation.
    p=N(resources=(N(key='cash'),),domains=(N(practice='work'),),as_of=0,site='site',regime='regime')
    material=N(premise=p);gate=N(premise=N(gate='gate',actors=()))
    m._history_dependencies=lambda h:(h,)
    m._terminal=lambda *args:(material,(gate,))
    ad=m._source_dependencies(s)
    return s,ad

def comparable(p):return p.assignments,p.schedule,p.constitution,p.visited,p.collision_checks,p.node_budget,p.opportunity_budget,p.collision_budget,p.state,p.grade

def full_courts():
    n=0;revoked=0;states=set();access=set()
    for seed in range(160):
        s,ad=search(a,seed);t,bd=search(b,seed)
        for nb in (1,7,4096):
            for ob in (1,8,512):
                for cb in (1,100000):
                    x=a.prepare(s,admitted=ad,node_budget=nb,opportunity_budget=ob,collision_budget=cb)
                    y=b.prepare(t,admitted=bd,node_budget=nb,opportunity_budget=ob,collision_budget=cb)
                    # Assignment types differ between independently loaded modules;
                    # all field values, schedule and constitution must agree.
                    assert tuple((vars(q),v) for q,v in x.assignments)==tuple((vars(q),v) for q,v in y.assignments)
                    assert comparable(x)[1:]==comparable(y)[1:],(seed,nb,ob,cb)
                    states.add(x.state);access.update(o.admitted for _,o in x.assignments);n+=1
        for m,v,admitted in ((a,s,ad),(b,t,bd)):
            try:m.prepare(v,admitted=tuple(x for x in admitted if x!=v.menus[0]))
            except DiscoveryHold:revoked+=1
            else:raise AssertionError('revoked role menu accepted')
    assert {False,True,None}<=access
    assert {'UNSEARCHED','NO_BOUNDED_SITUATED_OPPORTUNITIES','COMPLETE_BOUNDED_SITUATED_OPPORTUNITIES'}<=states
    print(f'{n} full C93.prepare exact outputs and budgets; {revoked} revoked menus refused; all three access states retained')

def bench():
    roles=tuple(f'r{i}' for i in range(6));menus=tuple(tuple(N(bearer=f'b{j}') for j in range(10)) for _ in roles)
    # First role has no compatible prefix; all one million products rejected.
    args=roles,menus,(),(N(roles=roles[:2],allowed=()),),0,1000000
    times=[[],[]]
    for _ in range(3):
        for i,fn in enumerate((baseline,b._role_rows)):
            t=time.perf_counter();r=tuple(fn(*args));times[i].append(time.perf_counter()-t)
            assert r==((None,1000000,False),)
    print(f'1000000 logical assignments, empty qualified relation, 3 trials median {statistics.median(times[0]):.6f} -> {statistics.median(times[1]):.6f}s')
    assert tuple(baseline(*args[:-1],999999))==tuple(b._role_rows(*args[:-1],999999))==((None,999999,True),)
    print('one-below original cap held')

if __name__=='__main__':helper_courts();full_courts();bench()
