import pytest
from B132_RESEARCH_PORTFOLIO import family,planning

def record(n,status='UNRESOLVED_COMPATIBLE_LAWS'):
    return dict(id=str(n),cut='a',source_pin_ids=['p'],offered_scopes=[],evaluation_options='o',
        active=[dict(operational_signature=str(n),name=str(n),account='hypothesis')],
        assessment=dict(focus=['X','Y'],rivals=[dict(status=status)]))

def test_preferred_reopens_without_new_evidence_and_preserves_order():
    h=[record(1,'PREDICTION_SURVIVES'),record(2),record(3)]
    f=[family(r['active']) for r in h]
    cur=dict(panels=[dict(id='p',axes=['X','Y'])],offers=[],evaluation_options='o')
    assert not planning(h,cur)['selected']
    out=planning(h,cur,preferred=(f[0],f[1]),budget=1)
    assert out['selected']==[dict(family=f[0],origin=h[0],reason='DEFERRED_SEMANTIC_SOLICITATION')]
    assert out['remaining']==1
    assert planning(h,cur,exclude=f[0],preferred=(f[0],f[1]),budget=1)['selected'][0]['family']==f[1]
    assert not planning(h,cur,preferred=(f[0],),budget=0)['selected']

def test_blocked_family_not_selected_even_with_unconsumed_new_grounds():
    h=[record(1),record(2)];f=[family(r['active']) for r in h]
    cur=dict(panels=[dict(id='p',axes=['X','Y']),dict(id='new',axes=['Y','Z'])],offers=[],evaluation_options='o')
    assert len(planning(h,cur)['selected'])==2
    out=planning(h,cur,blocked=(f[0],))
    assert [v['family'] for v in out['selected']]==[f[1]]
    assert next(v for v in out['summary'] if v['family']==f[0])['disposition']=='SOLICITATION_WAITING_FOR_CHANGED_GROUNDS'
    with pytest.raises(ValueError,match='disjoint'):planning(h,cur,preferred=(f[0],),blocked=(f[0],))
    with pytest.raises(ValueError,match='exact'):planning(h,cur,preferred=('absent',))
