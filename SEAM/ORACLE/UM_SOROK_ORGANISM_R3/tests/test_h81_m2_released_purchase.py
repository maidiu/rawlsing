"""Released care time supports purchases and meals without retroactive food or cash."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.dependent_care import SUPPLEMENTAL_POLICY
from um_sorok_organism.released_care_time import release_time_use_history
from test_h42_m2_dependent_care import fixture,do,offer

class ReleasedPurchase(unittest.TestCase):
    def test_acquired_purchase_and_meal_use_distinct_material_times(self):
        choice={'op':'BUY_FOOD'}
        def model(task,p):
            if task=='actor_attempt':
                for q in p['practical_options']:
                    if q['operation']==choice['op'] and q['project_id']==('shopping' if choice['op']=='BUY_FOOD' else 'own-meals') and q.get('selected_self_meal_source') in (None,'GIVER_HELD_FOOD'):return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                for q in p.get('historically_possible_recurrent_routines',[]):
                    if q['basis']['operation'] in ('EAT','BUY_FOOD'):return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':90,'hours_per_active_day':1.,'provisional_exposure_fraction':1.,'food_units_per_active_day':1.}]}
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        results={}
        with tempfile.TemporaryDirectory() as d:
            for mode,opening,stock in [('full',.5,2),('reverse',.5,2),('cash_short',0.,2),('stock_short',.5,1),('no_support',.5,2)]:
                choice['op']='BUY_FOOD';r=ConstitutiveRuntime(str(Path(d)/mode),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,p=fixture();w['dependent_care_programs']['nursery'].update(duration=30,supplemental_guardian_care={'policy':SUPPLEMENTAL_POLICY,'pairs':[{'guardian':'mother','child':'nadia'}]});w['holdings']['mother']['food']=0.;w['accounts']['mother']=.75+opening;w['sites']['workshop']['food']=stock+3
                    for a in p:
                        if a['id']=='mother':a['projects'] += [{'id':'own-meals','object':'own nourishment','means':['EAT'],'status':'active'},{'id':'work','object':'livelihood','means':['WORK'],'status':'active'}]
                        if a['id']=='neighbor':a['projects'].append({'id':'nursery-care','object':'care','means':['CARE'],'status':'active'})
                    r.ledger.initialize(w,p);do(r,'mother','CARRY_CHILD','nadia','workshop');_,o=offer(r);do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)
                    for _ in range(3):self.assertEqual((r.step('mother')['attempt']),'BUY_FOOD')
                    choice['op']='EAT'
                    for _ in range(3):self.assertEqual((r.step('mother')['attempt']),'EAT')
                    acquired={q['kind']:q for q in acquired_routine_processes(r.ledger.world()[1])};self.assertEqual(set(acquired),{'QUALIFIED_SELF_MEAL','QUALIFIED_FOOD_PURCHASE'});self.assertEqual(r.ledger.world()[1]['holdings']['mother']['food'],0.)
                    start=r.ledger.world()[1]['clock'];rows=[]
                    for a,kind,h in [('mother','QUALIFIED_REPRODUCTIVE_CARE',16),('neighbor','QUALIFIED_REPRODUCTIVE_CARE',4),('mother','QUALIFIED_WAGE_LABOR',2)]:
                        src=r.register_historical_routine_source({'kind':kind,'actor':a,'location':'workshop','start_clock':start,'end_clock':start+10,'max_hours_per_active_day':h,'description':'qualified continuing course'})
                        q={'kind':kind,'actor':a,'location':'workshop','source_ref':src['source_ref'],'hours_per_active_day':h,'provisional_exposure_fraction':1.}
                        if kind=='QUALIFIED_REPRODUCTIVE_CARE':q['recipient']='nadia'
                        else:q['contingent_on_guardian_release']=True
                        if a=='neighbor' and mode=='no_support':continue
                        rows.append(q)
                    for q in acquired.values():rows.append({**q,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE','contingent_on_guardian_release':True})
                    before=r.ledger.world()[1];r.background(2,list(reversed(rows)) if mode=='reverse' else rows);w=r.ledger.world()[1];alloc=w['historical_time_allocations'][-1];uses=release_time_use_history(w)
                    self.assertEqual(w['public_history'],before['public_history']);self.assertEqual(alloc['actor_hour_claims_per_day']['mother'],16.);self.assertAlmostEqual(sum(w['accounts'].values()),sum(before['accounts'].values()))
                    if mode!='no_support':
                        self.assertEqual(len(uses),3);self.assertTrue(all(q['total_explicit_course_hours']==8. and q['unused_released_hours']==0. for q in uses.values()))
                        meal,=w['material_self_meal_periods'];buy,=w['material_purchase_periods'];self.assertEqual(meal['consumed_food_units'],0.);self.assertEqual(meal['actual_recipient_nutrition_gain'],0.)
                        amount=0. if mode=='cash_short' else float(stock);self.assertEqual(buy['purchased_food_units'],amount);self.assertEqual(w['holdings']['mother']['food'],amount);self.assertEqual(buy['released_time_purchase_basis']['opening_cash'],opening);self.assertGreater(buy['released_time_purchase_basis']['cash_before_purchase_settlement'],opening)
                        bad=deepcopy(w);bad['material_purchase_periods'][0]['released_time_purchase_basis']['opening_cash']=99.
                        with self.assertRaisesRegex(ValueError,'ACTUAL_PURCHASE'):release_time_use_history(bad)
                        results[mode]=(sorted(uses),buy,meal,w['accounts'],r.ledger.actor('mother')[1]['body'])
                        later=[q for q in rows if q['kind'] not in ('QUALIFIED_WAGE_LABOR','QUALIFIED_FOOD_PURCHASE')];r.background(2,later);w=r.ledger.world()[1];self.assertEqual(w['material_self_meal_periods'][-1]['consumed_food_units'],amount);self.assertEqual(w['holdings']['mother']['food'],0.);self.assertEqual(len(release_time_use_history(w)),4)
                    else:self.assertFalse(uses);self.assertFalse(w.get('material_purchase_periods'));self.assertFalse(w.get('material_self_meal_periods'))
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
            self.assertEqual(results['full'],results['reverse'])
