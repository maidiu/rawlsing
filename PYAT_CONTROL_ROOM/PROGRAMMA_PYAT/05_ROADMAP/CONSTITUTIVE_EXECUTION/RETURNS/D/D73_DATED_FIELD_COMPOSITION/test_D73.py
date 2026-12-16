"""Joined generated Field -> C101R -> C103 -> C104, actual finite law and assignment functions."""
import sys, types, itertools as it, time, statistics, random
from dataclasses import dataclass, replace
from fractions import Fraction as F
from types import SimpleNamespace as N
import z3_adapter as z
sys.modules['z3']=z

def module(name,**kw):
    m=types.ModuleType(name);m.__dict__.update(kw);sys.modules[name]=m;return m
module('mastra')
import families_excerpt as families
sys.modules['mastra.families']=families
import field_preimage as old
import field_candidate as new
sys.modules['mastra.field']=new
import participation_excerpt as participation
sys.modules['mastra.participation']=participation
class DiscoveryHold(Exception):pass
class PositionIntent(N):pass
@dataclass(frozen=True)
class Claim:
    key:str
    bearer:str
    alternatives:tuple
class Prepared(N):pass
class Situated(N):pass
class Comparison(N):pass
class Query(N):pass
module('C67_MATERIAL_DISCOVERY',DiscoveryHold=DiscoveryHold,_nat=lambda n:type(n)is int and n>=0)
module('C73_RELATIONAL_POSITIONS',PositionIntent=PositionIntent,Claim=Claim)
module('C97_SITUATED_PARTICIPATION',Prepared=Situated)
module('C94_SITUATED_REPRODUCTION',verify=lambda *a,**kw:None,dependencies=lambda d:())
module('C70_CONSTITUTIVE_RECIPIENT',_root_fields=lambda terminal,admitted,limits:terminal)
import C80_COMMON_COHORT_CONTRAST as c80
c80.Comparison=Comparison;c80.Query=Query
import C101R_JOINT_DISTRIBUTION as c101
import C102_COHORT_DISTRIBUTION as c102
import C103_CONDITIONAL_COHORT as c103
import C104_JOINT_INQUIRY as c104

@dataclass(frozen=True)
class Model:
    basis:object
    scope:tuple
    axes:tuple
    links:tuple
    source:str='generated independent correspondence'

def field_fixture(m):
    A=m.Activity
    acts=(A('work',0,('worker',),'work source',uses={'hours':1},yields={'token':1},burdens={'worker':1}),
          A('care',1,('worker',),'care source',uses={'token':1},requires={'token':1},burdens={'worker':2},veto=('boss',),admitted=None),
          A('second',1,('other',),'second source',uses={'hours':1},burdens={'other':1},admitted=False,admission_known_at=3),
          A('denied',1,('other',),'denied source',uses={'hours':1},admitted=False))
    return m.Field('site','edition',2,{'hours':2,'token':0},acts,committed=('work',))

