"""Complete C136 continuation, exact C129 Witness; controlled source owners."""
from dataclasses import dataclass, replace
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from random import Random
from statistics import median
from time import perf_counter
from types import ModuleType, SimpleNamespace as N
import gc, sys

class Hold(Exception):pass
def require(ok,message):
    if not ok:raise Hold(message)
def module(name,**values):
    m=ModuleType(name);m.__dict__.update(values);sys.modules[name]=m;return m
module('C115_BECOMING_FORMATIONS',require=require)
local_owner=module('C129_FORWARD_PROFILE_STAFFING',dataclass=dataclass)
exec(Path(__file__).with_name('witness.py').read_text(),local_owner.__dict__)
Witness=local_owner.Witness
import C136_pre as a, C136_post as b

STATE='COMPLETE_BOUNDED_HYPOTHETICAL_PROFILE_PATHS'
def row(cut,node,i):
    return Witness(f'{cut}:{node}',((('x',str(i%3)),i+1),),('work',str(i)),
        ('unknown',) if i%5==0 else (),('historical',) if i%7==0 else (),
        i%11==0,'MAPPED_RECIPE_COMPATIBLE' if i%4 else 'UNRESOLVED',
        (('care',F(i+1,3)),),i%5!=0 and i%7!=0 and i%11!=0 and i%4!=0)
def edge(cut,left,right,lw,rw,tag):
    return N(material=N(predecessor=f'{cut}:{left}',successor=f'{cut+1}:{right}',
        left_scope=(cut,left),right_scope=(cut+1,right),tag=tag),
        earlier_packet=('packet',cut,left),later_packet=('packet',cut+1,right),
        earlier_profile=(str(left),),later_profile=(str(right),),earlier_staffing=lw,later_staffing=rw)
def pair(ws):return N(witnesses=tuple(ws),state=STATE)
def node(w,left):
    t=w.material
    return (t.predecessor,t.left_scope,w.earlier_packet,w.earlier_profile) if left else (t.successor,t.right_scope,w.later_packet,w.later_profile)
def grade(rows):return 'ALL_LOCAL_PATHS_QUALIFIED' if all(any(v.qualified_without_unresolved_history for v in xs) for xs in rows) else 'CONDITIONAL_HISTORY_UNRESOLVED'
def path_value(p):return p.nodes,p.staffings,p.transitions,p.grade,p.probability
def view(r):
    return r.state,r.visited,tuple(map(path_value,r.paths)),tuple((i,path_value(p),reason) for i,p,reason in r.stopped),r.individual_transition,r.trajectory_probability,r.selected,r.actor_state_transition

def run(m,pairs,j,p):return m._chain(m.Plan(tuple(range(len(pairs))),'qualified'),pairs,join_budget=j,path_budget=p)
def check(pairs,j,p):
    x=run(a,pairs,j,p);y=run(b,pairs,j,p);assert view(x)==view(y),(j,p,view(x),view(y));return y

def oracle(pairs,out):
    # Independent exhaustive Cartesian path prefixes. Reject disconnected
    # edges or empty shared middle witness; retain the ordered left rows.
    def valid(edges):
        common=[]
        for x,y in zip(edges,edges[1:]):
            if node(x,False)!=node(y,True):return None
            shared=tuple(v for v in x.later_staffing if any(v==w for w in y.earlier_staffing))
            if not shared:return None
            common.append(shared)
        ss=(edges[0].earlier_staffing,*common,edges[-1].later_staffing)
        return (node(edges[0],True),*(node(w,False) for w in edges)),ss,tuple(w.material for w in edges),grade(ss),None
    expected=[];stops=[];visits=0
    for n in range(1,len(pairs)+1):
        for edges in product(*(p.witnesses for p in pairs[:n])):
            value=valid(edges)
            if value is None:continue
            if n==len(pairs):expected.append(value);continue
            options=[w for w in pairs[n].witnesses if node(edges[-1],False)==node(w,True)]
            visits+=len(options)
            if not any(valid((*edges,w)) is not None for w in options):
                stops.append((n,value,'INCOMPATIBLE_SHARED_CUT_WITNESS' if options else 'NO_CONTINUING_LOCAL_PATH'))
    assert tuple(expected)==tuple(map(path_value,out.paths))
    assert tuple(stops)==tuple((i,path_value(p),r) for i,p,r in out.stopped)
    assert visits==out.visited

