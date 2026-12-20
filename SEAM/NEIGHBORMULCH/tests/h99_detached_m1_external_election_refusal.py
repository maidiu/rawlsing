"""Receive AG89/90 authority repair on the actual H98 successor."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.release_course_election import ordinary_own_course_options,resolve_ordinary_own_course_election
from test_h42_m2_dependent_care import fixture

class ExternalElectionRefusal(unittest.TestCase):
    def test_raw_or_resolved_baseline_cannot_replace_actual_policy(self):
        calls=[]
        def model(task,p):
            if task=='actor_attempt':
                q=next(x for x in p['practical_options'] if x['operation']=='EAT' and x['project_id']=='meal' and x.get('selected_self_meal_source') in (None,'GIVER_HELD_FOOD'))
                return {'task':task,'practical_option_id':q['option_id']}
            if task=='development':
                for q in p.get('historically_possible_recurrent_routines',[]):
                    if q['basis']['operation']=='EAT':return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':30,'hours_per_active_day':1.,'provisional_exposure_fraction':1.,'food_units_per_active_day':1.}]}
                return {'task':task,'candidates':[]}
            if task=='prospective_course_election':
                calls.append(p['actor']['id']);return {'task':task,'selected_option_ids':[q['option']['option_id'] for q in p['options']]}
            if task=='expression':return {'task':task,'surface':'A meal.'}
            raise AssertionError(task)
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
            try:
                w,p=fixture();w['holdings']['mother']['food']=5.;next(a for a in p if a['id']=='mother')['projects'].append({'id':'meal','object':'own food','means':['EAT'],'status':'active'});r.ledger.initialize(w,p)
                for _ in range(3):self.assertEqual(r.step('mother')['status'],'PERFORMED')
                w=r.ledger.world()[1];m=r.ledger.actor('mother')[1];source,=acquired_routine_processes(w);q,=ordinary_own_course_options(w,m,2)
                raw={**source,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE','contingent_on_guardian_release':True}
                resolved,=resolve_ordinary_own_course_election(w,m,2,[q['option_id']]);snap=r.ledger.world()
                for row in (raw,resolved):
                    for roster in ([],['mother'],['father']):
                        with self.assertRaisesRegex(ValueError,'BASELINE_EXTERNAL_ELECTION_AUTHORITY'):r.background(2,[row],electing_actor_ids=roster)
                        self.assertEqual(r.ledger.world(),snap);self.assertEqual(calls,[])
                x=r.background(2,[],electing_actor_ids=['mother']);self.assertEqual(calls,['mother']);self.assertEqual(x['period']['processes'][0]['ordinary_own_course_option_ref'],q['option_id']);self.assertEqual(r.ledger.world()[1]['holdings']['mother']['food'],0.);self.assertTrue(r.verify()['valid'])
            finally:r.close()
