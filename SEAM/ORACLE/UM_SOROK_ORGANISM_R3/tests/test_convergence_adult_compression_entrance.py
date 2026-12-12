"""First adult compressed election, with no reconstructed daily events."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from um_sorok_organism.parents import construct_parent
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import ValidatingSemanticService,CallbackLLMProvider
from um_sorok_organism.types import blank_world,copy
from um_sorok_organism.routine_sources import ADULT_TRIAL_CLASS,adult_trial_course_options
from um_sorok_organism.prospective_course_selection import prospective_course_packet
from um_sorok_organism.release_course_election import resolve_ordinary_own_course_election

def service(elect=True,rest=False):
    def callback(task,p):
        if task=='adult_constructor':
            return {'task':task,'forms':[{'id':'f','kind':'PRACTICE','content':'Ordinary work',
                'object':'work','cues':['work'],'enables':['WORK']}],
                'projects':[{'id':'p','object':'ordinary work','means':['WORK'],'priority':.5,'status':'active'}],
                'fictional_practice_periods':[{'past_period_ref':'former-work','operation':'WORK',
                    'location':'workshop','duration_days':120,'participation_fraction':.5}]}
        if task=='prospective_course_election':
            options=[q['option'] for q in p['options'] if q['scope']=='ORDINARY_OWN'
                     and q['option'].get('source_grade')==ADULT_TRIAL_CLASS
                     and q['option']['operation']==('REST' if rest else 'WORK')
                     and q['option']['hours_per_active_day']==2.]
            return {'task':task,'selected_option_ids':[options[0]['option_id']] if elect and options else []}
        if task=='actor_attempt':return {'task':task,'action':'REST' if rest else 'WAIT'}
        if task=='development':return {'task':task,'candidates':[]}
        if task=='expression':return {'task':task,'surface':'An ordinary day.'}
        raise AssertionError(task)
    return ValidatingSemanticService(CallbackLLMProvider(callback))

class AdultCompressionEntrance(unittest.TestCase):
    def test_constructed_work_election_or_decline(self):
        for elect in (True,False):
            with self.subTest(elect=elect),TemporaryDirectory() as d:
                svc=service(elect);db=str(Path(d)/'life')
                a=construct_parent('parent','Parent',{'answers':{'q':'yes'}},svc)
                a['location']='workshop'
                w=blank_world()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    r.ledger.initialize(w,[a]);w=r.ledger.world()[1];a=r.ledger.actor('parent')[1]
                    before=copy(w.get('public_history',[]));episodes=copy(a['lived_genesis_episodes'])
                    offers=[q for q in adult_trial_course_options(w,a,7) if q['operation']=='WORK']
                    self.assertEqual(len(offers),3)
                    self.assertFalse(adult_trial_course_options(w,a,8))
                    x=copy(a);x['fictional_practice_period_refs']=[]
                    self.assertFalse(adult_trial_course_options(w,x,7))
                    x=copy(a);x['projects']=[]
                    self.assertFalse(adult_trial_course_options(w,x,7))
                    x=copy(w);x['sites']['workshop'].pop('controller')
                    self.assertFalse(adult_trial_course_options(x,a,7))
                    packet=prospective_course_packet(w,a,7)
                    self.assertTrue(any(q['option'].get('source_grade')==ADULT_TRIAL_CLASS for q in packet['options']))
                    self.assertFalse(w['routine_source_registry'])
                    raw=resolve_ordinary_own_course_election(w,a,7,[offers[0]['option_id']])
                    with self.assertRaises(ValueError):r.background(7,raw,electing_actor_ids=['parent'])
                    self.assertEqual(r.ledger.world()[1],w)
                    result=r.background(7,[],electing_actor_ids=['parent'])
                    new=r.ledger.world()[1];person=r.ledger.actor('parent')[1]
                    self.assertEqual(new['clock'],w['clock']+7)
                    self.assertEqual(new['public_history'],before)
                    self.assertEqual(person['lived_genesis_episodes'],episodes)
                    wages=new.get('wage_labor_periods',[])
                    self.assertEqual(len(wages),int(elect))
                    if elect:
                        self.assertGreater(wages[0]['actual_paid_model'],0)
                        p=result['period']['processes'][0]
                        self.assertEqual(p['hours_per_active_day'],2.)
                        source=new['routine_source_registry'][p['source_ref']]
                        self.assertEqual(source['evidence_class'],ADULT_TRIAL_CLASS)
                        self.assertEqual(source['through_clock'],new['clock'])
                    else:self.assertFalse(new['routine_source_registry'])
                    self.assertTrue(r.verify()['valid'])
                    snap=(r.ledger.world(),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:self.assertEqual((r.ledger.world(),r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
                finally:r.close()

    def test_actual_project_free_rest_can_open_period_without_inventing_project(self):
        with TemporaryDirectory() as d:
            svc=service(rest=True);a=construct_parent('parent','Parent',{'answers':{'q':'yes'}},svc)
            a['body']['rest']=.15
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=svc)
            try:
                r.ledger.initialize(blank_world(),[a])
                self.assertEqual(r.step('parent')['attempt'],'REST')
                w=r.ledger.world()[1];a=r.ledger.actor('parent')[1]
                offers=[q for q in adult_trial_course_options(w,a,7) if q['operation']=='REST']
                self.assertEqual(len(offers),3)
                self.assertTrue(all(q['project_ref'] is None for q in offers))
                result=r.background(7,[],electing_actor_ids=['parent'])
                self.assertTrue(result['period']['rest_recovery_period_refs'])
                self.assertEqual(r.ledger.actor('parent')[1]['projects'],a['projects'])
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
