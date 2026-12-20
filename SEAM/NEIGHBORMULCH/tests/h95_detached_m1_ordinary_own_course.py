"""An acquired own meal does not require childcare release or another's choice."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.prospective_course_selection import prospective_course_packet
from um_sorok_organism.released_care_time import release_time_use_history
from test_h42_m2_dependent_care import fixture

class IndependentOrdinaryOwnCourse(unittest.TestCase):
    def test_own_acquired_meal_election_spends_ordinary_time_and_food(self):
        def model(task,p):
            if task=='prospective_course_election':
                return {'task':task,'selected_option_ids':[] if mode=='abstain' else [q['option']['option_id'] for q in p['options']]}
            if task=='actor_attempt':
                for q in p['practical_options']:
                    if q['operation']=='EAT' and q['project_id']=='own-meals' and q.get('selected_self_meal_source') in (None,'GIVER_HELD_FOOD'):
                        return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                for q in p.get('historically_possible_recurrent_routines',[]):
                    if q['basis']['operation']=='EAT':return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':90,'hours_per_active_day':1.,'provisional_exposure_fraction':1.,'food_units_per_active_day':1.}]}
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        with tempfile.TemporaryDirectory() as d:
            for mode,stock in [('full',2),('empty',0),('abstain',2),('overbooked',2)]:
                r=ConstitutiveRuntime(str(Path(d)/mode),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,p=fixture();w['holdings']['mother']['food']=stock+3
                    mother=next(a for a in p if a['id']=='mother');mother['projects'].append({'id':'own-meals','object':'own nourishment','means':['EAT'],'status':'active'})
                    r.ledger.initialize(w,p)
                    for _ in range(3):self.assertEqual(r.step('mother')['attempt'],'EAT')
                    w=r.ledger.world()[1];m=r.ledger.actor('mother')[1];meal,=[q for q in acquired_routine_processes(w) if q['kind']=='QUALIFIED_SELF_MEAL'];self.assertEqual(w['holdings']['mother']['food'],stock)
                    packet=prospective_course_packet(w,m,2);option,=packet['options'];self.assertEqual(option['scope'],'ORDINARY_OWN');self.assertNotIn('prior_own_statement',option['option'])
                    self.assertFalse(prospective_course_packet(w,r.ledger.actor('father')[1],2)['options'])
                    rows=[]
                    if mode=='overbooked':
                        start=w['clock'];src=r.register_historical_routine_source({'kind':'QUALIFIED_OTHER_OBLIGATION','actor':'mother','location':'home','start_clock':start,'end_clock':start+4,'max_hours_per_active_day':16,'description':'independent obligation'})
                        rows=[{'kind':'QUALIFIED_OTHER_OBLIGATION','actor':'mother','location':'home','source_ref':src['source_ref'],'hours_per_active_day':16.,'provisional_exposure_fraction':1.}]
                    snap=r.ledger.world()
                    with self.assertRaisesRegex(ValueError,'BASELINE_DUPLICATES_POLICY_DOMAIN'):
                        r.background(2,rows+[{**meal,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'}],electing_actor_ids=['mother'])
                    self.assertEqual(r.ledger.world(),snap)
                    out=r.background(2,rows,electing_actor_ids=['mother']);after=r.ledger.world()[1];period=out['period'];settled,=out['prospective_course_material_settlements'];status,=settled['outcomes']
                    self.assertEqual(status['status'],'NOT_ELECTED' if mode=='abstain' else 'ELECTED_BUT_WITHHELD' if mode=='overbooked' else 'ELECTED_AND_ALLOCATED')
                    self.assertFalse(release_time_use_history(after));self.assertEqual(after['public_history'],w['public_history'])
                    if mode in ('full','empty'):
                        row,=after['material_self_meal_periods'];self.assertEqual(row['consumed_food_units'],stock);proc,=period['processes'];self.assertEqual(proc['ordinary_own_course_option_ref'],option['option']['option_id']);self.assertEqual(period['actor_time_claims']['mother'],1.)
                        bad=deepcopy(after);bad['historical_periods'][-1]['processes'][0]['ordinary_own_course_option_ref']='forged'
                        with self.assertRaisesRegex(ValueError,'ORDINARY_OWN_ELECTION_HISTORICAL_BASIS_DIVERGENCE'):release_time_use_history(bad)
                    else:self.assertFalse(after.get('material_self_meal_periods'));self.assertEqual(after['holdings']['mother']['food'],stock)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
