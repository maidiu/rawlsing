"""Free ordinary life, no prescribed charter, routine or adult destination."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService

class FreeOrdinaryLife(unittest.TestCase):
    def test_actual_free_acts_not_injected_acts_and_optional_takeup(self):
        for mode in ('accept','abstain','injected'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                stage={'notice':False,'trial':False,'takeup':False,'recruit':False}
                issued=[];takeups=[];selected=[]
                def policy(task,p):
                    if task=='expression':return {'task':task,'surface':'Ordinary activity.'}
                    if task=='actor_attempt':
                        if stage['trial']:
                            rows=[q for q in p['possible_end_trials'] if q.get('ordinary_course_basis_ref')]
                            return {'task':task,'possible_end_trial_id':rows[0]['trial_id']} if rows else {'task':task,'action':'WAIT'}
                        if stage['recruit']:
                            rows=[q for q in p['practical_options'] if q.get('project_id') and q['operation']=='SING'
                                  and q['world_request']['material_object_ref'] is None and q['world_request']['addressed_party_ref'] is None]
                            if rows:
                                selected.append(rows[0])
                                return {'task':task,'practical_option_id':rows[0]['option_id']}
                            return {'task':task,'action':'WAIT'}
                        return {'task':task,'action':'SING'}
                    if task=='development':
                        if stage['notice']:
                            rows=[q for q in p.get('historically_possible_ordinary_course_ends',[])
                                  if q['source'].get('source_kind')=='PERSONALLY_LIVED_FREE_ACTIVITY']
                            issued.extend(rows)
                            if rows and mode=='accept':
                                q=rows[0]
                                return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END',
                                    'possible_object':'Explore singing again','possible_means':['SING'],
                                    'cue_terms':['sing'],'perceived_cue_ref':q['perceived_cue_ref'],
                                    'ordinary_course_end_basis':q}]}
                        if stage['takeup']:
                            rows=p.get('historically_possible_ordinary_course_takeups',[])
                            takeups.extend(rows)
                            if rows and mode=='accept':return {'task':task,'candidates':[rows[0]]}
                        return {'task':task,'candidates':[]}
                    raise AssertionError(task)
                svc=ValidatingSemanticService(CallbackLLMProvider(policy));db=Path(d)/'life'
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    r.ledger.initialize(blank_world(),[adult('a','A')])
                    # An externally supplied initial physical exercise is not
                    # independent psychological selection and never qualifies.
                    self.assertEqual(r.step('a',requested_action='SING')['status'],'PERFORMED')
                    for i in range(2):
                        self.assertEqual(r.step('a',requested_action='SING' if mode=='injected' else None)['status'],'PERFORMED')
                    stage['notice']=True
                    self.assertEqual(r.step('a')['status'],'PERFORMED');stage['notice']=False
                    self.assertEqual(bool(issued),mode!='injected')
                    self.assertFalse(r.ledger.actor('a')[1]['projects'])
                    if issued:self.assertEqual(len(issued[0]['source']['prior_receipts']),2)
                    stage['trial']=True
                    self.assertEqual(r.step('a')['attempt'],'SING' if mode=='accept' else 'WAIT');stage['trial']=False
                    stage['takeup']=True
                    self.assertEqual(r.step('a')['status'],'PERFORMED');stage['takeup']=False
                    self.assertEqual(bool(takeups),mode=='accept')
                    self.assertEqual(bool(r.ledger.actor('a')[1]['projects']),mode=='accept')
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                    stage['recruit']=True
                    self.assertEqual(r.step('a')['attempt'],'SING' if mode=='accept' else 'WAIT')
                    self.assertEqual(bool(selected),mode=='accept')
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
