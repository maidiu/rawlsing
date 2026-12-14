"""RUH: equal livelihood, historically unequal power of further practice."""
import tempfile, unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.historical_social_reproduction import qualified_routine_time_obstruction

class MaterialAcquisition(unittest.TestCase):
    def test_equal_wage_different_scope_for_joint_practice(self):
        results={}
        for arm in ('available','crowded','nonformation'):
            with self.subTest(arm=arm),tempfile.TemporaryDirectory() as d:
                state={'acquire':arm!='nonformation'}
                def model(task,p):
                    if task=='actor_attempt':
                        for q in p['practical_options']:
                            if q['operation']=='SING' and q['project_id']=='song':return {'task':task,'practical_option_id':q['option_id']}
                        return {'task':task,'action':'WAIT'}
                    if task=='development':
                        for q in p.get('historically_possible_recurrent_routines',[]):
                            if state['acquire'] and q['basis'].get('coactivity_partner'):
                                return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':90,'hours_per_active_day':4.,'provisional_exposure_fraction':1.}]}
                        return {'task':task,'candidates':[]}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    raise AssertionError(task)
                r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w=blank_world();w['accounts']['workshop_steward']=10.;w['accounts']['father']=0.
                    father=adult('father','Father','workshop');mother=adult('mother','Mother','workshop');child=newborn('nadia','Nadia');child['location']='workshop'
                    for a,other in ((father,'mother'),(mother,'father')):
                        a['body'].update(rest=.99,nutrition=.9)
                        a['projects']=[{'id':'song','object':'shared song','means':['SING'],'addressed_party_ref':other,'status':'active'}]
                    father['projects'] += [{'id':'livelihood','object':'wage livelihood','means':['WORK'],'status':'active'},
                        {'id':'care','object':'care for Nadia','means':['CARE'],'addressed_party_ref':'nadia','status':'active'}]
                    r.ledger.initialize(w,[father,mother,child])
                    reg=r.register_sourcefree_work_regime({'grade':'EXPLICIT_SOURCEFREE_INSTITUTIONAL_SCENARIO','source_ref':'ruh-work',
                        'site':'workshop','controller':'workshop_steward','eligible_workers':['father'],'delegates':['father']})
                    for op,kw in [('INSPECT',{'object_ref':reg['terms_notice_ref']}),('ACCEPT_WORK_TERMS',{})]:
                        self.assertEqual(r.step('father',requested_action=op,**kw)['status'],'PERFORMED')
                    for _ in range(3):self.assertEqual(r.step('father')['attempt'],'SING')
                    rows=[{**q,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'} for q in acquired_routine_processes(r.ledger.world()[1])]
                    self.assertEqual(len(rows),0 if arm=='nonformation' else 2)
                    start=r.ledger.world()[1]['clock']
                    def authored(kind,actor,hours,**kw):
                        src=r.register_historical_routine_source({'kind':kind,'actor':actor,'location':'workshop',
                            'start_clock':start,'end_clock':start+2,'max_hours_per_active_day':hours,'description':'Independent ordinary material condition'})['source_ref']
                        return {'kind':kind,'actor':actor,'location':'workshop','source_ref':src,'hours_per_active_day':hours,'provisional_exposure_fraction':1.,**kw}
                    wage=authored('QUALIFIED_WAGE_LABOR','father',12)
                    care=authored('QUALIFIED_REPRODUCTIVE_CARE','father',4,recipient='nadia') if arm=='crowded' else None
                    before=r.ledger.world()[1]
                    p=r.background(2,[wage]+([care] if care else [])+rows)['period'];w=r.ledger.world()[1]
                    self.assertEqual(w['public_history'],before['public_history'])
                    paid=w['wage_labor_periods'][-1]['actual_paid_model']
                    results[arm]=(paid,w['accounts']['father'])
                    self.assertEqual(len(p['supported_practice_doses']),2 if arm=='available' else 0)
                    if arm=='crowded':
                        for q in rows:
                            b=qualified_routine_time_obstruction(w,p['id'],q['source_ref']);self.assertIsNotNone(b)
                            self.assertEqual(b['actual_competing_time_sources'][0]['actor'],'father')
                            facts=b['actual_competing_time_sources'][0]['competing_claims']
                            self.assertEqual({t['kind'] for t in facts},{'QUALIFIED_WAGE_LABOR','QUALIFIED_REPRODUCTIVE_CARE','QUALIFIED_ROUTINE_PRACTICE'})
                            self.assertEqual(next(t['actual_paid'] for t in facts if 'actual_paid' in t),paid)
                            bad=deepcopy(w);bad['wage_labor_periods']=[]
                            self.assertIsNone(qualified_routine_time_obstruction(bad,p['id'],q['source_ref']))
                        self.assertEqual(len(acquired_routine_processes(w)),2)
                        # The prior finite care and wage windows end. The same
                        # acquired company becomes exercisable, not re-acquired.
                        later=r.background(2,rows)['period']
                        self.assertEqual(len(later['supported_practice_doses']),2)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
        self.assertEqual(results['available'],results['crowded'])
        self.assertEqual(results['available'],results['nonformation'])
