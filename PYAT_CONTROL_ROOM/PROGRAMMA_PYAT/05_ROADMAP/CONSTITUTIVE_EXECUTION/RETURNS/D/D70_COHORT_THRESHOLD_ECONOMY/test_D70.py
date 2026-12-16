"""Differential actual C102 projection/read, controlled upstream test seams."""
import dataclasses as dc
import itertools
import random
import statistics
import sys
import time
import types
import preimage as old
import C102_COHORT_DISTRIBUTION as new
import C80_COMMON_COHORT_CONTRAST as c80
from minimal_hits_excerpt import minimal_hits


def baseline_threshold(labels,outcomes,cohort_labels,queries,schedules):
    return tuple(any(bool(kept) and len(set(queries[key].claims)&set(outcome.attained))>=queries[key].minimum
        for (sc,w,_),kept,outcome in zip(labels,schedules,outcomes)
        if sc==scope and w==queries[key].withdrawn) for scope,key in cohort_labels)


def data(seed, n=24, width=16):
    rng=random.Random(seed)
    return tuple(new.LawSupport((i,),tuple((rng.randrange(3),) for _ in range(4)),
        tuple(((f'activity-{rng.randrange(4)}',),) if rng.randrange(2) else () for _ in range(width))) for i in range(n))


def inquiry_court():
    offers=tuple((str(i),) for i in range(4)); checked=0
    for seed in range(100):
        laws=data(seed, n=seed%21, width=seed%11)
        for budget in (0,1,7,10000):
            for package_budget in (1,100):
                assert old._inquiry(laws,offers,budget,package_budget,minimal_hits)==new._inquiry(laws,offers,budget,package_budget,minimal_hits)
                checked+=1
    # Long run of equal availability, different underlying schedules. Original
    # pair budget counts only differing availability and first conflict retains indices.
    laws=tuple(new.LawSupport((i,),((i%2,),),((('x'+str(i),),),)*64) for i in range(1400))
    times=[[],[]]
    for _ in range(3):
        for j,m in enumerate((old,new)):
            start=time.perf_counter();result=m._inquiry(laws,(('A',),),1,100,minimal_hits);times[j].append(time.perf_counter()-start)
            assert result==('COMPLETE_BOUNDED_COHORT_DISTRIBUTION',((),),None)
    print(f'{checked} inquiry differential courts; equal-vector 1400 laws/64 outcomes median {statistics.median(times[0]):.6f} -> {statistics.median(times[1]):.6f}s')


def threshold_fixture(scopes,withdrawals,per_case,qs,seed):
    rng=random.Random(seed);N=types.SimpleNamespace
    labels=tuple((s,w,k) for s in range(scopes) for w in range(withdrawals) for k in range(per_case))
    outcomes=tuple(N(attained=tuple(c for c in range(8) if rng.randrange(2))) for _ in labels)
    queries={j:N(claims=tuple(rng.sample(range(8),rng.randrange(1,9))),minimum=rng.randrange(1,9),withdrawn=j%withdrawals) for j in range(qs)}
    cohort_labels=tuple((s,q) for s in range(scopes) for q in queries)
    return labels,outcomes,cohort_labels,queries


def threshold_court():
    rng=random.Random(701);checked=0
    for seed in range(100):
        args=threshold_fixture(1+seed%3,1+seed%2,1+seed%7,1+seed%9,seed)
        masks=new._threshold_masks(*args)
        for _ in range(5):
            ss=tuple((('x',),) if rng.randrange(3)==0 else () for _ in args[0]);assert baseline_threshold(*args,ss)==new._threshold_answers(masks,ss);checked+=1
    args=threshold_fixture(8,4,32,16,991);ss=tuple(tuple((('x',),) if rng.randrange(7)==0 else () for _ in args[0]) for _ in range(100))
    times=[[],[]]
    for _ in range(3):
        st=time.perf_counter();a=tuple(baseline_threshold(*args,s) for s in ss);times[0].append(time.perf_counter()-st)
        st=time.perf_counter();masks=new._threshold_masks(*args);b=tuple(new._threshold_answers(masks,s) for s in ss);times[1].append(time.perf_counter()-st);assert a==b
    print(f'{checked} threshold differential courts; 100 laws/1024 material labels/128 thresholds median {statistics.median(times[0]):.6f} -> {statistics.median(times[1]):.6f}s (including mask build)')