def prepare_fixture(m):
    f=field_fixture(m);basis=families.Basis('target','time','measure','alignment',('frame',2));domains={'A':(0,1),'B':(0,1)}
    bounds=tuple(families.Bound(basis,'margin '+a,families.match(**{a:1}),F(1,2),F(1,2)) for a in domains)
    study=N(_roles=lambda a:None,refs={'A':'refA','B':'refB'},meanings={'A':'meaningA','B':'meaningB'})
    def link(k,b,a):return N(activity=k,bearer=b,source='profile source',profile=families.match(**{a:1}))
    model=Model(basis,f.scope,(('A','refA','meaningA'),('B','refB','meaningB')),(link('work','worker','A'),link('care','worker','B'),link('second','other','B')))
    claims=(Claim('care','worker',(('work','care'),)),Claim('second','other',(('second',),)))
    ws=((),('boss',));term=(((f,None,None,('origin',)),),{'boss'});courses='generated derived courses'
    snapshot=N(axes=tuple(N(name=a,states=vs) for a,vs in domains.items()),basis=basis,bounds=bounds)
    offers=(('A',),('B',),('A','B'))
    intent=N(derivation=Situated(search=N(courses=courses)),joined=term,claims=claims,withdrawals=ws,snapshot=snapshot,offers=offers)
    p=Prepared(intent=intent);pos=PositionIntent(terminal=term,claims=claims,withdrawals=ws,derivation=courses,warrant='position')
    qs=tuple(Query(key=f'q{j}',claims=('care',),minimum=1,withdrawn=w,warrant='threshold') for j,w in enumerate(ws));comp=Comparison(prepared=p,queries=qs,warrant='comparison')
    prep_calls=[]
    def prep(*args):prep_calls.append(1);return p,((N(field=f,origins=('origin',)),model),)
    module('C75_PARTICIPATION_BRIDGE',Prepared=Prepared,_prepare=prep)
    dist=c102.Request(comp,pos,'distribution');base=c103.Request(dist,'conditional')
    questions=tuple(c104.Question(k,'empirical',a,'offered margin') for k,a in zip(('A','B','AB'),offers))+tuple(c104.Question(k,'access',(f.scope,k),'offered access question') for k in ('care','second'))
    inquiry=c104.Inquiry(base,questions,'joint inquiry')
    ad=(p,pos,*qs,comp,model,dist,base,*questions,inquiry)
    return f,study,inquiry,ad,prep_calls

def oracle(r,i,receipts):
    offers=i.base.base.comparison.prepared.intent.offers;unknown=tuple((s,k) for s,_,ks in r.views for k in ks)
    remaining=tuple(q for q in i.questions if q not in tuple(v.question for v in receipts));rows=[]
    for j,law in enumerate(r.laws):
        for bits in it.product((False,True),repeat=len(unknown)):
            access=dict(zip(unknown,bits));d=tuple((*k,v) for k,v in access.items())
            def answer(q):return access[q.target] if q.kind=='access' else frozenset(law.offer_counts[offers.index(q.target)])
            if any(answer(v.question)!=(v.value if v.question.kind=='access' else frozenset(v.value)) for v in receipts):continue
            rows.append((tuple(answer(q) for q in remaining),tuple(x[0] for x in c103.evaluate(r,j,d))))
    result=[]
    for n in range(len(remaining)+1):
        for p in it.combinations(range(len(remaining)),n):
            if any(set(s)<=set(p) for s in result):continue
            if all(x[1]==y[1] or any(x[0][k]!=y[0][k] for k in p) for x,y in it.combinations(rows,2)):result.append(p)
    return {tuple(remaining[k].key for k in p) for p in result}

