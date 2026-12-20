"""Own nourishment and particular feeding compete for finite stock and released time."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.dependent_care import SUPPLEMENTAL_POLICY
from um_sorok_organism.released_care_time import release_time_use_history
from test_h42_m2_dependent_care import fixture,do,offer

class ReleasedParticularFeeding(unittest.TestCase):
    def test_actual_distinct_provision_against_same_stock(self):
        choice={'op':'EAT'}
        def model(task,p):
            if task=='actor_attempt':
                for q in p['practical_options']:
                    if q['operation']==choice['op'] and q['project_id']==('own-meals' if choice['op']=='EAT' else 'care') and q.get('selected_self_meal_source') in (None,'GIVER_HELD_FOOD') and q.get('selected_feeding_source') in (None,'GIVER_HELD_FOOD'):return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                for q in p.get('historically_possible_recurrent_routines',[]):
                    if q['basis']['operation'] in ('EAT','FEED'):return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':90,'hours_per_active_day':1.,'provisional_exposure_fraction':1.,'food_units_per_active_day':1.}]}
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        results={}
        with tempfile.TemporaryDirectory() as d:
            for mode in ('both','reverse','own_only','child_only','no_support'):
                choice['op']='EAT';r=ConstitutiveRuntime(str(Path(d)/mode),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,p=fixture();w['dependent_care_programs']['nursery'].update(duration=30,supplemental_guardian_care={'policy':SUPPLEMENTAL_POLICY,'pairs':[{'guardian':'mother','child':'nadia'}]});w['holdings']['mother']['food']=8
                    for a in p:
                        if a['id']=='mother':a['projects'].append({'id':'own-meals','object':'own nourishment','means':['EAT'],'status':'active'})
                        if a['id']=='neighbor':a['projects'].append({'id':'nursery-care','object':'care','means':['CARE'],'status':'active'})
                    r.ledger.initialize(w,p);do(r,'mother','CARRY_CHILD','nadia','workshop');_,o=offer(r);do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)
                    for _ in range(3):self.assertEqual((r.step('mother')['attempt']),'EAT')
                    choice['op']='FEED'
                    for _ in range(3):self.assertEqual((r.step('mother')['attempt']),'FEED')
                    acquired={q['kind']:q for q in acquired_routine_processes(r.ledger.world()[1])};self.assertEqual(set(acquired),{'QUALIFIED_SELF_MEAL','QUALIFIED_MATERIAL_FEEDING'});self.assertEqual(r.ledger.world()[1]['holdings']['mother']['food'],2.)
                    start=r.ledger.world()[1]['clock'];rows=[]
                    for a,h in [('mother',16),('neighbor',4)]:
                        src=r.register_historical_routine_source({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':a,'location':'workshop','start_clock':start,'end_clock':start+10,'max_hours_per_active_day':h,'description':'qualified continuing care'})
                        if a=='neighbor' and mode=='no_support':continue
                        rows.append({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':a,'recipient':'nadia','location':'workshop','source_ref':src['source_ref'],'hours_per_active_day':h,'provisional_exposure_fraction':1.})
                    for k,q in acquired.items():
                        if (mode=='own_only' and k=='QUALIFIED_MATERIAL_FEEDING') or (mode=='child_only' and k=='QUALIFIED_SELF_MEAL'):continue
                        rows.append({**q,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE','contingent_on_guardian_release':True})
                    before=r.ledger.world()[1];r.background(2,list(reversed(rows)) if mode=='reverse' else rows);w=r.ledger.world()[1];alloc=w['historical_time_allocations'][-1];uses=release_time_use_history(w)
                    self.assertEqual(w['public_history'],before['public_history']);self.assertEqual(alloc['actor_hour_claims_per_day']['mother'],16.)
                    own=w.get('material_self_meal_periods',[]);child=w.get('material_provisioning_periods',[])
                    if mode in ('both','reverse'):
                        self.assertEqual(len(uses),2);self.assertTrue(all(q['total_explicit_course_hours']==4. and q['unused_released_hours']==4. for q in uses.values()));self.assertEqual((own[0]['consumed_food_units'],child[0]['consumed_food_units']),(1.,1.));self.assertEqual(child[0]['recipient'],'nadia');self.assertEqual(own[0]['recipient'],'mother')
                        bad=deepcopy(w);bad['material_provisioning_periods'][0]['recipient']='father'
                        with self.assertRaisesRegex(ValueError,'ACTUAL_FEEDING'):release_time_use_history(bad)
                        results[mode]=(sorted(uses),own,child,{k:v['body'] for k,v in r.ledger.actors().items()})
                    elif mode=='own_only':self.assertEqual(own[0]['consumed_food_units'],2.);self.assertFalse(child)
                    elif mode=='child_only':self.assertEqual(child[0]['consumed_food_units'],2.);self.assertFalse(own)
                    else:self.assertFalse(uses);self.assertFalse(own);self.assertFalse(child)
                    self.assertEqual(w['holdings']['mother']['food'],2. if mode=='no_support' else 0.);self.assertTrue(r.verify()['valid'])
                finally:r.close()
            self.assertEqual(results['both'],results['reverse'])
