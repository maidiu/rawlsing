from types import SimpleNamespace as N
from copy import deepcopy
from itertools import product
import pytest
from C133_TEMPORAL_FORMATION_RECIPIENT import _transitions,DiscoveryHold

def fixture():
    e=N(id='parent',scope=('a',),history=('old','prior'),origins=('origin',),assumption_ids=('p',),schedule=('work','care'),attained=('care','income'),stock=(('cash',2),('voucher',0)),lifetime_burdens=(('worker',4),),relations=('work-care',),lineage=(),controllers=('boss',),lifecycle=(),prior_unresolved=(('old','work'),),unresolved=(),access_contingent=True)
    sibling=deepcopy(e);sibling.id='alternative';sibling.scope=('b',)
    a=deepcopy(e);a.id='new-a';a.scope=('c',);a.history+=('a',);a.assumption_ids+=('x',);a.attained=('care','study');a.stock=(('cash',1),('voucher',0),('new-stock',0));a.lifetime_burdens=(('worker',7),('other',1));a.controllers=('board',);a.relations=('work-study',);a.lineage=(('work-care','work-study'),);a.lifecycle=('entry',)
    b=deepcopy(a);b.id='new-b';b.scope=('d',);b.history=e.history+('b',);b.attained=();b.schedule=();b.unresolved=('care',)
    stage=N(parent_id='root');nextstage=N(parent_id='parent')
    state='COMPLETE_BOUNDED_FORWARD_HISTORY'
    def case(e,grade):return N(scope=e.scope,material=N(state=grade))
    left=N(family=N(state=state,levels=((),(e,sibling)),history=N(root='root',stages=(stage,))),cases=(case(e,'FEASIBLE'),case(sibling,'BLOCKED_IN_MODEL')),unavailable=())
    right=N(family=N(state=state,levels=((),(deepcopy(sibling),deepcopy(e)),(a,b)),history=N(root='root',stages=(stage,nextstage))),cases=(case(a,'CONTINGENT'),),unavailable=((b.scope,'p',('care',),(b,)),))
    return left,right

def test_material_transition_conserves_particularity():
    l,r=fixture();ts,other=_transitions(l,r)
    assert other==('alternative',)
    a,b=ts
    assert a.needs_lost==('income',) and a.needs_gained==('study',)
    assert a.stock_changes==(('cash',2,1),('new-stock',None,0))
    assert a.new_lifetime_burdens==(('other',1),('worker',3))
    assert a.controller_changes==(('boss',),('board',))
    assert a.relation_lineage==(('work-care','work-study'),) and a.lifecycle==('entry',)
    assert a.prior_unresolved==(('old','work'),) and a.access_contingent
    assert b.successor_material=='NO_CONTINUING_ACTIVITY' and b.current_unresolved==('care',)

def test_reject_forgery():
    for fault in ('history','origin','burden','assumption','scope','duplicate','earlier','root','parent'):
        l,r=fixture();a=r.family.levels[-1][0]
        if fault=='history': a.history=('forged','a')
        if fault=='origin':a.origins=('different',)
        if fault=='burden':a.lifetime_burdens=(('worker',3),)
        if fault=='assumption':a.assumption_ids=('wrong',)
        if fault=='scope':a.scope=('unbound',)
        if fault=='duplicate':r.family.levels=r.family.levels[:-1]+((a,a),)
        if fault=='earlier':r.family.levels[1][0].stock=(('cash',999),)
        if fault=='root':r.family.history.root='other'
        if fault=='parent':r.family.history.stages[-1].parent_id='unknown'
        with pytest.raises(DiscoveryHold):_transitions(l,r)
