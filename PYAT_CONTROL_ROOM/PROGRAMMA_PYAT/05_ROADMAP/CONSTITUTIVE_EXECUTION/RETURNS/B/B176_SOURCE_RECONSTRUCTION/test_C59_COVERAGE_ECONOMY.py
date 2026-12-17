from dataclasses import replace
import pytest
from mastra.families import Held, match
from C35_TARGET_FAMILY import capture
from C41_PRACTICE_CHANGE import project_courses, Identity
from test_C49_COURSE_CONTINUATION import case
from test_C51_HISTORICAL_COVERAGE import mixed
from test_C54_CHOICE_INFORMATION import inquiry
from test_C42_RIVAL_CHANGE import candidate, menu


def evaluate(s,f,m,ad,c,quotient):
    c=replace(c,coverage_quotient=quotient)
    return project_courses(s,f,m,(c,),admitted=(*ad,c)).courses[0].research.coverage


def grades(coverage):
    return {r.signature:r.state for r in coverage.signatures}


def test_quotient_preserves_counterhistory_and_exact_information_classes():
    s,f,m,ad,c=mixed()
    a,b=(evaluate(s,f,m,ad,c,q) for q in (False,True))
    assert grades(a)==grades(b) and b.signatures[0].counterhistory
    assert b.states_checked<=a.states_checked
    s,f,m,ad,c,*_=inquiry()
    a,b=(evaluate(s,f,m,ad,c,q) for q in (False,True))
    assert grades(a)==grades(b)
    assert a.information==b.information
    assert b.states_checked<a.states_checked
    assert b.enumeration=='EXACT_CONTINUATION_EQUIVALENCE_CLASSES'


def test_quotient_covers_all_left_laws_without_enumerating_them():
    s,f,m,_,courses=case()
    # Historical ambiguity in the first arm only; the later law is exact.
    s[0].observations=(({'P':0},4),)
    a,b=m.premise.arms; a=replace(a,snapshot=capture(s[0])); p=replace(m.premise,arms=(a,b))
    old=candidate(a,'x',match(R=0)); same=candidate(b,'x',match(R=0)); diff=candidate(b,'y',match(R=1))
    m,ad=menu(p,((old,),(same,diff)),(Identity('x','x','SAME','admitted'),Identity('x','y','DISTINCT','admitted')))
    c=replace(courses[0],premise=p,coverage_budget=1024); ad=(*ad,c.model)
    full=evaluate(s,f,m,ad,c,False); compact=evaluate(s,f,m,ad,c,True)
    assert grades(full)==grades(compact)
    assert compact.states_checked<full.states_checked
    assert compact.states_checked<=16
    # A budget sufficient for the exact quotient need not suffice for the
    # brute force full-state traversal.
    small=replace(c,coverage_budget=compact.states_checked)
    with pytest.raises(Held,match='incomplete historical continuation coverage'):
        evaluate(s,f,m,ad,small,False)
    assert grades(evaluate(s,f,m,ad,small,True))==grades(full)
    print('full',full.states_checked,'quotient',compact.states_checked)


def test_quotient_keeps_material_alternative_and_multiple_new_bearers():
    from mastra.field import Field, Activity, Record
    from mastra.participation import Participation
    from test_C41_PRACTICE_CHANGE import joint
    s,f,m,_,courses=case(inactive=True)
    # Two new modeled bearers need the same A=0/R=0 cell; q may occupy
    # one of those slots. A cap of one would collapse opposite outcomes.
    counts=joint({(0,1,0):1,(0,0,0):2,(0,0,1):1})
    for study in s: study.observations=counts
    a,b=tuple(replace(a,snapshot=capture(study)) for a,study in zip(m.premise.arms,s))
    g=Field('site','two-new-bearers',2,{'hour':1},(
        Activity('work',1,('p',),'recorded work'),
        Activity('other',1,('q',),'recorded other'),
        Activity('visit',1,('u',),'historically absent visit'),
        Activity('train',2,('u','v'),'future joint practice',uses={'hour':1})))
    b=replace(b,record=Record(g.scope,1,(('work',True),('other',True),('visit',False)),'independent past'),
              model=replace(b.model,scope=g.scope))
    p=replace(m.premise,arms=(a,b)); f=(f[0],g)
    old=candidate(a,'x',match(R=0)); same=candidate(b,'x',match(R=0))
    m,ad=menu(p,((old,),(same,)),(Identity('x','x','SAME','admitted continuity'),))
    model=replace(b.model,axes=tuple((k,s[1].refs[k],s[1].meanings[k]) for k in ('A','R')),
                  links=tuple(Participation('train',r,match(A=0,R=0),'future explicit profile') for r in ('u','v')))
    c=replace(courses[0],premise=p,model=model,coverage_budget=64);ad=(*ad,model)
    full,compact=(evaluate(s,f,m,ad,c,q) for q in (False,True))
    assert grades(full)==grades(compact)
    assert compact.signatures[0].state=='SOME_PASTS_SUPPORT_CONTINUATION'
    assert compact.signatures[0].counterhistory
