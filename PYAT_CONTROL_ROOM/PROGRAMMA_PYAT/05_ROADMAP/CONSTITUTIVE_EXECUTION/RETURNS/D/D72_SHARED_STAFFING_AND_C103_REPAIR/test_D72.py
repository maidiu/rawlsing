"""Actual C102 staffing and C103 reader economy with native C solver, generated fields."""
import sys,types,itertools as it,time,statistics,collections
from types import SimpleNamespace as N
from dataclasses import asdict
import z3_adapter as z
from minimal_hits_excerpt import minimal_hits
sys.modules['z3']=z
class Held(Exception):pass
class DiscoveryHold(Exception):pass

def module(name,**kw):
    m=types.ModuleType(name);m.__dict__.update(kw);sys.modules[name]=m;return m
module('mastra');module('mastra.families',Held=Held);module('mastra.field',minimal_hits=minimal_hits)
import participation_excerpt as owner
sys.modules['mastra.participation']=owner
import C102_preimage as old102
import C102_COHORT_DISTRIBUTION as new102
import C103_preimage as bug103
import C103_corrected_baseline as old103
import C103_CONDITIONAL_COHORT as new103
import C80_COMMON_COHORT_CONTRAST as c80
for mod in (bug103,old103):
    mod.Distribution=old102.Request;mod.LawSupport=old102.LawSupport;mod._staffing=old102._staffing;mod._inquiry=old102._inquiry

class Field:
    def __init__(self,n,scope=('scope',),unknown=()):
        self.scope=scope;self.unknown=set(unknown);self.committed=frozenset({'r0'});self.choices={f'r{i}':z.FreshBool(f'r{i}') for i in range(n)}
        self.rules={k:N(parties=(f'b{i//2}',),veto=(f'c{i%3}',)) for i,k in enumerate(self.choices)}
        self.solver=z.Solver();self.solver.add(self.choices['r0'],z.Not(z.And(self.choices['r1'],self.choices['r2'])))
        self.views=0
    def _sat(self,*args):self.views+=1;return owner._check(self.solver,*args)==z.sat

def fixture(n=7,scope=('scope',),unknown=()):
    f=Field(n,scope,unknown);basis=N(frame='finite');domains={'A':(0,1),'B':(0,1)};focus=('A','B')
    study=N(_roles=lambda axes:None,refs={'A':'rA','B':'rB'},meanings={'A':'mA','B':'mB'})
    model=N(scope=f.scope,basis=basis,source='independent',axes=(('A','rA','mA'),('B','rB','mB')),links=tuple(N(activity=k,bearer=f.rules[k].parties[0],source='source',profile=N(axes=(focus[i%2],),cells=frozenset({(1 if i%3 else 0,)}))) for i,k in enumerate(f.choices)))
    cells=dict.fromkeys(it.product((0,1),repeat=2),0)
    return study,f,model,basis,domains,focus,cells

def oracle(f,model,counts,w,s):
    chosen=set(s)
    if 'r0' not in chosen or {'r1','r2'}<=chosen or any(k not in f.committed and set(w)&set(f.rules[k].veto) for k in chosen):return False
    slots=owner._slots(f,model,('A','B'),counts);eligible=[]
    for links in slots.values():
        active=[cells for k,cells in links if k in chosen]
        if active:eligible.append(set.intersection(*active))
    return any(all(n<=counts[c] for c,n in collections.Counter(xs).items()) for xs in it.product(*eligible))

def staffing_court():
    args=fixture();_,f,m,_,_,_,cells=args;ws=((),('c0',),('c1',),('c2',),('c0','c1'),('c0','c2'),('c1','c2'))
    counts=tuple(dict(zip(cells,c)) for c in ((1,1,1,1),(0,2,2,0),(2,0,0,2),(1,1,1,1)))
    schedules=tuple(tuple(k for k,b in zip(f.choices,bits) if b) for bits in it.product((False,True),repeat=len(f.choices)))
    # Include material-valid schedules only in benchmark, plus revoked/invalid schedules in parity below.
    def legal(w,s):return 'r0' in s and not {'r1','r2'}<=set(s) and not any(k not in f.committed and set(w)&set(f.rules[k].veto) for k in s)
    work=tuple((w,s) for w in ws for s in schedules if legal(w,s));timings=[[],[]]
    for _ in range(3):
        for j in range(2):
            z.Solver.count=z.Solver.checks=0;t=time.perf_counter()
            supports={w:old102._staffing(*args,w,100) for w in ws} if j==0 else new102._staffing_family(*args,ws,100)
            a=tuple(supports[w](c,s) for c in counts for w,s in work);timings[j].append(time.perf_counter()-t);metrics=(z.Solver.count,z.Solver.checks)
            if j==0:expected=a;old_metrics=metrics
            else:assert a==expected;new_metrics=metrics
    assert a==tuple(oracle(f,m,c,w,s) for c in counts for w,s in work)
    print(f'{len(a)} logical schedule checks per workload, 3 parity trials; solver instances {old_metrics[0]} -> {new_metrics[0]}, physical checks {old_metrics[1]} -> {new_metrics[1]}; median {statistics.median(timings[0]):.6f} -> {statistics.median(timings[1]):.6f}s')
    a={w:old102._staffing(*args,w,100) for w in ws};b=new102._staffing_family(*args,ws,100)
    n=0
    for w,s in it.product(ws,schedules):
        assert a[w](counts[0],s)==b[w](counts[0],s)==oracle(f,m,counts[0],w,s);n+=1
    assert b[('c0',)](counts[0],('r0',))==a[('c0',)](counts[0],('r0',)) # committed not revoked
    for bad,s in (({},('r0',)),(counts[0],('unbound',))):
        try:b[()](bad,s);raise AssertionError('bad schedule/cells accepted')
        except Held:pass
    for m in (old102,new102):
        try:m._staffing(*args,(),1);raise AssertionError('cell cap accepted')
        except Held:pass
    f.unknown={'r3'}
    try:new102._staffing_family(*args,ws,100);raise AssertionError('unresolved field accepted')
    except Held:pass
    f.unknown=set();f.solver.add(f.choices['r3'])
    for m in (old102,new102):
        try:m._staffing(*args,('c0',),100);raise AssertionError('inconsistent withdrawal accepted')
        except Held:pass
    print(f'{n} all-schedule oracle comparisons including revoked/invalid schedules; committed/unknown/cell/scope/withdrawal adverse checks')