def module(name,**kw):
    obj=types.ModuleType(name);obj.__dict__.update(kw);sys.modules[name]=obj;return obj


def read_court():
    N=types.SimpleNamespace
    class DiscoveryHold(Exception):pass
    class Held(Exception):pass
    class PositionIntent(N):pass
    class Prepared(N):pass
    class Situated(N):pass
    class Comparison(N):pass
    module('C67_MATERIAL_DISCOVERY',DiscoveryHold=DiscoveryHold,_nat=lambda n:type(n)is int and n>=0)
    module('C73_RELATIONAL_POSITIONS',PositionIntent=PositionIntent)
    module('C97_SITUATED_PARTICIPATION',Prepared=Situated)
    module('mastra');module('mastra.families',Held=Held);module('mastra.field',minimal_hits=minimal_hits)
    scopes=('one','two');withdrawals=((),('boss',));claims=('care','work');courses='exact course'
    snapshot=N(axes=(N(name='A',states=(0,1)),),basis='finite')
    intent=N(derivation=Situated(search=N(courses=courses)),joined='world',claims=claims,withdrawals=withdrawals,snapshot=snapshot,offers=(('A',),))
    p=Prepared(intent=intent);pos=PositionIntent(terminal='world',claims=claims,withdrawals=withdrawals,derivation=courses)
    queries=(N(key='care',claims=('care',),minimum=1,withdrawn=()),N(key='work',claims=('work',),minimum=1,withdrawn=('boss',)))
    c=Comparison(prepared=p,queries=queries);models=tuple(N(axes=(('A','r','m'),),identity=s) for s in scopes)
    pairs=tuple((N(field=N(scope=s,unknown=set()),origins=(s,)),m) for s,m in zip(scopes,models))
    live_calls=[];staff_calls=[]
    def prep(study,i,ad,limits):live_calls.append(1);return p,pairs
    module('C75_PARTICIPATION_BRIDGE',Prepared=Prepared,_prepare=prep)
    cases=tuple(N(scope=s,withdrawn=w,origins=(s,),outcomes=(N(attained=(),schedules=((),)),N(attained=(('work',) if w else ('care',)),schedules=(('job',),)))) for s in scopes for w in withdrawals)
    material=N(state='COMPLETE_BOUNDED_JOINT_DISTRIBUTION',cases=cases)
    module('C101R_JOINT_DISTRIBUTION',read=lambda *a,**k:material)
    def support(study,field,model,basis,domains,focus,cells,w,cap):
        def check(counts,schedule):staff_calls.append(1);return not schedule or counts[(1,)]>0
        return check
    for m in (old,new):m._staffing=support
    labels=tuple((s,q.key) for s in scopes for q in queries)
    witnesses=tuple(N(focus_counts=(((0,),1-v),((1,),v)),offer_counts=((v,),),outcomes=(bool(v),)*len(labels)) for v in (0,1,1))
    cohort=N(state='COMPLETE_BOUNDED_COMMON_COHORT_SUPPORT',witnesses=witnesses,labels=labels)
    c80.Comparison=Comparison;c80.read=lambda *a,**k:cohort
    def read(m,**kw):
        req=m.Request(c,pos,'warrant');ad=[req,c,pos,p,*queries,*models];live_calls.clear();staff_calls.clear()
        if kw.pop('revoke',False):ad.remove(pos)
        result=m.read('study',req,admitted=ad,**kw)
        return (result.material,result.labels,tuple(dc.asdict(l) for l in result.laws),result.packages,result.unresolved_pair,result.checks,result.state,result.selected,result.probability,len(live_calls),len(staff_calls))
    for cap in range(1,18):assert read(old,check_budget=cap)==read(new,check_budget=cap)
    assert read(old)==read(new)
    for m in (old,new):
        try:read(m,revoke=True);raise AssertionError('revocation accepted')
        except DiscoveryHold:pass
    witnesses[1].outcomes=(False,)*len(labels)
    for m in (old,new):
        try:read(m);raise AssertionError('contradiction accepted')
        except DiscoveryHold as e:assert 'contradicts' in str(e)
    print('full C102 read controlled-boundary parity: 18 cases, admission refusal, threshold contradiction refusal; live and staffing calls unchanged')

if __name__=='__main__':
    inquiry_court();threshold_court();read_court()
