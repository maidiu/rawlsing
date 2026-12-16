"""C115 actual-owner integration court; run in A's installed retained candidate."""
import json
from dataclasses import replace
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C115_BECOMING_FORMATIONS import roots,view,propose,advance,compile_field,compile_lineage,exposure,need_positions,contradictions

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
               trigger=dict(occurred=[],missing=[],stock_min={},lifetime_burden_min={},repetitions={},needs_met=[],needs_unmet=[],relations_exercised=[]),
               lineage=[dict(before=[],after=['association'],account='emergence hypothesis')],
               additions=[dict(key='meeting',offset=0,parties=[actor],veto=[],uses={},
                               yields={'shared-learning':1},requires={},burdens={actor:1},excludes=[]),
                          dict(key='practice',offset=1,parties=[actor],veto=[],uses={'shared-learning':1},
                               yields={},requires={},burdens={actor:1},excludes=[])],
               claims={**{k:dict(bearer=b,alternatives=[]) for k,b,_ in parent.claims},'learning':dict(bearer=actor,alternatives=[['practice']])},
               relations=[dict(key='association',kind='symbolic',bearers=[actor],controllers=[],
                               activities=['meeting','practice'],resources=['shared-learning'])])
        if kind=='nonformation':
            a['additions'][0]['yields']={}
            a['relations'][0]['activities']=['practice']
        return a
    proposed=propose(parent,field,lambda v: json.dumps([packet('formation'),packet('nonformation')]))
    assert all(not p.warrant for p in proposed)
    with pytest.raises(DiscoveryHold): advance(parent,field,proposed,admitted=ad)
    ad=(*ad,parent)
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

    # Second material generation: prior uncertainty and cumulative time do
    # not vanish when a symbolic association reorganizes/dissolves.
    e,f=next((e,f) for e,f in result.episodes if e.attained==('learning',))
    assert dict(e.lifetime_burdens)[actor]>=2
    assert exposure(e,f)[0]['whole_relation_exercised']
    n=need_positions(e,f)
    assert n['total_needs']==len(parent.claims)+1 and n['joint_capacity']==(0,1)
    assert any(x['need']=='absent' and x['unprovided'] for x in n['needs'])
    assert any(x['need']=='learning' and x['bearer']==actor and x['attained_in_episode'] for x in n['needs'])
    def successor(dissolve):
        return dict(account='dissolution' if dissolve else 'reproduction',carry=['meeting','practice'],
                    retire=[],new_resources=[],additions=[],claims={**{k:dict(bearer=b,alternatives=[]) for k,b,_ in parent.claims},'learning':dict(bearer=actor,alternatives=[['practice']])},
                    trigger=dict(occurred=['practice'],missing=[],stock_min={},lifetime_burden_min={actor:2},repetitions={'practice':1},needs_met=['learning'],needs_unmet=['absent'],relations_exercised=['association']),
                    relations=[] if dissolve else [dict(key='association',kind='symbolic',bearers=[actor],
                        controllers=[],activities=['meeting','practice'],resources=['shared-learning'])],
                    lineage=[dict(before=['association'],after=[] if dissolve else ['association'],account='modeled lineage')])
    ps2=tuple(replace(p,warrant='independent modeled second generation') for p in
              propose(e,f,lambda v:json.dumps([successor(True),successor(False)])))
    rr=advance(e,f,ps2,admitted=(*ad,e,*ps2))
    assert rr.state=='COMPLETE_BOUNDED_MODELED_SUCCESSORS'
    assert all(x.prior_unresolved and x.history[:2]==e.history for x,_ in rr.episodes)
    assert {x.lineage[0][2] for x,_ in rr.episodes}=={'CONTINUITY','DISSOLUTION'}
    assert all(dict(x.lifetime_burdens)[actor]>=2 for x,_ in rr.episodes)
    with pytest.raises(DiscoveryHold):compile_field(replace(e,stock=(('shared-learning',999),)),f,ps2[0],admitted=(*ad,e,*ps2))

def test_explicit_lineage_rejects_silent_loss_and_overlap():
    before=(('a',),('b',));after=(('c',),('d',))
    with pytest.raises(DiscoveryHold):compile_lineage(before,after,[dict(before=['a'],after=['c'],account='partial')])
    with pytest.raises(DiscoveryHold):compile_lineage(before,after,[dict(before=['a'],after=['c'],account='one'),dict(before=['a','b'],after=['d'],account='overlap')])
    assert compile_lineage(before,after,[dict(before=['a','b'],after=['c','d'],account='reorganization')])[0][2]=='REORGANIZATION'


def test_competing_work_and_household_care_are_not_independent_capacity():
    from test_C99_INTERINSTITUTIONAL_REPRODUCTION import fixture
    from C94_SITUATED_REPRODUCTION import prepare,receive,dependencies
    q,ad=fixture();p=prepare(q,admitted=ad);ad=(*ad,*dependencies(p))
    i=receive(p,admitted=ad,withdrawals=((),),warrant='modeled distribution');ad=(*ad,i)
    e,f=roots(i,admitted=ad)[0]
    n=need_positions(e,f)
    assert n['joint_capacity']==(2,2) and n['total_needs']==4
    assert need_positions(e,f,withdrawn=('company',))['joint_capacity']==(0,0)
    assert sum(x[1][1] for x in n['by_bearer'])>n['joint_capacity'][1]
    assert next(x for x in n['needs'] if x['need']=='absent')['unprovided']
    d=contradictions(e,f,budget=128)
    assert ('child','elder') in d['minimum_conflicts']
    assert d['unprovided']==('absent',) and d['baseline']==(2,2)
    assert next(x for x in d['controller_withdrawals'] if x['withdrawn']==('company',))['capacity']==(0,0)
    assert contradictions(e,f,budget=1)['exhaustive'] is False
