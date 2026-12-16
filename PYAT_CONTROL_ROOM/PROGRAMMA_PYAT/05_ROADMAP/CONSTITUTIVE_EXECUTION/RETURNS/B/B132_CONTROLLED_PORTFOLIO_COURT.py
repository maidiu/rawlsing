from B132_RESEARCH_PORTFOLIO import family,index,connected,planning,selection
from itertools import product

def rival(name):return dict(name=name,account=name,operational_signature=name)
def record(id,rs,focus,statuses,pins,offers=(),reopened=(),cut='old'):
    return dict(id=id,active=[rival(r) for r in rs],cut=cut,source_pin_ids=list(pins),
        offered_scopes=list(offers),evaluation_options='same',reopened_investigations=list(reopened),
        assessment=dict(focus=list(focus),rivals=[dict(status=s) for s in statuses],grade='prior'))
a=record('a',('a1','a2'),('X','Y'),('UNRESOLVED_COMPATIBLE_LAWS',)*2,('p1','p2'))
b=record('b',('b1','b2'),('W',),('PREDICTION_CONTRADICTED',)*2,('p1','p2'))
f=family(a['active']);g=family(b['active'])
for connect,new_offer,options,budget in product((False,True),(False,True),(False,True),(0,1,2)):
    p3=['Y','Z'] if connect else ['Z','Q']
    current=dict(panels=[dict(id='p1',axes=['X']),dict(id='p2',axes=['Y']),dict(id='p3',axes=p3)],
        offers=[['X','Y']] if new_offer else [],evaluation_options='changed' if options else 'same')
    q=planning((a,b),current,exclude=g,budget=budget)
    expected=int(connect or new_offer or options)
    assert len(q['selected'])==min(expected,budget)
    assert q['remaining']==max(0,expected-budget)
    if q['selected']:assert q['selected'][0]['family']==f
current=dict(panels=[dict(id='p1',axes=['X']),dict(id='p2',axes=['Y'])],offers=[['X','Y']],evaluation_options='same')
replay=dict(family=f,origin_record_id='a',assessment=dict(focus=['X','Y'],rivals=[dict(status='PREDICTION_SURVIVES')]*2,grade='new',request=['X','Y']))
c=record('c',('b1','b2'),('W',),('PREDICTION_CONTRADICTED',)*2,('p1','p2'),(('X','Y'),),(replay,),cut='new')
assert index((a,b,c))[f]['last']['id']=='c'
assert not planning((a,b,c),current,exclude=g)['selected']
assert selection({'request':None},[replay])==dict(kind='REOPENED',family=f,request=['X','Y'])
assert selection({'request':['W']},[replay])==dict(kind='ACTIVE',request=['W'])
assert connected(('X',),(('X','W'),('W','Y'),('Z',)))=={'X','W','Y'}
try:index((b,c))
except ValueError:pass
else:raise AssertionError('orphan accepted')
print('24 selective reopening cases; origin conservation, no-repeat, selection, transitive connectivity, orphan refusal PASS')