def fixture(seed):
    rng=Random(seed);cuts=3+seed%6;nodes=1+seed%3
    pools={(c,n):tuple(row(c,n,i) for i in range(1+seed%7)) for c in range(cuts) for n in range(nodes)}
    def sample(c,n):
        # Equal but independently constructed rows, repeated occurrences and
        # shuffled ordering are legitimate exact value alternatives.
        return tuple(replace(w) if rng.randrange(2) else w for w in rng.choices(pools[c,n],k=rng.randrange(1,5)))
    ps=[]
    for c in range(cuts-1):
        es=[]
        for j in range(rng.randrange(1,5)):
            l,r=rng.randrange(nodes),rng.randrange(nodes)
            es.append(edge(c,l,r,sample(c,l),sample(c+1,r),j))
        ps.append(pair(es))
    return tuple(ps)

def court():
    count=oracles=0
    for seed in range(240):
        pairs=fixture(seed)
        for j,p in ((1,1),(4,2),(8,8),(16,64),(128,512),(65536,4096)):
            out=check(pairs,j,p);count+=1
            if out.state=='COMPLETE_BOUNDED_CONDITIONAL_LIFE_PATHS' and j==65536:
                oracle(pairs,out);oracles+=1
    print(f'{count} complete 3–8-cut chain/budget comparisons; {oracles} independent exhaustive prefix/path oracles')
    # Same label/profile, different complete table or history: no inferred link.
    w=row(1,0,1);other=replace(w,earlier_unresolved=('new history',))
    x,y=row(0,0,1),row(2,0,1)
    ps=(pair([edge(0,0,0,(x,),(w,),0)]),pair([edge(1,0,0,(other,),(y,),0)]))
    out=check(ps,10,10);assert not out.paths and out.stopped[0][2]=='INCOMPATIBLE_SHARED_CUT_WITNESS'
    # Foreign equality-only and unhashable exact fields take cold fallback.
    @dataclass
    class Foreign:
        key: list
        qualified_without_unresolved_history: bool=True
    for v in (Foreign([1]),replace(w,table=([1],))):
        ps=(pair([edge(0,0,0,(x,),(v,v),0)]),pair([edge(1,0,0,(v,),(y,),0)]))
        out=check(ps,1,10);assert out.paths[0].staffings[1]==(v,v)
    m=b._MiddleIndex([edge(1,0,0,(w,),(y,),0)],[0]);assert m.members is None and list(m.matches((w,),1))==[(0,(w,))]
    # No membership operation on unvisited foreign rows after cutoff.
    class Bomb:
        qualified_without_unresolved_history=True
        def __eq__(self,other):raise AssertionError('unvisited membership')
    ps=(pair([edge(0,0,0,(x,),(w,),0)]),pair([edge(1,0,0,(other,),(y,),0),edge(1,0,0,(Bomb(),),(y,),1)]))
    assert check(ps,1,10).state=='HELD_MIDDLE_WITNESS_BUDGET'
    for ps in ((pair([edge(0,0,0,(),(w,),0)]),pair([])),(pair([edge(0,0,0,(x,),(w,),0)]),pair([edge(1,0,0,(),(y,),0)]))):
        for mod in (a,b):
            try:run(mod,ps,10,10)
            except Hold as e:assert str(e)=='empty local pairing witness'
            else:raise AssertionError('malformed empty accepted')
    ps=(pair([]),N(state='HELD_INCOMPLETE_LOCAL_STAFFING'))
    assert check(ps,1,1).state=='HELD_INCOMPLETE_ADJACENT_PATHS'
    print('exact-history mismatch, foreign/unhashable fallback, exhausted index allowance, unvisited membership, four empty-witness refusals and held adjacent control')

