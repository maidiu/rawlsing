"""Later replenishment opens new practice; unsupported past stays unsupported."""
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

def arm(db,future):
    opening=.73
    case=EarlyOrdinaryPractice();stage={'action':'SIGNAL'};rt=case.runtime(db,stage)
    try:
        w=blank_world();a=newborn('nadia','Nadia');a['body']['nutrition']=opening
        spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':'j47:authored-material-premise','positions':[],'rules':[],
              'practice_nutrition_support':{'home':{'grade':'EXPLICIT_SOURCEFREE_PRACTICE_NUTRITION_MODEL','source_ref':'j47:bounded-nutrition-model','minimum_nutrition':.61}}}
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
        periods=[]
        for n in [span]:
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
        require(doses[0]['supported_hours']==0,'initial dose wrongly supported')
        initial_period=periods[0];initial_ref=doses[0]['id']
        require(preproject_motor_readiness(after)==0,'retroactive practice')
    finally:rt.close()
    cold=case.runtime(db,stage)
    try:
        require(case.child(cold)==after,'cold continuity')
        stage['action']='PRACTICE';require(cold.step('nadia')['status']=='PERFORMED','new own exercise')
        child=case.child(cold);exercises=child['power_exercises'];ref=exercises[-1]['id']
        require(exercises[-1]['operation']=='PRACTICE' and exercises[-1]['actor_selected_preproject_exercise'],'new own anchor')
        proc=case.source(cold,'PRACTICE',ref,10)
        later=cold.background(10,[proc] if future else [])['period'];child=case.child(cold)
        w=cold.ledger.world()[1];old=[p for p in w['historical_periods'] if p['id']==initial_period['id']]
        require(len(old)==1 and old[0]==initial_period,'old settled interval rewritten')
        require(old[0]['supported_practice_doses'][0]['id']==initial_ref and old[0]['supported_practice_doses'][0]['supported_hours']==0,'past unsupported dose mutated')
        require(child['power_exercises']==exercises,'fictitious daily exercise')
        require(child['age_days']==135 and child['forms']=={} and child['projects']==[] and child['memories']==[],'no invented meaning')
        hours=sum(d['supported_hours'] for d in later['supported_practice_doses'])
        require(hours==(10 if future else 0),'new support')
        require(preproject_motor_readiness(child)==(.008 if future else 0),'only newly supported dose')
        require(cold.verify()['valid'],'valid continuation')
        outcome={'future':future,'past_supported_hours':0,'past_unchanged':True,'future_hours':hours,'readiness':preproject_motor_readiness(child),
                 'age':child['age_days'],'nutrition':child['body']['nutrition'],'motor':child['body']['motor'],'detailed_exercises':len(exercises),
                 'state':digest(child)}
    finally:cold.close()
    again=case.runtime(db,stage)
    try:
        require(case.child(again)==child,'second cold continuity')
        stage['action']='LATER';r=again.step('nadia');outcome['attempt']=r['attempt'];outcome['status']=r['status']
        require(again.verify()['valid'],'second cold validity')
    finally:again.close()
    return outcome

with TemporaryDirectory() as d:
    high,low=[arm(Path(d)/str(x),x) for x in (True,False)]
    require(high['age']==low['age'] and high['nutrition']==low['nutrition'],'matched later age/nutrition')
    require(high['readiness']>low['readiness'],'new support differentiates')
    require(high['attempt']==low['attempt']=='SING','different development need not force different action')
    print(json.dumps({'recovered_practice':high,'no_new_practice':low},sort_keys=True,separators=(',',':')))
