"""Actual C103/C104 pre/post source, generated conditional readings, native C solver."""
import itertools as it
import random, statistics, sys, time, types
from dataclasses import replace
from types import SimpleNamespace as N
import C103_preimage as old103
import C103_CONDITIONAL_COHORT as new103
import C104_preimage as old104
import C104_JOINT_INQUIRY as new104
from C102_COHORT_DISTRIBUTION import Request as Distribution, LawSupport
from minimal_hits_excerpt import minimal_hits
import z3_adapter as z
sys.modules['z3']=z
old104.Conditional=old103.Request;old104.ConditionalReading=old103.Reading
old104.evaluate=old103.evaluate;old104.query_bounds=old103.query_bounds
class Held(Exception):pass

def module(name,**kw):
    m=types.ModuleType(name);m.__dict__.update(kw);sys.modules[name]=m
module('mastra');module('mastra.field',minimal_hits=minimal_hits);module('mastra.families',Held=Held)
def _check(solver,*args):
    result=solver.check(*args)
    if result==z.unknown:raise Held(solver.reason_unknown())
    return result
module('mastra.participation',_check=_check)

def baseline(r,indices,decisions):
    rows=tuple(old103.evaluate(r,j,decisions) for j in indices)
    qr=tuple(old103.query_bounds(r,j,decisions) for j in indices)
    return (tuple((all(x[0] for x in col),any(x[1] for x in col)) for col in zip(*rows)),
            tuple((col[0][0],col[0][1],all(x[2] for x in col),any(x[3] for x in col)) for col in zip(*qr)))

def fixture(seed,nlaws=8,nscopes=3,withdrawals=2,per_case=6,nqueries=8):
    rng=random.Random(seed);views=tuple((('scope',s),('hypothetical',s),('a','b','c')) for s in range(nscopes))
    ws=tuple(() if j==0 else ('w',j) for j in range(withdrawals))
    cases=tuple(N(scope=scope,withdrawn=w,outcomes=tuple(N(attained=tuple(k for k in range(8) if rng.randrange(2)),unresolved=tuple(k for k in keys if rng.randrange(2))) for _ in range(per_case))) for scope,_,keys in views for w in ws)
    labels=tuple((case.scope,case.withdrawn,k) for case in cases for k in range(len(case.outcomes)))
    queries=tuple(N(key=str(j),withdrawn=ws[j%withdrawals],minimum=1+j%4,claims=tuple(rng.sample(range(8),4))) for j in range(nqueries))
    c=N(queries=queries,prepared=N(intent=N(offers=())))
    request=old103.Request(Distribution(c,None,'base'),'conditional')
    laws=tuple(LawSupport((),(),tuple((('schedule',str(i)),) if rng.randrange(3) else () for i in labels)) for _ in range(nlaws))
    return old103.Reading(request,N(cases=cases),labels,views,laws,None,None,0,'COMPLETE_BOUNDED_CONDITIONAL_COHORT')

def promote(r):return new103.Reading(new103.Request(r.request.base,r.request.warrant),r.material,r.labels,r.views,r.laws,r.packages,r.unresolved_pair,r.checks,r.state)

def aggregation():
    rng=random.Random(71);checks=0
    for seed in range(100):
        r=fixture(seed,nlaws=1+seed%10,nscopes=1+seed%3,withdrawals=1+seed%3,per_case=seed%7,nqueries=1+seed%9);s=promote(r)
        for _ in range(5):
            indices=tuple(j for j in range(len(r.laws)) if rng.randrange(2)) or (0,)
            d=tuple((scope,k,rng.choice((False,True))) for scope,_,keys in r.views for k in keys if rng.randrange(2))
            assert baseline(r,indices,d)==new103.aggregate_bounds(s,indices,d);checks+=1
    r=fixture(75,nlaws=512,nscopes=8,withdrawals=3,per_case=24,nqueries=18);s=promote(r);indices=tuple(range(len(r.laws)));d=((r.views[0][0],'a',True),)
    ts=[[],[]]
    for _ in range(3):
        t=time.perf_counter();a=baseline(r,indices,d);ts[0].append(time.perf_counter()-t)
        t=time.perf_counter();b=new103.aggregate_bounds(s,indices,d);ts[1].append(time.perf_counter()-t);assert a==b
    print(f'{checks} aggregate differential courts; 512 laws/576 outcomes/144 thresholds median {statistics.median(ts[0]):.6f} -> {statistics.median(ts[1]):.6f}s (including mask compilation)')
    scope=('original',);c=N(queries=(N(key='q',withdrawn=(),claims=('care',),minimum=1),),prepared=N(intent=N(offers=())))
    req=new103.Request(Distribution(c,None,'base'),'conditional');case=N(scope=scope,withdrawn=(),outcomes=(N(attained=('care',),unresolved=()),N(attained=('care',),unresolved=())))
    r=new103.Reading(req,N(cases=(case,)),((scope,(),0),(scope,(),1)),((scope,('hyp',),('a',)),),(LawSupport((),(),((('x',),),())),LawSupport((),(),((),(('y',),)))),None,None,0,'COMPLETE_BOUNDED_CONDITIONAL_COHORT')
    assert new103.aggregate_bounds(r,(0,1))==(((False,True),(False,True)),((scope,'q',True,True),))
    bad=(((),()),((True,),()),((0,),((scope,'a',1),)),((0,),((scope,'a',True),(scope,'a',False))),((0,),((('hyp',),'a',True),)))
    for ids,d in bad:
        try:new103.aggregate_bounds(r,ids,d);raise AssertionError('malformed access/law accepted')
        except ValueError:pass
    print('robust threshold via different outcomes preserved; 5 malformed law/access cases refused')

