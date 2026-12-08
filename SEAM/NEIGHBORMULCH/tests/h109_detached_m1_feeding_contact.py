"""Actual material feeding, not generic care or an unsuccessful request."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.bodily_care_contact import FEED_POLICY,FEED_KIND,POLICY
from um_sorok_organism.constitution import actor_access
from test_h42_m2_dependent_care import fixture,do

class FeedingContact(unittest.TestCase):
    def test_actual_finite_feeding_contact_distinct_from_generic_touch(self):
        experiences=[]
        def model(task,p):
            if task=='actor_attempt':
                if p['actor']['id']=='mother' and p.get('requesting_actor')=='nadia':return {'task':task,'action':'FEED'}
                for q in p['practical_options']:
                    if q.get('grounds_status')=='OWN_RECEIVED_NONLEXICAL_CONTACT_ORIENTATION':return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                if p['actor']['id']=='nadia':experiences.append(deepcopy(p['experience']))
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        with tempfile.TemporaryDirectory() as d:
            for mode in ('direct','response','dark_response','empty','low_sensor','no_policy','care'):
                experiences.clear();r=ConstitutiveRuntime(str(Path(d)/mode),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,p=fixture();child=next(a for a in p if a['id']=='nadia');child['body']['comfort']=.25;w['holdings']['mother']['food']=0 if mode=='empty' else 2.
                    if mode=='empty':w['sites']['home'].update(food=0,mutual_aid_food=0)
                    if mode=='low_sensor':child['body']['sensor']=.1
                    if mode!='no_policy':w['sites']['home']['direct_feeding_contact']={'policy':FEED_POLICY,'source_ref':'food-fixture','quality':'smooth','threshold':.2}
                    w['sites']['home']['direct_care_contact']={'policy':POLICY,'source_ref':'care-fixture','quality':'smooth','threshold':.2}
                    if mode=='dark_response':w['sites']['home']['ordinary_environment']={'source_ref':'dark-room','origin_clock':0,'phases':[{'ticks':20,'light':'dark','sound_path':'audible'},{'ticks':20,'light':'lit','sound_path':'audible'}]}
                    r.ledger.initialize(w,p);before=r.ledger.actor('nadia')[1]['body']['nutrition']
                    x=do(r,'nadia','SIGNAL','mother') if mode in ('response','dark_response') else do(r,'mother','CARE' if mode=='care' else 'FEED','nadia')
                    w=r.ledger.world()[1];child=r.ledger.actor('nadia')[1];raw=[c for c in w['cues'] if c['kind']==FEED_KIND];seen=[c for e in experiences for c in e['perceived_cues'] if c['kind']==FEED_KIND]
                    self.assertEqual(len(raw),0 if mode in ('empty','no_policy','care') else 1)
                    self.assertEqual(len(seen),1 if mode in ('direct','response','dark_response') else 0)
                    if mode in ('empty','care'):self.assertLessEqual(child['body']['nutrition'],before);self.assertFalse(w.get('material_feeding_events'))
                    else:self.assertGreater(child['body']['nutrition'],before)
                    if seen:
                        self.assertEqual(seen[0]['tags'],['bodily_feeding_contact','feeding_contact_quality:smooth']);self.assertIsNone(seen[0]['source_actor']);self.assertNotIn('feeding_contact_material_ref',seen[0])
                        self.assertFalse(any(c['kind']==FEED_KIND for c in actor_access(r.ledger.actor('father')[1],w).cues))
                        if mode=='dark_response':self.assertFalse(any('actor_accessible_care_responder_ref' in c for c in experiences[-1]['perceived_cues']));self.assertFalse(child['experienced_care_events'])
                    x=r.step('nadia');self.assertEqual(x['attempt'],'ORIENT' if seen or mode=='care' else 'WAIT')
                    if seen:
                        q,=[c for c in experiences[-1]['perceived_cues'] if c.get('prior_contact_kind')==FEED_KIND];self.assertEqual(q['tags'],['orient','contact_orientation','feeding_contact_quality:smooth'])
                        self.assertEqual(len(r.ledger.world()[1]['material_feeding_events']),1)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
