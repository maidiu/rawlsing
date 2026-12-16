"""C115 actual-owner integration court; run in A's installed retained candidate."""
import json
from dataclasses import replace
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C115_BECOMING_FORMATIONS import roots,view,propose,advance,compile_field

def test_retained_joint_distribution_generates_materially_distinct_successors():
    from test_C99_INTERINSTITUTIONAL_REPRODUCTION import fixture
    from C94_SITUATED_REPRODUCTION import prepare,receive,dependencies
    q,ad=fixture();p=prepare(q,admitted=ad);ad=(*ad,*dependencies(p))
    i=receive(p,admitted=ad,withdrawals=((),),warrant='modeled distribution');ad=(*ad,i)
    histories=roots(i,admitted=ad)
    assert histories
    parent,field=next((e,f) for e,f in histories if e.schedule)
    old=list(field.rules); actor=next(iter(field.rules.values())).parties[0]
    def packet(kind):
        a=dict(account=kind,carry=[],retire=old,new_resources=['shared-learning'],
               trigger=dict(occurred=[],missing=[],stock_min={}),
               additions=[dict(key='meeting',offset=0,parties=[actor],veto=[],uses={},
                               yields={'shared-learning':1},requires={},burdens={actor:1},excludes=[]),
                          dict(key='practice',offset=1,parties=[actor],veto=[],uses={'shared-learning':1},
                               yields={},requires={},burdens={actor:1},excludes=[])],
               claims={'learning':[['practice']]},
               relations=[dict(key='association',kind='symbolic',bearers=[actor],controllers=[],
                               activities=['meeting','practice'],resources=['shared-learning'])])
        if kind=='nonformation':
            a['additions'][0]['yields']={}
            a['relations'][0]['activities']=['practice']
        return a
    proposed=propose(parent,field,lambda v: json.dumps([packet('formation'),packet('nonformation')]))
    assert all(not p.warrant for p in proposed)
    with pytest.raises(DiscoveryHold): advance(parent,field,proposed,admitted=ad)
    ps=tuple(replace(p,warrant='independent controlled modeled premise') for p in proposed)
    result=advance(parent,field,ps,admitted=(*ad,*ps))
    assert result.state=='COMPLETE_BOUNDED_MODELED_SUCCESSORS'
    assert result.visited==8 and result.selected is None and result.probability is None
    a,b=ps
    from C115_BECOMING_FORMATIONS import key
    formed=[e for e,f in result.episodes if e.assumption_ids[-1]==key(a.packet)]
    absent=[e for e,f in result.episodes if e.assumption_ids[-1]==key(b.packet)]
    assert any(e.attained==('learning',) and set(e.unresolved)=={'meeting','practice'} for e in formed)
    assert all(not e.attained for e in absent)
    assert all(e.history[0]==parent.history[0] for e in formed+absent)
    assert advance(parent,field,ps,admitted=(*ad,*ps),schedule_budget=1).episodes==()
    with pytest.raises(DiscoveryHold):compile_field(parent,field,replace(a,parent_id='wrong'),admitted=(*ad,*ps))
    assert view(parent,field)['stock']==dict(parent.stock)
