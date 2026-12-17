"""C125 actual joined semantic rivals before/after independent empirical acquisition."""
import json
import pytest
from C115_BECOMING_FORMATIONS import roots,episode_id,decode
from C117_COMPOUND_FORMATION_INQUIRY import originate,reassess
from test_C124_FORWARD_RECIPIENT import material

def test_actual_same_material_conjectures_additive_empirical_reassessment(tmp_path):
    from B08_ECONOMY_FIXTURE import acquire,issue_followup
    from mastra.test_cycle import study as make_study
    from test_B128_SEMANTIC_BRIDGE import hypotheses
    from C109_EMPIRICAL_REGENERATION import EmpiricalHold
    from C67_MATERIAL_DISCOVERY import DiscoveryHold
    from mastra.families import Held
    from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
    from dataclasses import replace
    economy=acquire(tmp_path,'OPPOSED',edition_suffix='-C125')
    old=make_study(economy);old.learn('XWYZ');old.learn('XWPQ')
    hist,ad,_=material();stage=hist.stages[0]
    parent,field=next((e,f) for e,f in roots(hist.root,admitted=ad) if episode_id(e)==stage.parent_id)
    def proposer(raw):
        ctx=json.loads(raw)
        sig=next(x for x in ctx['empirical']['configurations']
                 if x.get('kind')=='UNOBSERVED_BRIDGE' and set(x['scope'])=={'Y','P'})
        packet=hypotheses(sig,ctx['empirical']['roles'])
        return json.dumps(dict(empirical=packet,formations=[
            dict(name=r['name'],edit=decode(p.packet)) for r,p in zip(packet['rivals'],stage.proposals)]))
    joint=originate(old,parent,field,proposer,scan_budget=48,max_signals=32,bridge_budget=64)
    admitted=(*ad,joint)
    # No model-generated grant: stage proposals already separately admitted.
    opts=dict(admitted=admitted,access_plans=stage.access_plans,recipe_plans=stage.recipe_plans,
              timeout_ms=10000)
    with pytest.raises(DiscoveryHold):reassess(old,old,parent,field,joint,stage.proposals,**opts)
    fresh=issue_followup(economy,targets=tuple('XWYP'))[0]
    new=make_study(economy);new.learn('XWYZ');new.learn('XWPQ')
    new.acquired.append(fresh);new.learn('XWYP')
    economy['path'].unlink()
    out=reassess(old,new,parent,field,joint,stage.proposals,**opts)
    assert len(out['added'])==16
    before,after=out['before'],out['after']
    assert before['empirical']['grade']=='COMPATIBLE_FINITE_LAW_NOT_OBSERVATION'
    assert [r['empirical']['status'] for r in before['rivals']]==['UNRESOLVED_COMPATIBLE_LAWS']*2
    assert [r['empirical']['status'] for r in after['rivals']]==['PREDICTION_CONTRADICTED','PREDICTION_SURVIVES']
    assert before['material'] is after['material'] and out['material_witness_ids']
    assert all(a['material']==b['material'] and a['recipe']==b['recipe'] and a['witnesses']==b['witnesses']
               for a,b in zip(before['rivals'],after['rivals']))
    assert before['rivals'][0]['joint']=='COMPOUND_ACCOUNT_NOT_ESTABLISHED'
    assert after['rivals'][0]['joint']=='COMPOUND_ACCOUNT_CONTRADICTED'
    assert all(r['recipe'].state=='MAPPED_RECIPE_COMPATIBLE' for r in after['rivals'])
    assert out['selected'] is out['actual_history'] is None and old.calls==new.calls==0
    resolver=new.acquired[-1]._resolver;rec=resolver.record
    resolver.record=replace(rec,currentness='REVOKED')
    try:
        with pytest.raises((Held,WorkloadAdmissionError,EmpiricalHold)):
            reassess(old,new,parent,field,joint,stage.proposals,**opts)
    finally:resolver.record=rec
