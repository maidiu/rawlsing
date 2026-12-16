from dataclasses import replace
from itertools import combinations, product
from types import SimpleNamespace as N
import pytest
from C102_COHORT_DISTRIBUTION import LawSupport, Request as Distribution, _staffing
from C103_CONDITIONAL_COHORT import Request, Reading, _conditional_field, _project, evaluate
from C104_JOINT_INQUIRY import Inquiry, Question, Receipt, InquiryHold, _analyse
from test_C103_CONDITIONAL_COHORT import fixture


def setup():
    f,m,s,study=fixture();view,model=_conditional_field(f,m);scope=f.scope
    offers=(('A',),('B',),('A','B'));rows=_project(s,('A','B'),offers,10,100)
    supports=_staffing(study,view,model,s.basis,{a.name:a.states for a in s.axes},('A','B'),dict(rows[0][0]),(),100)
    schedules=(('work',),('work','care'),('work','second'))
    outcomes=tuple(N(attained=(k,),unresolved=keys) for k,keys in (('work',()),('care',('care',)),('care',('second',))))
    case=N(scope=scope,withdrawn=(),outcomes=outcomes);material=N(cases=(case,))
    laws=tuple(LawSupport(c,o,tuple((t,) if supports(dict(c),t) else () for t in schedules)) for c,o in rows)
    q=N(key='care',claims=('care',),minimum=1,withdrawn=())
    base=Request(Distribution(N(queries=(q,),prepared=N(intent=N(offers=offers))),None,'base'),'conditional')
    r=Reading(base,material,tuple((scope,(),k) for k in range(3)),((scope,view.scope,('care','second')),),laws,None,None,6,'COMPLETE_BOUNDED_CONDITIONAL_COHORT')
    qs=tuple(Question(k,'empirical',a,'independent offered observation') for k,a in zip(('A','B','AB'),offers))+tuple(Question(k,'access',(scope,k),'independent offered grant receipt') for k in ('care','second'))
    i=Inquiry(base,qs,'joint bounded inquiry');return r,i,(base,*qs,i)


def oracle(r,i,receipts=()):
    offers=i.base.base.comparison.prepared.intent.offers;unknown=tuple((scope,k) for scope,_,keys in r.views for k in keys)
    remaining=tuple(q for q in i.questions if q not in {v.question for v in receipts})
    rows=[]
    for j,law in enumerate(r.laws):
        for bits in product((False,True),repeat=len(unknown)):
            access=dict(zip(unknown,bits));d=tuple((*k,v) for k,v in access.items())
            def answer(q):return access[q.target] if q.kind=='access' else frozenset(law.offer_counts[offers.index(q.target)])
            if any(answer(v.question)!=(v.value if v.question.kind=='access' else frozenset(v.value)) for v in receipts):continue
            rows.append((tuple(answer(q) for q in remaining),tuple(x[0] for x in evaluate(r,j,d))))
    result=[]
    for n in range(len(remaining)+1):
        for p in combinations(range(len(remaining)),n):
            if any(set(s)<=set(p) for s in result):continue
            if all(x[1]==y[1] or any(x[0][k]!=y[0][k] for k in p) for x,y in combinations(rows,2)):result.append(p)
    return {tuple(remaining[k].key for k in p) for p in result}


def test_symbolic_inquiry_matches_exhaustive_joint_world_oracle():
    r,i,ad=setup();out=_analyse(r,i,(),admitted=ad)
    assert out.state=='COMPLETE_BOUNDED_JOINT_INQUIRY'
    assert set(out.packages)==oracle(r,i)=={('AB','care','second')}
    assert out.bounds==((True,True),(False,True),(False,True))
    assert out.query_bounds==((r.views[0][0],'care',False,True),)
    assert all(a.outcomes!=b.outcomes for a,b in out.counterexamples)
    assert out.selected is None and out.probability is None
    for n in range(len(i.questions)+1):
        for subset in combinations(i.questions,n):
            q=replace(i,questions=subset);x=_analyse(r,q,(),admitted=(*ad,q));expected=oracle(r,q)
            assert set(x.packages)==expected
            assert x.state==('COMPLETE_BOUNDED_JOINT_INQUIRY' if expected else 'COMPLETE_NO_SUFFICIENT_JOINT_OFFER')
    assert _analyse(r,i,(),admitted=ad,check_budget=1).state=='UNSEARCHED_COUNTEREXAMPLE_BUDGET'
    assert _analyse(r,i,(),admitted=ad,symbol_budget=1).packages is None


