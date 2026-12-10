"""Actual independent contingent care can be felt without seeing the respondent."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.bodily_care_contact import POLICY
from test_h42_m2_dependent_care import fixture,do

class ResponsiveContact(unittest.TestCase):
    def test_actual_response_contact_and_optional_orientation(self):
        experiences=[]
        def model(task,p):
            if task=='actor_attempt':
                if p['actor']['id']=='mother' and p.get('requesting_actor')=='nadia':
                    return {'task':task,'action':'WAIT' if mode=='wait' else 'REFUSE' if mode=='refuse' else 'CARE'}
                for q in p['practical_options']:
                    if q.get('grounds_status')=='OWN_RECEIVED_NONLEXICAL_CONTACT_ORIENTATION':return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                if p['actor']['id']=='nadia':experiences.append(deepcopy(p['experience']))
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        with tempfile.TemporaryDirectory() as d:
            for mode in ('lit','dark','wait','refuse','low_sensor','unmodeled'):
                experiences.clear();r=ConstitutiveRuntime(str(Path(d)/mode),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,p=fixture();child=next(a for a in p if a['id']=='nadia');child['body']['comfort']=.25
                    if mode=='low_sensor':child['body']['sensor']=.1
                    if mode!='unmodeled':w['sites']['home']['direct_care_contact']={'policy':POLICY,'source_ref':'responsive-contact-fixture','quality':'gentle pressure','threshold':.2}
                    if mode=='dark':w['sites']['home']['ordinary_environment']={'source_ref':'dark-room-fixture','origin_clock':0,'phases':[{'ticks':20,'light':'dark','sound_path':'audible'},{'ticks':20,'light':'lit','sound_path':'audible'}]}
                    r.ledger.initialize(w,p);x=do(r,'nadia','SIGNAL','mother');w=r.ledger.world()[1]
                    raw=[c for c in w['cues'] if c['kind']=='care_bodily_contact'];seen=[c for e in experiences for c in e['perceived_cues'] if c['kind']=='care_bodily_contact']
                    self.assertEqual(len(raw),0 if mode in ('wait','refuse','unmodeled') else 1)
                    self.assertEqual(len(seen),1 if mode in ('lit','dark') else 0)
                    self.assertEqual(x['status'],'PARTIAL' if mode in ('wait','refuse') else 'PERFORMED')
                    if raw:self.assertEqual(w['social_reproductive_labor'][-1]['settlement_kind'],'CONTINGENT_RESPONSE')
                    if seen:
                        self.assertIsNone(seen[0]['source_actor']);self.assertNotIn('care_contact_labor_ref',seen[0]);self.assertEqual(experiences[-1]['felt_effect'],'SOMATIC_CARE_CANDIDATE')
                        if mode=='dark':self.assertIsNone(experiences[-1]['reciprocated_partner'])
                    x=r.step('nadia');self.assertEqual(x['attempt'],'ORIENT' if seen else 'WAIT');self.assertTrue(r.verify()['valid'])
                finally:r.close()
