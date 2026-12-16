"""Actual C69 gate discovery and composition replay at controlled Field boundaries."""
from dataclasses import dataclass, field, replace
from itertools import product
from types import ModuleType, SimpleNamespace as N
import sys,importlib.util,hashlib,random,time,statistics

class DiscoveryHold(RuntimeError):pass
@dataclass(frozen=True)
class Activity:
    key:str
    at:int
    parties:tuple
    source:str
    uses:dict=field(default_factory=dict)
    yields:dict=field(default_factory=dict)
    requires:dict=field(default_factory=dict)
    burdens:dict=field(default_factory=dict)
    veto:tuple=()
    admitted:object=True
    admission_known_at:object=None
    excludes:tuple=()
class Field:
    def __init__(self,site,edition,as_of,initial,activities,committed=()):
        self.scope=(site,edition,as_of);self.initial=initial;self.rules={a.key:a for a in activities};self.obligations=committed
    def __eq__(self,other):return type(other) is Field and vars(self)==vars(other)

def digest(x):return hashlib.sha256(repr(x).encode()).hexdigest()
def module(name,**attrs):
    m=ModuleType(name);m.__dict__.update(attrs);sys.modules[name]=m

def load(path):
    spec=importlib.util.spec_from_file_location('C69_CONTROL_CONSTITUTION',path);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);return m
module('C67_MATERIAL_DISCOVERY',Discovery=object,Schedule=object,DiscoveryHold=DiscoveryHold,digest=digest,field_family=lambda *a,**k:(),_nat=lambda n:type(n) is int and n>=0)
module('mastra.field',Activity=Activity,Field=Field)
a=load('C69_pre.py');b=load('C69_post.py')

def semantic(g):return tuple(v.coalitions for v in g.alternatives),g.forced_yes,g.forced_no,g.state,g.visited

def oracle(p,ds):
    actors=p.actors;n=len(actors);N=1<<n;out=set()
    def mask(values):return sum(1<<actors.index(x) for x in values)
    for table in product((False,True),repeat=N):
        if any(table[i] and not table[j] for i in range(N) for j in range(N) if i&j==i):continue
        if any(table[mask(d.available)]!=d.authorized for d in ds):continue
        wins=tuple(tuple(x for j,x in enumerate(actors) if i&(1<<j)) for i in range(N) if table[i] and not any(table[i^(1<<j)] for j in range(n) if i&(1<<j)))
        out.add(wins)
    return out

def gate(m,seed,full=False,n=3):
    rng=random.Random(seed);p=m.GatePremise('site','regime','gate',0,tuple('abcd'[:n]),'qualified')
    cells=tuple(tuple(x for x,z in zip(p.actors,flags) if z) for flags in product((False,True),repeat=n))
    ds=tuple(m.Decision(str(j),p,-1,c,(all(x in c for x in p.actors[:2]) if full else bool(rng.randrange(2))),'source','complete') for j,c in enumerate(cells) if full or rng.randrange(3)==0)
    return p,ds

def discovery_courts():
    checks=0
    for seed in range(150):
        p,ds=gate(a,seed);q,es=gate(b,seed);replay=b._gate_replayer()
        for nb in (1,7,100000):
            for ab in (1,8,4096):
                limits=dict(node_budget=nb,alternative_budget=ab)
                x=a.discover_gate(p,ds,admitted=(p,*ds),**limits)
                for _ in range(2):
                    y=replay(q,es,admitted=(q,*es),**limits)
                    assert semantic(x)==semantic(y),(seed,limits)
                    assert y.premise is q and y.decisions is es
                    checks+=1
                if nb==100000 and ab==4096:
                    assert set(v.coalitions for v in y.alternatives)==oracle(q,es)
    print(f'{checks} exact search/replay result and budget comparisons; 150 exhaustive monotone-law oracles')

def composition(m,seed,count,partial=False,stable=True):
    p,ds=gate(m,seed,full=not partial,n=4 if partial else 3)
    if partial:ds=()
    d=m.discover_gate(p,ds,admitted=(p,*ds))
    premise=N(site='site',regime='regime',as_of=0);material=N(premise=premise)
    acts=tuple(Activity('act'+str(i),i+2,('worker',),'material',requires={'cash':1},burdens={'worker':i%3}) for i in range(count))
    schedule=N(opportunities=tuple(N(key=x.key,tick=x.at) for x in acts),stocks=(('cash',10),))
    base=Field('site','edition',0,{'cash':10},acts)
    m.field_family=lambda *a,**k:((('recipe',),base),)
    bindings=tuple(m.GateBinding(d,x.key,1,'office','qualified') for x in acts)
    filings=tuple(m.FilingMenu(g,(m.Filing('ab',('a','b'),'qualified',burdens=(('a',1),)),m.Filing('a',('a',),'qualified',excludes=('ab',))),'qualified') for g in bindings) if stable else ()
    c=m.Constitution(material,schedule,bindings,'qualified',filings)
    ad=[p,*ds,d,*bindings,*filings,*(f for menu in filings for f in menu.filings),c]
    return c,ad

