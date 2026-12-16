"""Exact C94/C99 full prepare differential with controlled owner boundaries."""
from dataclasses import dataclass
from itertools import product
from types import ModuleType, SimpleNamespace as N
import sys, importlib.util, hashlib, random, time, statistics

class DiscoveryHold(RuntimeError): pass
@dataclass(frozen=True)
class Claim:
    key: str
    bearer: str
    alternatives: tuple
    warrant: str
@dataclass(frozen=True)
class TerminalIntent:
    derivation: object
class LineageTerminalIntent: pass
@dataclass(frozen=True)
class JoinIntent:
    components: tuple
    conjunctions: tuple=()
    historical_compatibility: object=None

def module(name, **values):
    m=ModuleType(name);m.__dict__.update(values);sys.modules[name]=m

def load(name, path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m

def digest(x):return hashlib.sha256(repr(x).encode()).hexdigest()
module('C67_MATERIAL_DISCOVERY',DiscoveryHold=DiscoveryHold,_nat=lambda x:type(x) is int and x>=0,digest=digest)
module('C73_RELATIONAL_POSITIONS',Claim=Claim,TerminalIntent=TerminalIntent,LineageTerminalIntent=LineageTerminalIntent,PositionIntent=N)
module('C93_SITUATED_OPPORTUNITIES',dependencies=lambda x:(),verify=lambda *a,**k:None,basis=lambda root:root.derivation)
module('C74_INTERPENETRATION',JoinIntent=JoinIntent)
module('C70_CONSTITUTIVE_RECIPIENT',_root_fields=lambda *a,**k:None,_terminal_dependencies=lambda x:())
module('C89_JOINT_HISTORY_DISCOVERY',relation_dependencies=lambda x:())
a=load('C94_SITUATED_REPRODUCTION','C94_pre.py');b=load('C99_INTERINSTITUTIONAL_REPRODUCTION','C99_pre.py')
c=load('C94_SITUATED_REPRODUCTION','C94_post.py');d=load('C99_INTERINSTITUTIONAL_REPRODUCTION','C99_post.py')

def baseline(menus,continuity,visited,total,node_budget,course_budget):
    paths=[];seen=set()
    for chosen in product(*menus):
        if visited>=node_budget:return (),visited,total,True
        visited+=1
        if any(a[0]>=b[0] for a,b in zip(chosen,chosen[1:])):continue
        if any((dict(chosen[x.earlier][1])[x.earlier_role]==dict(chosen[x.later][1])[x.later_role])!=x.same for x in continuity):continue
        path=tuple(a[2] for a in chosen)
        if path in seen:continue
        if total>=course_budget:return (),visited,total,True
        seen.add(path);paths.append(path);total+=1
    return tuple(paths),visited,total,False

def cases():
    n=0
    for seed in range(600):
        rng=random.Random(seed);stages=seed%6
        menus=tuple(tuple((rng.randrange(6), (('r',rng.randrange(3)),('q',rng.randrange(3))),rng.randrange(8)) for _ in range(rng.randrange(5))) for _ in range(stages))
        continuity=tuple(c.Continuity(i,j,'r','q',bool(rng.randrange(2)),'w') for i in range(stages) for j in range(i+1,stages) if rng.randrange(3)==0)
        for node_budget in (1,4,10,64,4096):
            for course_budget in (1,3,100):
                start=rng.randrange(node_budget+1);total=rng.randrange(course_budget+1)
                args=(menus,continuity,start,total,node_budget,course_budget)
                assert baseline(*args)==c._course_paths(*args),(seed,args,baseline(*args),c._course_paths(*args));n+=1
    print(f'{n} differential chronology/continuity/order/budget comparisons')

def result(x):return x.claims,x.absent,x.visited,x.node_budget,x.course_budget,x.state,x.grade

def full(mod,other,joined,seed):
    rng=random.Random(seed);templates=tuple(N(key=f't{i}',roles=('worker','other')) for i in range(3))
    raw=tuple((N(template=t.key,tick=rng.randrange(8),roles=(('worker','w'),('other',rng.choice(('x','y'))))),N(key=f'{t.key}:{j%4}')) for t in templates for j in range(seed%5))
    base=N(search=N(templates=templates),assignments=raw)
    if joined:
        root=JoinIntent(())
        inv=tuple(('site',x.template,x.tick,x.roles,y.key) for x,y in raw)
        for m in (mod,other):m.role_inventory=lambda *a,**k:({('site',t.key):t for t in templates},inv)
    else:root=TerminalIntent(base)
    def make(m):
        stage_count=1+seed%4;needs=[]
        for k in range(1+seed%3):
            stages=tuple(m.Stage(tuple((('site',t.key,'worker') if joined else (t.key,'worker')) for t in templates if (i+k+int(t.key[-1]))%3),i,i+4,'w') for i in range(stage_count))
            C=m.Continuity if hasattr(m,'Continuity') else a.Continuity
            cont=tuple(C(i,j,'other','other',bool((seed+i+j)%2),'w') for i in range(stage_count) for j in range(i+1,stage_count) if (i+j+seed)%3==0)
            needs.append(m.Need(str(k),'w',stages,cont,'w'))
        s=m.Search(root,tuple(needs),'w');ad=(s,root,*needs,*(x for n in needs for x in (*n.stages,*n.continuity)))
        return s,ad
    x,xad=make(mod);y,yad=make(other)
    for nb in (1,7,10000):
        for cb in (1,4,1000):
            assert result(mod.prepare(x,admitted=xad,node_budget=nb,course_budget=cb))==result(other.prepare(y,admitted=yad,node_budget=nb,course_budget=cb)),(joined,seed,nb,cb)
    for m,s,ad in ((mod,x,xad),(other,y,yad)):
        try:m.prepare(s,admitted=tuple(x for x in ad if x!=ad[-1]))
        except DiscoveryHold:pass
        else:raise AssertionError('revoked stage/continuity accepted')

def bench():
    # Early chronology contradiction eliminates all 800,000 products.
    menus=tuple(tuple((tick,(('r',j%3),),f'{i}:{j}') for j in range(size)) for i,(tick,size) in enumerate(((5,20),(4,20),(6,20),(7,100))))
    args=menus,(),0,0,800000,100
    times=[[],[]]
    for _ in range(3):
        for i,fn in enumerate((baseline,c._course_paths)):
            start=time.perf_counter();r=fn(*args);times[i].append(time.perf_counter()-start)
            assert r==((),800000,0,False),r
    print(f'800000 logical paths, no valid chronology: 3 trials median {statistics.median(times[0]):.6f} -> {statistics.median(times[1]):.6f}s')
    assert baseline(*args[:-2],799999,100)==c._course_paths(*args[:-2],799999,100)==((),799999,0,True)
    # 1,500 stages are handled without recursion.
    menus=tuple(((i,(('r','a'),),str(i)),) for i in range(1500))
    args=menus,(),0,0,1,1
    assert baseline(*args)==c._course_paths(*args)
    print('one-below logical cap held; 1500-stage iterative traversal parity')

if __name__=='__main__':
    cases()
    for seed in range(80):full(a,c,False,seed);full(b,d,True,seed)
    print('1440 full C94/C99 prepare differential comparisons; 320 revocation refusals; controlled material owner boundaries')
    bench()
