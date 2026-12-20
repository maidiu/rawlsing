"""Released care effort can support actual own subsistence, not fictitious food."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.dependent_care import SUPPLEMENTAL_POLICY
from um_sorok_organism.released_care_time import release_time_use_history
from test_h42_m2_dependent_care import fixture,do,offer

class ReleasedOwnMeal(unittest.TestCase):
    def test_acquired_meal_requires_actual_time_and_food(self):
        def model(task,p):
            if task=='actor_attempt':
                for q in p['practical_options']:
                    if q['operation']=='EAT' and q['project_id']=='own-meals' and q.get('selected_self_meal_source') in (None,'GIVER_HELD_FOOD'):return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                for q in p.get('historically_possible_recurrent_routines',[]):
                    if q['basis']['operation']=='EAT':return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':90,'hours_per_active_day':1.,'provisional_exposure_fraction':1.,'food_units_per_active_day':1.}]}
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        results={}
        with tempfile.TemporaryDirectory() as d:
            for mode,stock in [('full',2),('reverse',2),('partial',1),('empty',0),('no_support',2),('no_choice',2)]:
                r=ConstitutiveRuntime(str(Path(d)/mode),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,p=fixture();w['dependent_care_programs']['nursery'].update(duration=20,supplemental_guardian_care={'policy':SUPPLEMENTAL_POLICY,'pairs':[{'guardian':'mother','child':'nadia'}]});w['holdings']['mother']['food']=stock+3
                    for a in p:
                        if a['id']=='mother':a['projects'].append({'id':'own-meals','object':'own nourishment','means':['EAT'],'status':'active'})
                        if a['id']=='neighbor':a['projects'].append({'id':'nursery-care','object':'care','means':['CARE'],'status':'active'})
                    r.ledger.initialize(w,p);do(r,'mother','CARRY_CHILD','nadia','workshop');_,o=offer(r);do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)
                    for _ in range(3):self.assertEqual((r.step('mother')['attempt']),'EAT')
                    meal,=[q for q in acquired_routine_processes(r.ledger.world()[1]) if q['kind']=='QUALIFIED_SELF_MEAL'];self.assertEqual(r.ledger.world()[1]['holdings']['mother']['food'],stock)
                    start=r.ledger.world()[1]['clock'];rows=[]
                    for a,h in [('mother',16),('neighbor',4)]:
                        src=r.register_historical_routine_source({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':a,'location':'workshop','start_clock':start,'end_clock':start+10,'max_hours_per_active_day':h,'description':'qualified care'})
                        if a=='neighbor' and mode=='no_support':continue
                        rows.append({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':a,'recipient':'nadia','location':'workshop','source_ref':src['source_ref'],'hours_per_active_day':h,'provisional_exposure_fraction':1.})
                    if mode!='no_choice':rows.append({**meal,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE','contingent_on_guardian_release':True})
                    before=r.ledger.world()[1];r.background(2,list(reversed(rows)) if mode=='reverse' else rows);w=r.ledger.world()[1];alloc=w['historical_time_allocations'][-1];uses=release_time_use_history(w)
                    self.assertEqual(w['public_history'],before['public_history']);self.assertEqual(alloc['actor_hour_claims_per_day']['mother'],16.)
                    if mode not in ('no_support','no_choice'):
                        u,=uses.values();q,=w['material_self_meal_periods'];self.assertEqual((u['explicit_course_hours'],u['unused_released_hours']),(2.,6.));self.assertEqual((q['requested_food_units'],q['consumed_food_units'],q['uncovered_food_units']),(2.,float(stock),2.-stock));self.assertEqual(w['holdings']['mother']['food'],0.);self.assertEqual(q['giver'],q['recipient']);self.assertEqual(bool(q['actual_recipient_nutrition_gain']),bool(stock))
                        results[mode]=(u,q,r.ledger.actor('mother')[1]['body'])
                        bad=deepcopy(w);bad['material_self_meal_periods'][0]['consumed_food_units']=99.
                        with self.assertRaisesRegex(ValueError,'ACTUAL_MEAL'):release_time_use_history(bad)
                    else:self.assertFalse(uses);self.assertFalse(w.get('material_self_meal_periods'));self.assertEqual(w['holdings']['mother']['food'],stock)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
            self.assertEqual(results['full'],results['reverse'])
