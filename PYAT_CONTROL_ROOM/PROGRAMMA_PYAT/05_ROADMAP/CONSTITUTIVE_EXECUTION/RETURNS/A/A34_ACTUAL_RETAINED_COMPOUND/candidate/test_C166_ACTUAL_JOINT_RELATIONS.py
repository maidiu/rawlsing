"""Actual C115 + incumbent Field; no survey instrument required."""
from dataclasses import replace
import pytest
from mastra.field import Field,Activity
from C115_BECOMING_FORMATIONS import _episode,relation_inquiry
from C67_MATERIAL_DISCOVERY import DiscoveryHold

def fixture(unknown=False):
    f=Field('modeled institution','edition',0,{'hours':1},(
        Activity('work',0,('worker',),'modeled work',uses={'hours':1},burdens={'worker':1},veto=('manager',)),
        Activity('care',0,('worker','child'),'modeled care',uses={'hours':1},burdens={'worker':1},admitted=None if unknown else True)))
    rels=(('w','institutional subsistence obligation',('worker',),('manager',),('work',),('hours',)),
          ('c','reciprocal care',('worker','child'),(),('care',),('hours',)),
          ('r','intergenerational memory practice',('worker','child'),(),('care',),('hours',)))
    e=_episode(f,('care',),(),(),(),{'care':('child',(('care',),))},relations=rels)
    return e,f

def test_actual_owner_joint_blocked_and_overlap_not_double_counted():
    e,f=fixture();r=relation_inquiry(e,f,max_order=3)
    d={frozenset(x['relations']):x for x in r['rows']}
    assert r['state']=='COMPLETE_BOUNDED_RELATION_INQUIRY' and r['visited']==7 and r['owner_calls']==3
    assert d[frozenset(('w','c'))]['individually_possible_jointly_blocked']
    assert d[frozenset(('c','r'))]['options']['known']
    assert d[frozenset(('c','r'))]['shared_activities']==('care',)
    assert d[frozenset(('c','r'))]['options']['routes'][0]['burdens']==(('worker',1),)
    withdrawn=relation_inquiry(e,f,max_order=3,withdrawn=('manager',))
    assert not any(x['individually_possible_jointly_blocked'] for x in withdrawn['rows'])
    with pytest.raises(DiscoveryHold):relation_inquiry(replace(e,scope=('wrong',)),f)

def test_actual_owner_contingency_and_budget():
    e,f=fixture(unknown=True);r=relation_inquiry(e,f,max_order=3)
    x=next(x for x in r['rows'] if x['relations']==('c',))
    assert x['options']['state']=='CONTINGENT' and not x['options']['known'] and x['options']['possible']
    partial=relation_inquiry(e,f,max_order=3,query_budget=2)
    assert partial['visited']==2 and partial['unsearched']==5