def test_admitted_receipt_contraction_without_access_issuance():
    r,i,ad=setup();j=next(k for k,l in enumerate(r.laws) if l.schedules[1])
    count=Receipt(i,i.questions[2],r.laws[j].offer_counts[2],'independent count source','exact projection')
    grant=Receipt(i,i.questions[3],True,'independent access source','exact conditional grant answer')
    deny=replace(grant,value=False)
    x=_analyse(r,i,(count,),admitted=(*ad,count));assert x.surviving_laws==(j,) and x.packages==(('care',),)
    y=_analyse(r,i,(count,grant),admitted=(*ad,count,grant));assert y.bounds==((True,True),(True,True),(False,False)) and y.packages==((),)
    z=_analyse(r,i,(count,deny),admitted=(*ad,count,deny));assert z.query_bounds[0][2:]==(False,False)
    assert set(z.packages)==oracle(r,i,(count,deny))
    g=_analyse(r,i,(grant,),admitted=(*ad,grant));assert set(g.packages)==oracle(r,i,(grant,))
    bad=replace(count,value=tuple((c,0) for c,_ in count.value));assert _analyse(r,i,(bad,),admitted=(*ad,bad)).state=='INCONSISTENT_EMPIRICAL_RECEIPTS'
    for rs,aa in (((count,),ad),((grant,deny),(*ad,grant,deny))):
        with pytest.raises(InquiryHold):_analyse(r,i,rs,admitted=aa)
    fake=replace(i.questions[3],target=(r.views[0][1],'care'));q=replace(i,questions=(fake,))
    with pytest.raises(InquiryHold):_analyse(r,q,(),admitted=(*ad,fake,q))
    malformed=replace(grant,value=1)
    with pytest.raises(InquiryHold):_analyse(r,i,(malformed,),admitted=(*ad,malformed))
    assert r.views[0][2]==('care','second') and len(r.laws)==2


def test_sufficient_observations_can_be_alternative_packages():
    r,i,ad=setup()
    # A separate offered projection with the same discriminating information,
    # retaining the exact distinct question identity and complete count table.
    intent=i.base.base.comparison.prepared.intent
    offers=(*intent.offers,('B','A'));c=i.base.base.comparison
    base=replace(i.base,base=replace(i.base.base,comparison=N(queries=c.queries,prepared=N(intent=N(offers=offers)))))
    laws=tuple(replace(l,offer_counts=(*l.offer_counts,tuple((tuple(reversed(cell)),n) for cell,n in l.offer_counts[2]))) for l in r.laws)
    r=replace(r,request=base,laws=laws);q=Question('BA','empirical',('B','A'),'independent alternate projection')
    i=replace(i,base=base,questions=(*i.questions,q));ad=(base,*i.questions,i)
    out=_analyse(r,i,(),admitted=ad);assert set(out.packages)==oracle(r,i)=={('AB','care','second'),('care','second','BA')}
    assert _analyse(r,i,(),admitted=ad,package_budget=1).state=='UNSEARCHED_PACKAGE_BUDGET'


def test_composed_joint_inquiry_replays_live_situated_correspondence():
    from C94_SITUATED_REPRODUCTION import receive
    from C80_COMMON_COHORT_CONTRAST import Query, Comparison
    from C104_JOINT_INQUIRY import read
    from test_C75_PARTICIPATION_BRIDGE import target
    from test_C100_INTERINSTITUTIONAL_PARTICIPATION import run
    study,_=target();_,p,ad=run(study,True)
    pos=receive(p.intent.derivation.search.courses,admitted=ad,withdrawals=p.intent.withdrawals,warrant='material inquiry')
    qs=tuple(Query(k,('work-care',),1,w,'same cohort question') for k,w in (('base',()),('withdrawn',('company',))))
    c=Comparison(p,qs,'one common law');base=Request(Distribution(c,pos,'joint material question'),'fixed constitution')
    questions=tuple(Question(k,'empirical',axes,'independent offered count') for k,axes in zip(('A','B','AB'),p.intent.offers))
    i=Inquiry(base,questions,'independent joint inquiry');ad=(*ad,pos,*qs,c,base.base,base,*questions,i)
    out=read(study,i,admitted=ad)
    assert out.state=='COMPLETE_BOUNDED_JOINT_INQUIRY' and out.packages==(('AB',),)
    r=Receipt(i,questions[2],out.conditional.laws[0].offer_counts[2],'independent projected receipt','exact bounded count')
    revised=read(study,i,admitted=(*ad,r),receipts=(r,))
    assert revised.packages==((),) and all(a==b for a,b in revised.bounds)
    with pytest.raises(InquiryHold):read(study,i,admitted=ad,receipts=(r,))