def reader_court():
    sys.modules['mastra.field'].Field=Field # known-field path does not construct a new view
    class PositionIntent(N):pass
    class Prepared(N):pass
    class Situated(N):pass
    class Comparison(N):pass
    class Query(N):pass
    module('C67_MATERIAL_DISCOVERY',DiscoveryHold=DiscoveryHold,_nat=lambda n:type(n)is int and n>=0)
    module('C73_RELATIONAL_POSITIONS',PositionIntent=PositionIntent);module('C97_SITUATED_PARTICIPATION',Prepared=Situated)
    study,f,m,basis,domains,focus,cells=fixture(5);ws=((),('c1',),('c2',));claims=(N(key='care'),);courses='course'
    snapshot=N(axes=tuple(N(name=a,states=vs) for a,vs in domains.items()),basis=basis)
    intent=N(derivation=Situated(search=N(courses=courses)),joined='world',claims=claims,withdrawals=ws,snapshot=snapshot,offers=(('A','B'),))
    p=Prepared(intent=intent);pos=PositionIntent(terminal='world',claims=claims,withdrawals=ws,derivation=courses,warrant='position')
    qs=tuple(Query(key=f'q{j}',claims=('care',),minimum=1,withdrawn=w,warrant='q') for j,w in enumerate(ws));c=Comparison(prepared=p,queries=qs,warrant='common')
    pair=(N(field=f,origins=('origin',)),m);calls=[]
    def prep(*args):calls.append(1);return p,(pair,)
    module('C75_PARTICIPATION_BRIDGE',Prepared=Prepared,_prepare=prep);c80.Comparison=Comparison;c80.Query=Query
    def legal(w,s):return 'r0' in s and not {'r1','r2'}<=set(s) and not any(k not in f.committed and set(w)&set(f.rules[k].veto) for k in s)
    schedules=tuple(tuple(k for k,b in zip(f.choices,bits) if b) for bits in it.product((False,True),repeat=len(f.choices)))
    cases=tuple(N(scope=f.scope,withdrawn=w,origins=('origin',),outcomes=tuple(N(attained=('care',) if 'r1' in s else (),unresolved=(),schedules=(s,)) for s in schedules if legal(w,s))) for w in ws)
    material=N(state='COMPLETE_BOUNDED_JOINT_DISTRIBUTION',cases=cases);module('C101R_JOINT_DISTRIBUTION',read=lambda *a,**kw:material)
    counts=tuple(tuple(zip(cells,x)) for x in ((1,1,1,1),(2,0,0,2)));labels=tuple((f.scope,q.key) for q in qs)
    rows=tuple(N(focus_counts=v,offer_counts=(v,),outcomes=tuple(any('care' in o.attained and oracle(f,m,dict(v),case.withdrawn,o.schedules[0]) for o in case.outcomes) for case in cases)) for v in counts)
    c80.read=lambda *a,**k:N(state='COMPLETE_BOUNDED_COMMON_COHORT_SUPPORT',witnesses=rows,labels=labels)
    for mm in (bug103,old103,new103):mm._project=lambda *a:tuple((v,(v,)) for v in counts)
    def run(m102,m103=None,cap=4096,revoke=False):
        req=m102.Request(c,pos,'distribution');ad=[req,c,pos,p,*qs,m];calls.clear();f.views=0
        if m103: req=m103.Request(req,'conditional');ad.append(req)
        if revoke:ad.remove(pos)
        out=(m103 or m102).read(study,req,admitted=ad,check_budget=cap)
        return (out.state,out.labels,tuple(asdict(l) for l in out.laws),out.packages,out.unresolved_pair,out.checks,len(calls)),f.views
    try:run(old102,bug103);raise AssertionError('inherited set/keys failure not reproduced')
    except AttributeError as e:assert "'set' object has no attribute 'keys'" in str(e)
    print('C103 exact inherited full-reader AttributeError reproduced; baseline comparison uses only minimal set-membership correction')
    for mm in ((old102,None,new102,None),(old102,old103,new102,new103)):
        for cap in (1,10,4096):
            a,va=run(mm[0],mm[1],cap);b,vb=run(mm[2],mm[3],cap);assert a==b
        if mm[1]:print(f'C103 material view checks {va} -> {vb}, full-reader logical checks {b[5]} unchanged')
        for m102,m103 in ((mm[0],mm[1]),(mm[2],mm[3])):
            try:run(m102,m103,revoke=True);raise AssertionError('revoked position accepted')
            except DiscoveryHold:pass
    print('actual C102 and C103 full read, generated upstream controlled boundaries: six budget/result comparisons, revocation refused')
if __name__=='__main__':staffing_court();reader_court()
