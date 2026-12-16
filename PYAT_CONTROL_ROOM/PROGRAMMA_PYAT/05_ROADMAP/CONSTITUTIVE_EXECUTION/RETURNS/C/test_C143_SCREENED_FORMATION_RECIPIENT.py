"""Exact compound evidence survives finite profile support independently."""
from types import SimpleNamespace as N
from dataclasses import replace
import pytest
import C143_SCREENED_FORMATION_RECIPIENT as m
from C67_MATERIAL_DISCOVERY import DiscoveryHold

def fixture(monkeypatch):
    monkeypatch.setattr(m,'episode_id',lambda e:e.id)
    def episode(k,p,scope,unresolved=()):
        return N(id=k,scope=(scope,),assumption_ids=('old',p),schedule=('labor','care'),
                 unresolved=unresolved,prior_unresolved=('old',),access_contingent=True,
                 lifetime_burdens=(('worker',3),))
    a,b,c=episode('a','p','s'),episode('b','p','s',('care',)),episode('c','q','t')
    def rival(pid,ids,scientific,material,verdict):
        return dict(material_id=pid,empirical_id='r-'+pid,empirical={'status':scientific},
            material=material,joint=verdict,recipe=None,witnesses=tuple((eid,v) for eid,v in ids))
    ok=('COMPATIBLE',(1,),(),());bad=('CONTRADICTED',(0,),(0,),())
    paths={e.id:((0,'parent',e.assumption_ids[-1],e.id,v[0],(('controlled-observation',),),v),)
           for e,v in ((a,ok),(b,bad),(c,ok))}
    monkeypatch.setattr(m,'material_histories',lambda family:tuple(paths.items()))
    rows=(rival('p',(('a',ok),('b',bad)),'PREDICTION_CONTRADICTED','COMPATIBLE_WITNESS','COMPOUND_ACCOUNT_CONTRADICTED'),
          rival('q',(('c',ok),),'PREDICTION_SURVIVES','COMPATIBLE_WITNESS','COMPOUND_ACCOUNT_NOT_ESTABLISHED'))
    local_plan=N(demand=N(history='candidate'))
    req=m.Request('origin','joint','stage',local_plan,(),(),'independent')
    screened=N(plan='origin',joint='joint',stage='stage',candidate_history='candidate',episodes=(a,b,c),rivals=rows)
    def w(e):
        return N(episode=e.id,schedule=e.schedule,current_unresolved=e.unresolved,
            earlier_unresolved=e.prior_unresolved,access_contingent=e.access_contingent,
            lifetime_burdens=e.lifetime_burdens,material_history=paths[e.id])
    local=N(plan=local_plan,base=N(demand=local_plan.demand,
            family=N(state='COMPLETE_BOUNDED_FORWARD_HISTORY',levels=((c,a,b),)),
            cases=(N(scope=('s',),histories=(a,b)),),
            unavailable=((('t',),'q',('care',),(c,)),),state='COMPLETE_BOUNDED_FORWARD_RECIPIENT'),
            state='COMPLETE_BOUNDED_FORWARD_PROFILE_STAFFING',
            profiles=(N(scope=('s',),upper=True,witnesses=(w(a),)),))
    return req,screened,local

def test_distinct_grounds_and_exact_material_census(monkeypatch):
    req,s,l=fixture(monkeypatch);out=m._associate(req,s,l)
    assert out.state=='COMPLETE_BOUNDED_SCREENED_PROFILE_READ'
    a,b,c=out.episodes
    assert a.empirical_status=='PREDICTION_CONTRADICTED' and a.profile_witnesses==((0,(0,)),)
    assert a.state=='PROFILE_SUPPORT_IN_BOUNDED_MODEL'
    assert b.independent_material_status=='COMPATIBLE_WITNESS'
    assert b.independent_material_evaluation[0]=='CONTRADICTED' and b.material_history[-1][4]=='CONTRADICTED'
    assert b.state=='NO_STAFFED_WITNESS_IN_BOUNDED_LOCAL_READ'
    assert c.state=='NO_CONTINUING_ACTIVITY' and c.empirical_status=='PREDICTION_SURVIVES'
    assert out.selected is out.probability is out.actor_state_transition is None
    l.state='PARTIAL_FORWARD_PROFILE_STAFFING'
    assert m._associate(req,s,l).episodes[1].state=='UNSEARCHED_OR_HELD_PROFILE_SUPPORT'

def test_malformed_or_stale_association_is_refused(monkeypatch):
    for fault in ('missing','duplicate','rival','scope','burden','witness','omitted','material-history'):
        req,s,l=fixture(monkeypatch)
        if fault=='missing':s.rivals=s.rivals[:1]
        if fault=='duplicate':s.rivals=(*s.rivals,s.rivals[0])
        if fault=='rival':s.rivals[0]['material_id']='forged'
        if fault=='scope':l.profiles[0].scope=('t',)
        if fault=='burden':l.profiles[0].witnesses[0].lifetime_burdens=()
        if fault=='witness':l.profiles[0].witnesses[0].episode='unbound'
        if fault=='omitted':l.base.unavailable=()
        if fault=='material-history':l.profiles[0].witnesses[0].material_history=()
        with pytest.raises(DiscoveryHold):m._associate(req,s,l)
    req,s,l=fixture(monkeypatch);s.candidate_history=None
    assert m._associate(req,s,None).state=='HELD_NO_ADMISSIBLE_SCREENED_SUCCESSOR'
    with pytest.raises(DiscoveryHold):m._associate(req,s,l)