def full_read(m,pairs,*,change=None,budget=65536):
    n=len(pairs)+1;profiles=tuple(N(snapshot=N(basis=('cut',i))) for i in range(n));studies=tuple(N(calls=0,snapshot=p.snapshot) for p in profiles);findings=tuple(range(n));rules=tuple(N(temporal_plan=N(left=i,right=i+1),bearer='fictional',i=i) for i in range(n-1));plan=m.Plan(rules,'qualified');ad=[plan,*profiles,*rules]
    calls=[];local_rows=[]
    def resolve(s,f):calls.append(('resolve',f));require(not getattr(s,'revoked',False),'revoked retained source')
    def local(s,f,p,**kw):
        calls.append(('local',f));out=N(cut=f);local_rows.append(out);return out
    def adjacent(s1,s2,f1,f2,t,*,_local_profiles,**kw):
        calls.append(('adjacent',f1,f2));assert all(x is local_rows[i] for x,i in zip(_local_profiles,(f1,f2)));return N(cut=f1)
    def join(base,rule,**kw):
        calls.append(('join',rule.i))
        if rule.i==n-2:
            if change=='source':studies[0].revoked=True
            if change=='snapshot':studies[-1].snapshot=N(basis='changed')
            if change=='calls':studies[0].calls+=1
            if change=='admission':ad.remove(rules[0])
        return pairs[rule.i]
    local_owner.read=local;module('C134_PROFILE_TEMPORAL_PATH',_validate_rule=lambda r,ad,b:(profiles[r.i],profiles[r.i+1]),_join=join);module('C133_TEMPORAL_FORMATION_RECIPIENT',_read=adjacent);module('C35_TARGET_FAMILY',capture=lambda s:s.snapshot);module('mastra',recipient=N(_resolve=resolve))
    try:
        out=m.read(studies,findings,plan,admitted=ad,entrances=(),registries=tuple(range(n-1)),join_budget=budget)
    except Hold as e:return ('hold',str(e)),calls
    return view(out),calls

def full_court():
    for seed in range(30):
        pairs=fixture(seed)
        for budget in (1,65536):
            x,c=full_read(a,pairs,budget=budget);y,d=full_read(b,pairs,budget=budget)
            assert x==y and c==d
            assert sum(v[0]=='local' for v in d)==len(pairs)+1 and sum(v[0]=='resolve' for v in d)==2*(len(pairs)+1)
    for change in ('source','snapshot','calls','admission'):
        for budget in (1,65536):
            x,c=full_read(a,fixture(7),change=change,budget=budget);y,d=full_read(b,fixture(7),change=change,budget=budget)
            assert x==y and x[0]=='hold' and c==d
    print('60 complete C136.read comparisons with controlled adjacent/local owners; 8 changed-source/call/admission refusals, one local read per cut and both closing live checks')

def workload(n,width,cuts,dense=False):
    pools=tuple(tuple(tuple(row(c,0,(0 if dense else i)*width+j) for j in range(width)) for i in range(n)) for c in range(cuts))
    return tuple(pair(edge(c,0,0,pools[c][i],pools[c+1][i],i) for i in range(n)) for c in range(cuts-1))
def bench():
    for n,width,cuts,dense in ((48,16,5,False),(8,8,3,True)):
        pairs=workload(n,width,cuts,dense);times=[[],[]];expected=view(run(a,pairs,65536,4096))
        for trial in range(6):
            for i in ((0,1) if trial%2==0 else (1,0)):
                gc.collect();start=perf_counter();res=run((a,b)[i],pairs,65536,4096);times[i].append(perf_counter()-start)
                assert view(res)==expected;del res
        print(f'{cuts}-cut {"dense" if dense else "sparse"} chain, {expected[1]} logical joins, {len(expected[2])} paths, {len(expected[3])} stopped; balanced six trials median {median(times[0]):.6f} -> {median(times[1]):.6f}s; raw {times}')
if __name__=='__main__':court();full_court();bench()
