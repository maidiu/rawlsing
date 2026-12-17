from dataclasses import replace
import pytest
from mastra.families import Held
from mastra.field import Field, Activity, Record
from mastra.horizon import DatedInquiry
from mastra.succession import Succession, identity
from mastra.participation import Participation
from C41_PRACTICE_CHANGE import project_courses, CourseContextScope, CourseContextInput, read_modeled_course_context
from C57_SUCCESSOR_COURSE import prepare_successor
from test_C53_CHOICE_COVERAGE import complementary


def dated(field,record):
    return DatedInquiry((field,),tuple((k,'office:'+k) for k in field.rules if k not in field.obligations),
                        (),'independent modeled institutional edition',(record,))


def successor_case(renew=True):
    s,f,m,ad,courses,choice=complementary()
    old=f[1]; record=m.premise.arms[1].record
    before=dated(old,record)
    acts=[Activity('new-train',3,('u','firm'),'successor training',uses={'new-hour':2},veto=('firm',)),
          Activity('public-service',3,('u',),'new independent provision',uses={'new-hour':1})]
    if renew: acts.insert(0,Activity('renew',2,('provider',),'independent renewal',yields={'new-hour':1}))
    # The new regime's opening simulated stock is not the actual old stock.
    new=Field('site','successor',3,{'new-hour':99},acts)
    rec=Record(new.scope,2,(),'prospective successor cut, no observed new decisions')
    after=dated(new,rec)
    change=Succession(identity(before),identity(after),(('train','new-train'),('care',None)),
                      (('new-hour','hour'),),(),'explicit practice retirement and unit-preserving account transfer')
    ad=(*ad,before,after,rec,change)
    p=prepare_successor(old,record,before,after,change,admitted=ad)
    members=[]
    for i,(act,c) in enumerate(zip(('new-train','public-service'),courses)):
        model=replace(c.model,scope=p.joined_scope,links=(replace(c.model.links[0],activity=act),))
        q=replace(c,model=model,demand=(act,),material=p)
        members.append(q);ad=(*ad,model,q)
    q=replace(choice,courses=tuple((key,member) for (key,_),member in zip(choice.courses,members)))
    return s,f,m,(*ad,p,q),tuple(members),q,p


def test_actual_owner_succession_conserves_past_and_builds_new_provision():
    s,f,m,ad,cs,q,p=successor_case()
    r=project_courses(s,f,m,(*cs,q),admitted=ad)
    assert r.historical.menu==m and r.historical.answers==()
    assert [x.research.coverage.signatures[0].state for x in r.courses]==[
        'SOME_PASTS_SUPPORT_CONTINUATION','SOME_PASTS_SUPPORT_CONTINUATION','EVERY_PAST_SUPPORTS_CONTINUATION']
    w=r.courses[0].research.alternatives[0].comparison
    assert {'new-train','renew'}<=w.continuation.route.activities
    assert 'train' not in w.continuation.route.activities and 'care' not in w.continuation.route.activities
    assert w.arms[1][1].occurred=={'work','other','reserve'}
    assert f[1].initial=={'hour':1}
    assert p.derived_record.decisions==m.premise.arms[1].record.decisions
    scope=CourseContextScope('institutional succession',m,(('local menu',q),))
    view=read_modeled_course_context(CourseContextInput(scope,s,f,(*ad,scope)))
    assert view['courses'][0]['material_basis']['joined_scope_hash']==p.joined_scope[3]
    assert view['crosswalk'] is None and view['actor_state_transition'] is None


def test_successor_simulated_opening_stock_does_not_pay_course_and_old_scope_refuses():
    s,f,m,ad,cs,q,p=successor_case(renew=False)
    r=project_courses(s,f,m,(*cs,q),admitted=ad)
    assert r.courses[0].state=='NO_COMPATIBLE_CONTINUATION'
    assert r.courses[1].research.coverage.signatures[0].state=='SOME_PASTS_SUPPORT_CONTINUATION'
    assert r.courses[2].research.coverage.signatures[0].state=='SOME_PASTS_SUPPORT_CONTINUATION'
    wrong=replace(cs[0],demand=('train',))
    with pytest.raises(Held,match='unbound prospective activity'):
        project_courses(s,f,m,(wrong,),admitted=(*ad,wrong))
    with pytest.raises(Held,match='independent prepared succession'):
        project_courses(s,f,m,(q,),admitted=tuple(x for x in ad if x!=p))
    # An independently observed later event must go through a new historical
    # premise; a course inquiry cannot silently append it to the old record.
    newrec=replace(p.after.records[0],decisions=(('public-service',True),),through=3)
    after=replace(p.after,records=(newrec,));change=replace(p.change,after=identity(after))
    with pytest.raises(Held,match='intervening observation'):
        prepare_successor(f[1],m.premise.arms[1].record,p.before,after,change,
                          admitted=(*ad,newrec,after,change))


def test_actual_owner_refuses_successor_that_erases_compatible_past():
    f=Field('site','old',2,{'hour':1},(
        Activity('gain',1,('provider',),'possible past renewal',yields={'hour':1}),
        Activity('old-course',2,('p',),'optional old course',uses={'hour':1})))
    r=Record(f.scope,1,(),'partial independent past')
    g=Field('site','new',2,{'hour':2},(
        Activity('obligation',2,('p',),'new obligation',uses={'hour':2}),),committed=('obligation',))
    s=Record(g.scope,2,(),'no intervening observed decisions')
    before,after=dated(f,r),dated(g,s)
    change=Succession(identity(before),identity(after),(('old-course',None),),
                      (('hour','hour'),),(),'independent successor rule')
    with pytest.raises(Held,match='lost compatible past'):
        prepare_successor(f,r,before,after,change,admitted=(r,s,before,after,change))
