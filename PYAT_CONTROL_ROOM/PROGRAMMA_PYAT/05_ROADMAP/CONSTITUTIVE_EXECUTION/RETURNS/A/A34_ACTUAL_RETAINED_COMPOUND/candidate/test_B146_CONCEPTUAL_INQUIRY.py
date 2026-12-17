import pytest
from B146_CONCEPTUAL_INQUIRY import qualify,archive_reason,MISSING,BUDGET
from B132_RESEARCH_PORTFOLIO import planning,selection,family,index

D={'X':('a','b','c'),'Y':('a','b','c'),'W':('a','b'),'P':('a','b','c'),'Q':('a','b')}
S=('X','Y','P');O=('X','W','Y','P')
R=dict(status=MISSING,concept='livelihood',definition_digest='d',scope=list(S))

def current(offers=(O,),panels=(('X','Y'),('X','P'),('Y','P')),budget=8192):
    return dict(domains=D,cell_budget=budget,offers=offers,panels=[dict(id=str(i),axes=p) for i,p in enumerate(panels)],evaluation_options=str(budget))

def record(n,*,parent=None,assessment=None,retrospective=None):
    a=dict(id=str(n),status='PREDICTION_SURVIVES',claims=[])
    return dict(id=str(n),parent=parent,cut='c',active=[dict(id=str(n),operational_signature=str(n),name=str(n),account='account')],assessment=assessment or dict(cut='c',focus=['X'],rivals=[a],request=None),retrospective=retrospective,offered_scopes=[],source_pin_ids=['0','1','2'],evaluation_options='8192')

def test_resolved_prediction_separate_diagnostic_request():
    a=record(1)['assessment'];b=qualify(a,[R],current())
    assert all(b[k]==v for k,v in a.items()) and b['request'] is None
    assert selection(b,[])==dict(kind='CONCEPT_ACTIVE',request=list(O),concept='livelihood',definition_digest='d')
    assert qualify(a,[],current()) is a

@pytest.mark.parametrize('offers,panels,budget,expected',[
    ((),(('X','Y'),),8192,'UNMEASURED_NO_ELIGIBLE_OFFER'),
    ((('X','Y'),('Y','P')), (('X','Y'),),8192,'UNMEASURED_NO_ELIGIBLE_OFFER'),
    ((O,), (('X','Y'),),26,'HELD_DIAGNOSTIC_CELL_BUDGET'),
    ((O,), (('X','Y'),),27,'UNMEASURED_NO_ELIGIBLE_OFFER'),
    ((O,), (O,),8192,None),
    ((O,S), (('X','Y'),),8192,'AUTHORIZED_OFFER_AVAILABLE'),
])
def test_nomination_exact_cover_budget_and_retained(offers,panels,budget,expected):
    a=qualify({},[R],current(offers,panels,budget));rows=a['conceptual_nominations']
    assert (rows[0]['status'] if rows else None)==expected
    if expected=='AUTHORIZED_OFFER_AVAILABLE':assert a['conceptual_request']['request']==list(S)
    else:assert a['conceptual_request'] is None

@pytest.mark.parametrize('kind',['active','retro','archive'])
def test_empirical_work_keeps_priority(kind):
    b=qualify(dict(request=None),[R],current());r=dict(family='f',assessment=dict(request=['Q']))
    if kind=='active':assert selection(dict(b,request=['Q']),[])['kind']=='ACTIVE'
    elif kind=='retro':assert selection(b,[],retrospective=r)['kind']=='RETROSPECTIVE'
    else:assert selection(b,[r])['kind']=='REOPENED'

def test_old_concept_can_be_reopened_without_unresolved_prediction():
    a=record(1);a['assessment']=qualify(a['assessment'],[R],current(offers=()))
    b=record(2,parent='1');f=family(a['active'])
    out=planning([a,b],current(),exclude=family(b['active']))
    assert out['selected']==[dict(family=f,origin=a,reason='UNFULFILLED_CONCEPT_DIAGNOSTIC')]
    assert planning([a,b],current(offers=()),exclude=family(b['active']))['selected']==[]
    assert planning([a,b],current(),exclude=family(b['active']),blocked=(f,))['selected']==[]
    assert planning([a,b],current(panels=(O,)),exclude=family(b['active']))['selected'][0]['reason']=='CONCEPT_DIAGNOSTIC_JOINT_NOW_RETAINED'
    assert planning([a,b],current(),exclude=family(b['active']),budget=0)['remaining']==1

@pytest.mark.parametrize('status',[BUDGET,'HELD_CONCEPT_DEFINITION_NOT_CURRENT','OBSERVED_DESCRIPTIVE_CONCEPT_REFINEMENT_NOT_SEMANTIC_AUTHORITY'])
def test_other_diagnostics_do_not_request_measurement(status):
    a=qualify({},[dict(R,status=status)],current())
    assert a['conceptual_request'] is None
    assert archive_reason(a,dict(evaluation_options='8192'),current()) is None
    changed=archive_reason(a,dict(evaluation_options='8192'),current(budget=100))
    assert changed==('CHANGED_CONCEPT_DIAGNOSTIC_LIMITS' if status==BUDGET else None)

def test_fresh_retrospective_and_archive_selection_with_identity():
    a=record(1);a['assessment']=qualify(a['assessment'],[R],current());f=family(a['active'])
    b=record(2,parent='1',retrospective=a['assessment'])
    assert index([a,b])[f]['assessment']==a['assessment']
    retro=dict(family=f,assessment=a['assessment'])
    assert selection(b['assessment'],[],retrospective=retro)==dict(kind='CONCEPT_RETROSPECTIVE',request=list(O),concept='livelihood',definition_digest='d',family=f)
    assert selection(b['assessment'],[retro])['kind']=='CONCEPT_REOPENED'

@pytest.mark.parametrize('scope',[[],['X','X'],['nonexistent']])
def test_invalid_report_scope_refused(scope):
    with pytest.raises(ValueError):qualify({},[dict(R,scope=scope)],current())