def symbolic_fixture(m103,m104):
    scope=('original',);offers=(('A',),('B',),('A','B'))
    q=N(key='care',claims=('care',),minimum=1,withdrawn=())
    base=m103.Request(Distribution(N(queries=(q,),prepared=N(intent=N(offers=offers))),None,'base'),'conditional')
    os=(N(attained=('work',),unresolved=()),N(attained=('care',),unresolved=('care',)),N(attained=('care',),unresolved=('second',)))
    case=N(scope=scope,withdrawn=(),outcomes=os);material=N(cases=(case,));marg=(((0,),1),((1,),1));joint_a=(((0,0),1),((1,1),1));joint_b=(((0,1),1),((1,0),1))
    laws=(LawSupport(joint_a,(marg,marg,joint_a),((('work',),),(('work','care'),),())),LawSupport(joint_b,(marg,marg,joint_b),((('work',),),(),(('work','second'),))))
    r=m103.Reading(base,material,tuple((scope,(),k) for k in range(3)),((scope,('hyp',),('care','second')),),laws,None,None,6,'COMPLETE_BOUNDED_CONDITIONAL_COHORT')
    qs=tuple(m104.Question(k,'empirical',a,'warrant') for k,a in zip(('A','B','AB'),offers))+tuple(m104.Question(k,'access',(scope,k),'warrant') for k in ('care','second'))
    return r,m104.Inquiry(base,qs,'joint inquiry')

def oracle(r,i,receipts,m103):
    offers=i.base.base.comparison.prepared.intent.offers;unknown=tuple((s,k) for s,_,ks in r.views for k in ks)
    remaining=tuple(q for q in i.questions if q not in tuple(v.question for v in receipts));rows=[]
    for j,law in enumerate(r.laws):
        for bits in it.product((False,True),repeat=len(unknown)):
            access=dict(zip(unknown,bits));d=tuple((*k,v) for k,v in access.items())
            def answer(q):return access[q.target] if q.kind=='access' else frozenset(law.offer_counts[offers.index(q.target)])
            if any(answer(v.question)!=(v.value if v.question.kind=='access' else frozenset(v.value)) for v in receipts):continue
            rows.append((tuple(answer(q) for q in remaining),tuple(x[0] for x in m103.evaluate(r,j,d))))
    result=[]
    for n in range(len(remaining)+1):
        for p in it.combinations(range(len(remaining)),n):
            if any(set(s)<=set(p) for s in result):continue
            if all(x[1]==y[1] or any(x[0][k]!=y[0][k] for k in p) for x,y in it.combinations(rows,2)):result.append(p)
    return {tuple(remaining[k].key for k in p) for p in result}

def verify_symbolic(m103,m104):
    r,i=symbolic_fixture(m103,m104);ad=(i.base,*i.questions,i)
    for n in range(6):
        for qs in it.combinations(i.questions,n):
            q=replace(i,questions=qs);x=m104._analyse(r,q,(),admitted=(*ad,q));expected=oracle(r,q,(),m103)
            assert set(x.packages)==expected and x.state==('COMPLETE_BOUNDED_JOINT_INQUIRY' if expected else 'COMPLETE_NO_SUFFICIENT_JOINT_OFFER')
            assert x.bounds==((True,True),(False,True),(False,True)) and x.query_bounds==((r.views[0][0],'care',False,True),)
    count=m104.Receipt(i,i.questions[2],r.laws[0].offer_counts[2],'source','projection');grant=m104.Receipt(i,i.questions[3],True,'source','grant');deny=replace(grant,value=False)
    for receipts in ((count,),(grant,),(count,grant),(count,deny)):
        x=m104._analyse(r,i,receipts,admitted=(*ad,*receipts));assert set(x.packages)==oracle(r,i,receipts,m103)
    assert m104._analyse(r,i,(count,grant),admitted=(*ad,count,grant)).bounds==((True,True),(True,True),(False,False))
    assert m104._analyse(r,i,(count,deny),admitted=(*ad,count,deny)).query_bounds[0][2:]==(False,False)
    bad=replace(count,value=tuple((c,0) for c,_ in count.value));assert m104._analyse(r,i,(bad,),admitted=(*ad,bad)).state=='INCONSISTENT_EMPIRICAL_RECEIPTS'
    assert m104._analyse(r,i,(),admitted=ad,symbol_budget=1).state=='UNSEARCHED_SYMBOL_BUDGET'
    assert m104._analyse(r,i,(),admitted=ad,check_budget=1).state=='UNSEARCHED_COUNTEREXAMPLE_BUDGET'
    for receipts,aa in (((count,),ad),((grant,deny),(*ad,grant,deny))):
        try:m104._analyse(r,i,receipts,admitted=aa);raise AssertionError('invalid receipt accepted')
        except m104.InquiryHold:pass
    return 32

if __name__=='__main__':
    aggregation();a=verify_symbolic(old103,old104);b=verify_symbolic(new103,new104)
    print(f'actual C104 pre/post with native libz3: {a}+{b} question subsets match exhaustive oracle; receipt contraction, inconsistent counts, budget holds and unauthorized/duplicate receipt refusals')
