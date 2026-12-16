"""C134 adjacent pairing and actual C136 chain, controlled local profiles."""
from dataclasses import dataclass,replace
from fractions import Fraction as F
from pathlib import Path
from random import Random
from statistics import median
from time import perf_counter
from types import ModuleType,SimpleNamespace as N
from itertools import product
import sys,gc

class Hold(Exception):pass
def require(ok,message):
    if not ok:raise Hold(message)
def module(name,**kw):
    m=ModuleType(name);m.__dict__.update(kw);sys.modules[name]=m;return m
module('C115_BECOMING_FORMATIONS',require=require)
owner=module('C129_FORWARD_PROFILE_STAFFING',dataclass=dataclass)
exec(Path(__file__).with_name('witness.py').read_text(),owner.__dict__)
W=owner.Witness
@dataclass(frozen=True)
class ProfilePlan:
    snapshot:object
    claim:str='work'
    bearer:str='fictional'
    source_axes:tuple=()
@dataclass(frozen=True)
class TemporalPlan:
    left:object
    right:object
owner.Plan=ProfilePlan
context={}
def temporal_read(*a,**kw):return context['base']
module('C133_TEMPORAL_FORMATION_RECIPIENT',read=temporal_read,Plan=TemporalPlan)
import C134_pre as a,C134_post as b
import C136_pre as chain_a,C136_post as chain_b

@dataclass(frozen=True)
class Packet:
    ref:tuple
    entrance:object
    slot:object
    def material(self):return {'entrance':self.entrance,'scenario_slot_not_actor_id':self.slot}

COMP='COMPLETE_CONDITIONAL_TEMPORAL_MATERIAL_READ'
LOCAL='COMPLETE_BOUNDED_FORWARD_PROFILE_STAFFING'
def witness(cut,e,k,i):
    return W(f'{cut}:{e}',((('x',str(k)),i+1),),('work',str(i)),('unknown',) if i%3==0 else (),(),False,'MAPPED_RECIPE_COMPATIBLE',(('work',F(i+1,3)),),i%3!=0)
def profile(scope,p,cell,ws):return N(scope=scope,entrance_ref=p.ref,profile=cell,witnesses=tuple(ws),upper=bool(ws))
def cut(c,rng,n=3):
    cases=[];profiles=[]
    for e in range(2):
        scope=(c,e);packets=[]
        for j in range(rng.randrange(1,n+1)):
            p=Packet((c,e,j),rng.choice(('Parent','Nadia')),str(rng.randrange(2)));packets.append(p)
            cell=(str(rng.randrange(4)),);ws=tuple(witness(c,e,j,i) for i in range(rng.randrange(4)))
            profiles.append(profile(scope,p,cell,ws))
            if rng.randrange(3)==0:profiles.append(profile(scope,p,cell,ws))
        cases.append(N(scope=scope,provisions=(('fixture',N(entrances=tuple((p,None) for p in packets))),)))
    return N(cases=tuple(cases)),N(profiles=tuple(profiles),state=LOCAL)
def transition(c,l,r,j):return N(predecessor=f'{c}:{l}',successor=f'{c+1}:{r}',left_scope=(c,l),right_scope=(c+1,r),identity=j)
def base(left,right,ts):return N(left=left[0],right=right[0],profile_readings=(left[1],right[1]),transitions=tuple(ts),state=COMP)
def fixture(seed):
    rng=Random(seed);x=cut(0,rng);y=cut(1,rng);ts=tuple(transition(0,rng.randrange(2),rng.randrange(2),j) for j in range(rng.randrange(1,6)))
    all_pairs=tuple(product(((str(i),) for i in range(4)),repeat=2))
    allow=(None,(),tuple(p for p in all_pairs if rng.randrange(3)==0),all_pairs)[seed%4]
    return base(x,y,ts),allow

def wvalue(w):return (w.earlier_packet,w.later_packet,w.earlier_profile,w.later_profile,w.material,w.earlier_staffing,w.later_staffing,w.historical_qualification,w.grade,w.individual_transition_probability)
def view(r):return (r.state,r.visited,tuple(map(wvalue,r.witnesses)),r.unmatched,r.selected,r.individual_transition,r.trajectory_probability,r.actor_state_transition)
def run(m,z,allow,budget):return m._join(z,m.TransitionRule(None,None,None,'fictional',allow,'qualified'),budget=budget)
def check(z,allow,budget):
    x,y=run(a,z,allow,budget),run(b,z,allow,budget);assert view(x)==view(y);return y