def joined(m):
    sys.modules['mastra.field']=m
    f,study,i,ad,calls=prepare_fixture(m)
    r=c104.read(study,i,admitted=ad)
    assert r.state=='COMPLETE_BOUNDED_JOINT_INQUIRY',r.state
    assert set(r.packages)==oracle(r.conditional,i,())
    assert len(r.conditional.laws)==2 and f.unknown=={'care','second'}
    assert r.conditional.views[0][0]==f.scope and r.conditional.views[0][1]!=f.scope
    assert all('denied' not in schedule for case in r.conditional.material.cases for o in case.outcomes for schedule in o.schedules)
    assert all('care' not in schedule for case in r.conditional.material.cases if case.withdrawn for o in case.outcomes for schedule in o.schedules)
    assert all(o.unresolved==tuple(sorted(set(s)&f.unknown)) for case in r.conditional.material.cases for o in case.outcomes for s in o.schedules)
    # Compare material schedules independently against the explicit stock/control rules.
    for case in r.conditional.material.cases:
        expected={tuple(sorted(('work',)+s)) for n in range(3) for s in it.combinations(('care','second'),n) if not(case.withdrawn and 'care' in s)}
        assert {s for o in case.outcomes for s in o.schedules}==expected
    # Same-bearer care needs A and B; separate second bearer needs its own B cell.
    for law in r.conditional.laws:
        counts=dict(law.focus_counts);aligned=counts[(1,1)]==1
        for case in r.conditional.material.cases:
            for o in case.outcomes:
                k=r.conditional.labels.index((case.scope,case.withdrawn,case.outcomes.index(o)))
                expected=tuple(s for s in o.schedules if ('care' not in s or aligned) and ('second' not in s or not aligned))
                assert law.schedules[k]==expected,(law.focus_counts,o,law.schedules[k],expected)
    j=next(j for j,l in enumerate(r.conditional.laws) if dict(l.focus_counts)[(1,1)]==1)
    count=c104.Receipt(i,i.questions[2],r.conditional.laws[j].offer_counts[2],'count source','receipt')
    grant=c104.Receipt(i,i.questions[3],True,'access source','receipt')
    deny=replace(grant,value=False)
    for receipts in ((count,), (count,grant), (count,deny)):
        x=c104.read(study,i,admitted=(*ad,*receipts),receipts=receipts)
        assert set(x.packages)==oracle(x.conditional,i,receipts)
        assert x.state=='COMPLETE_BOUNDED_JOINT_INQUIRY'
        if len(receipts)==2:assert x.packages==((),) and all(a==b for a,b in x.bounds)
    for limits in ({'schedule_budget':1},{'table_budget':1},{'check_budget':1}):
        x=c104.read(study,i,admitted=ad,conditional_limits=limits)
        assert x.state=='UNSEARCHED_CONDITIONAL_SUPPORT',x.state
    try:c104.read(study,i,admitted=ad,receipts=(count,));raise AssertionError('unadmitted receipt accepted')
    except c104.InquiryHold:pass
    try:c104.read(study,i,admitted=tuple(x for x in ad if x is not i.base.base.position));raise AssertionError('missing position accepted')
    except DiscoveryHold:pass
    assert f.unknown=={'care','second'} and f.scope==r.conditional.views[0][0]
    print(f'{m.__name__}: {len(r.conditional.laws)} compatible laws, {len(r.conditional.labels)} exact outcome groups, {r.conditional.checks} logical staffing checks; joint packages {r.packages}; 3 receipt contractions, 3 budget holds, 2 admission refusals')
    return r.packages,r.bounds,r.query_bounds,tuple(sorted((l.focus_counts,l.schedules) for l in r.conditional.laws))

def construction_court():
    rng=random.Random(73);n=0
    for seed in range(20):
        acts=tuple(old.Activity(str(i),rng.randrange(4),('person',),'source',uses={f'r{rng.randrange(3)}':rng.randrange(2)},yields={f'r{rng.randrange(3)}':rng.randrange(2)},requires={f'r{rng.randrange(3)}':rng.randrange(2)},admitted=None if i%3==0 else True) for i in range(5))
        def make(m):return m.Field('s','e',4,{f'r{k}':2 for k in range(3)},tuple(m.Activity(**vars(a)) for a in acts))
        a,b=make(old),make(new)
        assert a.scope==b.scope and a.unknown==b.unknown
        assert tuple(map(str,a.solver.assertions()))==tuple(map(str,b.solver.assertions()))
        assert tuple((t,r,str(x)) for t,r,x in a._updates)==tuple((t,r,str(x)) for t,r,x in b._updates)
        for bits in it.product((False,True),repeat=5):
            assert a._sat(*(x==v for x,v in zip(a.choices.values(),bits)))==b._sat(*(x==v for x,v in zip(b.choices.values(),bits)));n+=1
    print(f'{n} exact schedule comparisons; identical ordered constraint and balance expressions for 20 generated fields')
    # Many dates and sparse resources. No resource consumption required in this workload.
    times=[[],[]]
    for _ in range(3):
        for j,m in enumerate((old,new)):
            acts=tuple(m.Activity(str(i),i,('person',),'source',admitted=False) for i in range(3000))
            t=time.perf_counter();f=m.Field('s','e',3000,{},acts);times[j].append(time.perf_counter()-t)
            assert not f.unknown and len(f.rules)==3000
    print(f'3000 dated activities, 3 trials: median {statistics.median(times[0]):.6f} -> {statistics.median(times[1]):.6f}s')

if __name__=='__main__':
    a=joined(old);b=joined(new);assert a==b
    construction_court()
