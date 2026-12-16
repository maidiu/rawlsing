import pytest
from B132_RESEARCH_PORTFOLIO import family,index,planning,selection,retrospective_row

U='UNRESOLVED_COMPATIBLE_LAWS'
S='PREDICTION_SURVIVES'
C='PREDICTION_CONTRADICTED'
O=('X','Y')

def record(n,*,parent=None,cut='a',status=U,request=None,retrospective=None,offers=(),pins=('p',),claims=()):
    active=[dict(id=str(n),operational_signature=str(n),name=str(n),account='distinct account')]
    a=dict(cut=cut,focus=list(O),rivals=[dict(id=str(n),status=status,claims=[dict(status=x) for x in claims])],request=request)
    return dict(id=str(n),parent=parent,cut=cut,active=active,assessment=a,retrospective=retrospective,
                source_pin_ids=list(pins),offered_scopes=offers,evaluation_options='o')

def current(offers=(O,),*,joint=False):
    panels=[dict(id='p',axes=['X'])]
    if joint:panels.append(dict(id='q',axes=list(O)))
    return dict(panels=panels,offers=offers,evaluation_options='o')

def test_replaced_family_keeps_fresh_actual_resolution():
    a=record(1);r=dict(a['assessment'],cut='b',rivals=[dict(id='1',status=S,claims=[])])
    b=record(2,parent='1',cut='b',status=C,retrospective=r,pins=('p','q'))
    f=family(a['active']);row=index([a,b])[f]
    assert row['origin']==a and row['last']==b and row['assessment']==r
    out=planning([a,b],current(joint=True),exclude=family(b['active']))
    assert out['selected']==[] and out['summary'][0]['rivals'][0]['status']==S

@pytest.mark.parametrize('active_request',[None,['Y']])
def test_replacement_conserves_fresh_discriminant(active_request):
    a=record(1);r=dict(a['assessment'],request=list(O))
    b=record(2,parent='1',request=active_request,status=S,retrospective=r,offers=(O,))
    f=family(a['active']);retro=retrospective_row(a,r,'a')
    expected=dict(kind='ACTIVE',request=active_request) if active_request else dict(kind='RETROSPECTIVE',family=f,request=list(O))
    assert selection(b['assessment'],[],retrospective=retro)==expected
    assert planning([a,b],current(),exclude=family(b['active']))['selected']==[
        dict(family=f,origin=a,reason='RETAINED_UNFULFILLED_DISCRIMINANT')]

@pytest.mark.parametrize('revoked,joint,blocked',[(True,False,False),(False,True,False),(False,False,True)])
def test_old_request_never_reused_without_live_conditions(revoked,joint,blocked):
    a=record(1,request=list(O),offers=(O,));f=family(a['active'])
    b=record(2,parent='1',status=S,retrospective=a['assessment'],offers=(O,))
    out=planning([a,b],current(() if revoked else (O,),joint=joint),exclude=family(b['active']),blocked=(f,) if blocked else ())
    assert not any(x['reason']=='RETAINED_UNFULFILLED_DISCRIMINANT' for x in out['selected'])
    if revoked or blocked:assert out['selected']==[]
    if joint:assert out['selected'][0]['reason']=='NEW_CONNECTED_RETAINED_EVIDENCE'

def test_archived_unserved_request_after_later_reopen():
    a=record(1);b=record(2,parent='1',status=S,offers=(O,))
    f=family(a['active']);b['reopened_investigations']=[dict(family=f,origin_record_id='1',assessment=dict(a['assessment'],request=list(O)))]
    assert planning([a,b],current(),exclude=family(b['active']))['selected'][0]['reason']=='RETAINED_UNFULFILLED_DISCRIMINANT'
    assert planning([a,b],current(),exclude=family(b['active']),budget=0)['remaining']==1

def test_claim_uncertainty_survives_joint_contradiction():
    a=record(1,status=C,claims=(C,U));f=family(a['active'])
    out=planning([a],current())
    assert out['selected']==[dict(family=f,origin=a,reason='NEW_AUTHORIZED_DISCRIMINANT_SCOPE')]

@pytest.mark.parametrize('mode',['parent','cut','id','empty'])
def test_bad_retrospective_refused(mode):
    a=record(1);r=dict(a['assessment']);b=record(2,parent='1',retrospective=r)
    if mode=='parent':b['parent']='foreign'
    elif mode=='cut':r['cut']='foreign'
    elif mode=='id':r['rivals']=[dict(id='foreign',status=S)]
    else:a['active']=[]
    with pytest.raises(ValueError,match='unbound retrospective'):index([a,b])

def test_same_family_latest_active_assessment_wins():
    a=record(1);b=record(2,parent='1',retrospective=a['assessment'],status=S)
    b['active'][0]['operational_signature']='1'
    row=index([a,b])[family(a['active'])]
    assert row['origin']==b and row['assessment']==b['assessment']

def test_selection_keeps_old_public_shape():
    a=dict(request=None);r=dict(family='f',assessment=dict(request=['X']))
    assert selection(a,[r])==dict(kind='REOPENED',family='f',request=['X'])
    assert selection(a,[])==dict(kind='NONE',request=None)
