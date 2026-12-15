"""Authored reproduction renewal rhythm: atomic boundary refusal and qualified continuation."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from um_sorok_organism.types import newborn,adult,blank_world,digest
from um_sorok_organism.material_conjunction import admit_authored_structural_history
from um_sorok_organism.mediated_efficacy import preproject_motor_readiness
from um_sorok_organism.organism import conserved_motor_exercise,eligible
from test_early_ordinary_practice_r66 import EarlyOrdinaryPractice

def require(ok,why):
    if not ok:raise RuntimeError(why)

def arm(db,attempt_bypass):
    opening=.73
    case=EarlyOrdinaryPractice();stage={'action':'SIGNAL'};rt=case.runtime(db,stage)
    try:
        w=blank_world();a=newborn('nadia','Nadia');a['body']['nutrition']=opening
        spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':'j47:authored-material-premise','positions':[],'rules':[],
              'practice_nutrition_support':{'home':{'grade':'EXPLICIT_SOURCEFREE_PRACTICE_NUTRITION_MODEL','source_ref':'j47:bounded-nutrition-model','minimum_nutrition':.61, 'settlement_rhythm':{'from_clock':102,'through_clock':127,'interval_days':10}}}}
        mother=adult('mother','Mother');mother['projects']=[{'id':'care','object':'ordinary care','means':['CARE'],'addressed_party_ref':'nadia','priority':.6,'status':'active'}]
        admit_authored_structural_history(w,{'nadia','mother'},spec)
        rt.ledger.initialize(w,[a,mother],source_seals=[('authored_structural_history','FICTIONAL_WORLD_CONDITIONING',spec)])
        require(rt.step('nadia')['attempt']=='SIGNAL','own signal')
        proc=case.source(rt,'SIGNAL',case.anchor(rt,'SIGNAL'),100)
        p=rt.background(100-case.child(rt)['age_days'],[proc])['period']
        require(p['supported_practice_doses'][0]['supported_hours']>0,('first course must be supported',opening,p['supported_practice_doses'][0]))
        stage['action']='PRACTICE';require(rt.step('nadia')['status']=='PERFORMED','own practice')
        ref=case.anchor(rt,'PRACTICE');before=case.child(rt);span=125-before['age_days']
        proc=case.source(rt,'PRACTICE',ref,span)
        w=rt.ledger.world()[1];feed={'kind':'QUALIFIED_MATERIAL_FEEDING','actor':'mother','location':'home',
              'start_clock':w['clock'],'end_clock':w['clock']+span,'max_hours_per_active_day':1,
              'description':'bounded provisioning scenario envelope'}
        ref=rt.register_historical_routine_source(feed)['source_ref']
        feeding={'kind':feed['kind'],'actor':'mother','recipient':'nadia','location':'home','source_ref':ref,
                 'supply_origin':'SHARED_SITE_FOOD','hours_per_active_day':1,'food_units_per_active_day':.2,'provisional_exposure_fraction':1.}
        periods=[];rejected=False
        if attempt_bypass:
            old=(rt.ledger.world(),rt.ledger.actors(),rt.ledger.events())
            try:rt.background(span,[proc,feeding])
            except ValueError as e:
                require(str(e)=='HISTORICAL_TIME_SPLIT_AT_REPRODUCTION_SETTLEMENT',str(e));rejected=True
            require(rejected,'unlawful whole interval accepted')
            require((rt.ledger.world(),rt.ledger.actors(),rt.ledger.events())==old,'boundary refusal mutated ledger')
        for n in [10,10,span-20]:
            periods.append(rt.background(n,[proc,feeding])['period'])
        after=case.child(rt);doses=[p['supported_practice_doses'][0] for p in periods]
        w=rt.ledger.world()[1];rows=w['material_provisioning_periods'];
        require(sum(r['consumed_food_units'] for r in rows)==5.,'actual food conserved')
        require(all(r['no_individually_witnessed_meals'] for r in rows),'no fictitious meal')
        require(all(d['required_nutrition_support'][0]['end_provision_not_retroactive'] for d in doses),'material boundary')
        require(after['age_days']==125,'equal age')
        require(before['power_exercises']==after['power_exercises'],'invented exercise')
        require(before['forms']==after['forms']=={},'invented psychic history')
        require(before['projects']==after['projects']==[],'invented project')
        require(before['memories']==after['memories']==[],'invented memory')
        require(conserved_motor_exercise(after)==.008,'detailed exercise conserved')
        require(sum(d['source_qualified_hours'] for d in doses)==span,'same source exposure')
        require(rt.verify()['valid'],'valid ledger')
        outcome={'opening':opening,'attempt_bypass':attempt_bypass,'refused':rejected,'food':sum(r['consumed_food_units'] for r in rows),'settlement_gain':sum(r['actual_recipient_nutrition_gain'] for r in rows),'age':after['age_days'],'source_hours':sum(d['source_qualified_hours'] for d in doses),
                 'supported_hours':sum(d['supported_hours'] for d in doses),'nutrition_bounds':[d['required_nutrition_support'][0]['unclamped_no_provision_bound_model'] for d in doses],
                 'nutrition':after['body']['nutrition'],'readiness':preproject_motor_readiness(after),'motor':after['body']['motor'],
                 'rest':after['body']['rest'],'sing_eligible':eligible(after['body'],'SING')[0],
                 'individual_exercises':len(after['power_exercises']),'practice_exposures':len(after['practice_exposures']),
                 'state':digest(after)}
    finally:rt.close()
    cold=case.runtime(db,stage)
    try:
        require(case.child(cold)==after,'cold continuity')
        stage['action']='LATER';r=cold.step('nadia');outcome['attempt']=r['attempt'];outcome['status']=r['status']
        require(cold.verify()['valid'],'cold ledger')
    finally:cold.close()
    return outcome

with TemporaryDirectory() as d:
    attempted,legal=[arm(Path(d)/str(x),x) for x in (True,False)]
    require(attempted['refused'] and not legal['refused'],'boundary differentiation')
    require({k:v for k,v in attempted.items() if k not in ('attempt_bypass','refused')}=={k:v for k,v in legal.items() if k not in ('attempt_bypass','refused')},'atomic continuation differs')
    require(legal['supported_hours']==25 and legal['attempt']=='SING','later actual choice')
    print(json.dumps({'bypass_refused':attempted,'legal':legal},sort_keys=True,separators=(',',':')))