def oracle(z,allow,out):
    slots=[];maps=[]
    for local,reading in zip((z.left,z.right),z.profile_readings):
        slot={(c.scope,p.ref):(p.entrance,p.slot) for c in local.cases for _,p0 in c.provisions for p,_ in p0.entrances};slots.append(slot)
        index={}
        for p in reading.profiles:
            for w in p.witnesses:index.setdefault(w.episode,{}).setdefault((p.scope,p.entrance_ref,p.profile),[]).append(w)
        maps.append(index)
    expected=[];missing=[];count=0
    for t in z.transitions:
        ls=maps[0].get(t.predecessor,{});rs=maps[1].get(t.successor,{})
        eligible=[]
        for (lk,lw),(rk,rw) in product(ls.items(),rs.items()):
            count+=1
            if slots[0][lk[:2]]==slots[1][rk[:2]] and (allow is None or (lk[2],rk[2]) in allow):
                q=any(w.qualified_without_unresolved_history for w in lw) and any(w.qualified_without_unresolved_history for w in rw)
                eligible.append((lk[1],rk[1],lk[2],rk[2],t,tuple(lw),tuple(rw),'BOTH_LOCAL_PATHS_QUALIFIED' if q else 'CONDITIONAL_HISTORY_UNRESOLVED','PAIRED_LOCAL_EXISTENTIAL_SUPPORT__HYPOTHETICAL_SAME_BEARER',None))
        if not eligible:missing.append((t.predecessor,t.successor,'NO_EARLIER_PROFILE_STAFFING' if not ls else 'NO_LATER_PROFILE_STAFFING' if not rs else 'NO_ADMITTED_PROFILE_PAIR'))
        expected.extend(eligible)
    assert out.visited==count and tuple(expected)==tuple(map(wvalue,out.witnesses)) and tuple(missing)==out.unmatched

def court():
    cases=oracles=0
    for seed in range(240):
        z,allow=fixture(seed)
        for cap in (1,3,8,32,128,65536):
            out=check(z,allow,cap);cases+=1
            if cap==65536:oracle(z,allow,out);oracles+=1
    print(f'{cases} complete adjacent pairing and budget comparisons; {oracles} independent Cartesian profile/slot/missing-row oracles')
    # Open, explicit empty, malformed but hashable allowed table (cold path).
    z,_=fixture(7)
    for allow in (None,(),('not-a-pair',),((('1',),('2',)),)):
        check(z,allow,65536)
    # Foreign/unhashable slot material retains equality-only behavior.
    p=Packet((0,0,0),'Parent',['slot']);q=Packet((1,0,0),'Parent',['slot'])
    def cut_one(c,p):return N(cases=(N(scope=(c,0),provisions=(('fixture',N(entrances=((p,None),))),)),)),N(profiles=(profile((c,0),p,('x',),(witness(c,0,0,1),)),),state=LOCAL)
    x=base(cut_one(0,p),cut_one(1,q),(transition(0,0,0,0),));assert len(check(x,None,1).witnesses)==1
    # Index allowance cold path; no accidental authority cache.
    ix=b._PairIndex({((1,0),q.ref,('x',)):[]},{((1,0),q.ref):('Parent','slot')},None,None,[0]);assert ix.by_slot is None and len(list(ix.matches(('Parent','slot'),('x',),1)))==1
    z,_=fixture(7);l,r=z.profile_readings;v=l.profiles[0]
    bad=[N(**vars(z)),N(**vars(z)),N(**vars(z)),N(**vars(z))]
    bad[0].profile_readings=(N(state=LOCAL,profiles=(N(**{**vars(v),'upper':not v.upper}),*l.profiles[1:])),r)
    bad[1].profile_readings=(N(state=LOCAL,profiles=(N(**{**vars(v),'entrance_ref':'missing'}),*l.profiles[1:])),r)
    # Add an alias with conflicting material for the same exact packet.
    case=z.left.cases[0];ent,prov=case.provisions[0];p=prov.entrances[0][0]
    alias=replace(p,slot='inconsistent');bad[2].left=N(cases=(N(scope=case.scope,provisions=((ent,N(entrances=(*prov.entrances,(alias,None)))),)),*z.left.cases[1:]))
    bad[3].transitions=(N(**{**vars(z.transitions[0]),'predecessor':next(w.episode for p in l.profiles for w in p.witnesses),'left_scope':('wrong',)}),)
    for value in bad:
        errors=[]
        for m in (a,b):
            try:run(m,value,None,65536)
            except Hold as e:errors.append(str(e))
            else:raise AssertionError('malformed pair accepted')
        assert errors[0]==errors[1]
    held=N(**vars(z));held.state='HELD';assert check(held,None,1).state=='HELD_INCOMPLETE_LOCAL_STAFFING'
    print('open/empty/foreign rule and foreign slot fallback, index cap, eight alias/scope/support/packet refusals and incomplete-source control')

