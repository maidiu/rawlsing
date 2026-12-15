"""Equal elapsed ordinary life and elected practice, distinct actual nutritional support."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from um_sorok_organism.types import newborn,blank_world,digest
from um_sorok_organism.material_conjunction import admit_authored_structural_history
from um_sorok_organism.mediated_efficacy import preproject_motor_readiness
from um_sorok_organism.organism import conserved_motor_exercise,eligible
from test_early_ordinary_practice_r66 import EarlyOrdinaryPractice

def require(ok,why):
    if not ok:raise RuntimeError(why)

def arm(db,opening):
    case=EarlyOrdinaryPractice();stage={'action':'SIGNAL'};rt=case.runtime(db,stage)
    try:
        w=blank_world();a=newborn('nadia','Nadia');a['body']['nutrition']=opening
        spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':'j47:authored-material-premise','positions':[],'rules':[],
              'practice_nutrition_support':{'home':{'grade':'EXPLICIT_SOURCEFREE_PRACTICE_NUTRITION_MODEL','source_ref':'j47:bounded-nutrition-model','minimum_nutrition':.61}}}
        admit_authored_structural_history(w,{'nadia'},spec)
        rt.ledger.initialize(w,[a],source_seals=[('authored_structural_history','FICTIONAL_WORLD_CONDITIONING',spec)])
        require(rt.step('nadia')['attempt']=='SIGNAL','own signal')
        proc=case.source(rt,'SIGNAL',case.anchor(rt,'SIGNAL'),100)
        p=rt.background(100-case.child(rt)['age_days'],[proc])['period']
        require(p['supported_practice_doses'][0]['supported_hours']>0,('first course must be supported',opening,p['supported_practice_doses'][0]))
        stage['action']='PRACTICE';require(rt.step('nadia')['status']=='PERFORMED','own practice')
        ref=case.anchor(rt,'PRACTICE');before=case.child(rt);span=125-before['age_days']
        proc=case.source(rt,'PRACTICE',ref,span)
        p=rt.background(span,[proc])['period'];after=case.child(rt);dose=p['supported_practice_doses'][0]
        require(after['age_days']==125,'equal age')
        require(before['power_exercises']==after['power_exercises'],'invented exercise')
        require(before['forms']==after['forms']=={},'invented psychic history')
        require(before['projects']==after['projects']==[],'invented project')
        require(before['memories']==after['memories']==[],'invented memory')
        require(conserved_motor_exercise(after)==.008,'detailed exercise conserved')
        require(dose['source_qualified_hours']==span,'same source exposure')
        require(dose['required_nutrition_support'][0]['end_provision_not_retroactive'],'material boundary')
        require(rt.verify()['valid'],'valid ledger')
        outcome={'opening':opening,'age':after['age_days'],'source_hours':dose['source_qualified_hours'],
                 'supported_hours':dose['supported_hours'],'nutrition_bound':dose['required_nutrition_support'][0]['unclamped_no_provision_bound_model'],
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
    high,low=[arm(Path(d)/str(x),x) for x in (.78,.71)]
    require(high['source_hours']==low['source_hours'],'matched intended activity')
    require(high['supported_hours']>0 and low['supported_hours']==0,'material differentiation')
    require(high['readiness']>low['readiness'],'readiness from supported dose')
    require(high['attempt']=='SING' and low['attempt']=='WAIT','later actual choice')
    print(json.dumps({'supported':high,'unsupported':low},sort_keys=True,separators=(',',':')))