def compare(x,y):
    assert x.state==y.state and len(x.cases)==len(y.cases)
    for v,w in zip(x.cases,y.cases):
        assert (v.recipes,tuple((k,r.coalitions) for k,r in v.rules),v.field)==(w.recipes,tuple((k,r.coalitions) for k,r in w.rules),w.field)

def full_courts():
    n=0
    for seed in range(40):
        for stable in (False,True):
            x,ad=composition(a,seed,1+seed%8,stable=stable);y,bd=composition(b,seed,1+seed%8,stable=stable)
            for cap in (1,20):
                compare(a.compose(x,admitted=ad,family_budget=cap),b.compose(y,admitted=bd,family_budget=cap));n+=1
    # Actual cached search: each binding still validates independently.
    y,bd=composition(b,4,8);saved=b.discover_gate;calls=[]
    def traced(*args,**kw):calls.append(1);return saved(*args,**kw)
    b.discover_gate=traced
    try:
        assert b.compose(y,admitted=bd).state=='COMPLETE_BOUNDED_PRODUCT_HYPOTHESIS'
        assert len(calls)==1
    finally:b.discover_gate=saved
    p=y.gates[0].discovery.premise;ds=y.gates[0].discovery.decisions
    rp=b._gate_replayer();rp(p,ds,admitted=(p,*ds))
    adverse=0
    for args,admitted in (((p,ds),ds),((p,ds),(p,*ds[:-1])),((p,(*ds,ds[0])),(p,*ds))):
        try:rp(*args,admitted=admitted)
        except DiscoveryHold:adverse+=1
        else:raise AssertionError('gate replay accepted revoked/duplicate source')
    # Cache hit cannot admit a forged claimed discovery or different source.
    wrong=replace(y.gates[-1].discovery,visited=999)
    bind=replace(y.gates[-1],discovery=wrong);bad=replace(y,gates=(*y.gates[:-1],bind),filings=())
    try:b.compose(bad,admitted=(*bd,wrong,bind,bad))
    except DiscoveryHold:adverse+=1
    else:raise AssertionError('forged discovery accepted')
    # Revocation triggered at a later binding after the earlier one cached.
    class Revoking:
        def __contains__(self,value):
            if value is y.gates[-1] and ds[-1] in bd:bd.remove(ds[-1])
            return value in bd
    try:b.compose(y,admitted=Revoking())
    except DiscoveryHold:adverse+=1
    else:raise AssertionError('later binding lost decision admission')
    # New object identities, exact equivalent primitive key: return current objects.
    q=replace(p);es=tuple(replace(d,premise=q) for d in ds)
    v=rp(q,es,admitted=(q,*es));assert v.premise is q and v.decisions is es
    # Different order and actual different evidence must not use earlier derivation.
    assert rp(q,es[::-1],admitted=(q,*es))==b.discover_gate(q,es[::-1],admitted=(q,*es))
    assert rp(q,es[:-1],admitted=(q,*es))==b.discover_gate(q,es[:-1],admitted=(q,*es))
    print(f'{n} full C69 composition comparisons; 8 bindings -> 1 actual gate search; {adverse} adverse source/refusal controls')

def bench():
    x,ad=composition(a,0,128,partial=True,stable=False);y,bd=composition(b,0,128,partial=True,stable=False)
    ts=[[],[]]
    for _ in range(3):
        for j,(m,c,admitted) in enumerate(((a,x,ad),(b,y,bd))):
            t=time.perf_counter();r=m.compose(c,admitted=admitted,family_budget=1);ts[j].append(time.perf_counter()-t)
            assert r.state=='UNSEARCHED' and not r.cases
    print(f'128 bindings of one 168-law gate, bounded family hold; 3 trials median {statistics.median(ts[0]):.6f} -> {statistics.median(ts[1]):.6f}s')

if __name__=='__main__':discovery_courts();full_courts();bench()