def full_read(m,z,allow,change,budget):
    # Actual read and validation, controlled temporal and retained owners.
    axes=(N(name='x',states=tuple(str(i) for i in range(4))),)
    ls=N(snapshot=N(axes=axes,basis='left'),calls=0);rs=N(snapshot=N(axes=axes,basis='right'),calls=0)
    plans=(ProfilePlan(ls.snapshot,source_axes=(('x','ref','meaning'),)),ProfilePlan(rs.snapshot,source_axes=(('x','ref','meaning'),)))
    t=TemporalPlan('left','right');rule=m.TransitionRule(t,*plans,'fictional',allow,'qualified');ad=[t,*plans,rule];calls=[]
    def temporal(*args,**kw):
        calls.append('temporal')
        if change=='snapshot':ls.snapshot=N(basis='changed')
        if change=='rule':ad.remove(rule)
        if change=='plan':ad.remove(plans[0])
        if change=='source':rs.revoked=True
        return z
    def resolve(s,f):calls.append(f);require(not getattr(s,'revoked',False),'revoked source')
    m.temporal_read=temporal;module('C35_TARGET_FAMILY',capture=lambda s:s.snapshot);module('mastra',recipient=N(_resolve=resolve))
    try:r=m.read(ls,rs,'left','right',rule,admitted=ad,entrances=(),registry=None,pair_budget=budget)
    except Hold as e:return ('hold',str(e)),calls
    return view(r),calls

def full_court():
    for seed in range(40):
        z,allow=fixture(seed)
        for budget in (1,65536):assert full_read(a,z,allow,None,budget)==full_read(b,z,allow,None,budget)
    z,allow=fixture(7)
    for change in ('snapshot','rule','plan','source'):
        for cap in (1,65536):
            x=full_read(a,z,allow,change,cap);y=full_read(b,z,allow,change,cap);assert x==y and x[0][0]=='hold'
    print('80 complete C134.read differential comparisons and eight changed-source/plan/rule refusals, including bounded holds')

def wide_cut(c,n,width):
    scope=(c,0);ps=[];packets=[]
    for j in range(n):
        p=Packet((c,j),'Parent','shared-fictional-slot');packets.append(p)
        ps.append(profile(scope,p,(str(j),),tuple(witness(c,0,j,i) for i in range(width))))
    return N(cases=(N(scope=scope,provisions=(('fixture',N(entrances=tuple((p,None) for p in packets))),)),)),N(profiles=tuple(ps),state=LOCAL)

def lifeview(r):
    def pv(p):return p.nodes,p.staffings,p.transitions,p.grade,p.probability
    return r.state,r.visited,tuple(map(pv,r.paths)),tuple((i,pv(p),why) for i,p,why in r.stopped),r.selected,r.trajectory_probability

def bench():
    # Actual C134 pairing outputs are consumed by the existing C136 chain.
    # The same local cut is intentionally reused by both adjoining pairs.
    cuts=tuple(wide_cut(c,220,8) for c in range(5));bs=tuple(base(l,r,(transition(i,0,0,i),)) for i,(l,r) in enumerate(zip(cuts,cuts[1:])))
    allow=tuple(((str(j),),(str(j),)) for j in range(220));combos=((a,chain_a),(b,chain_a),(b,chain_b));times=[[],[],[]]
    expected=None
    for trial in range(6):
        for i in ((0,1,2) if trial%2==0 else (2,1,0)):
            pm,cm=combos[i];gc.collect();start=perf_counter();ps=tuple(run(pm,z,allow,65536) for z in bs);out=cm._chain(cm.Plan(tuple(range(4)),'qualified'),ps,join_budget=65536,path_budget=4096);times[i].append(perf_counter()-start)
            actual=tuple(map(view,ps)),lifeview(out)
            if expected is None:expected=actual
            else:assert actual==expected
            del ps,out,actual
    print(f'5-cut actual C134 + C136 composition, {sum(x[1] for x in expected[0])} logical pair visits, {expected[1][1]} chain visits, {len(expected[1][2])} paths; 6 balanced trials medians incumbent {median(times[0]):.6f}, D99 only {median(times[1]):.6f}, D99+D98 {median(times[2]):.6f}s; raw {times}')
if __name__=='__main__':court();full_court();bench()
