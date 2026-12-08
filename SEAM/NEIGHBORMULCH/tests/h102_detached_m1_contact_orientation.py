"""Actually received tactile contact affords a distinct selected bodily response."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.bodily_care_contact import POLICY,response_ref
from test_h42_m2_dependent_care import fixture,do

class ContactOrientation(unittest.TestCase):
    def test_own_current_contact_source_is_not_replayed_or_externally_rebound(self):
        received=[]
        def model(task,p):
            if task=='actor_attempt':
                for q in p['practical_options']:
                    if mode!='abstain' and q.get('grounds_status')=='OWN_RECEIVED_NONLEXICAL_CONTACT_ORIENTATION':return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                if p['actor']['id']=='nadia':received.append(deepcopy(p['experience']))
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        with tempfile.TemporaryDirectory() as d:
            for mode in ('orient','abstain','expired','low_sensor'):
                received.clear();r=ConstitutiveRuntime(str(Path(d)/mode),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,p=fixture();child=next(a for a in p if a['id']=='nadia');child['body']['comfort']=.25
                    if mode=='low_sensor':child['body']['sensor']=.1
                    w['sites']['home']['direct_care_contact']={'policy':POLICY,'source_ref':'contact-fixture','quality':'gentle pressure','threshold':.2};w['sites']['home']['ordinary_environment']={'source_ref':'dark-room-fixture','origin_clock':0,'phases':[{'ticks':20,'light':'dark','sound_path':'audible'},{'ticks':20,'light':'lit','sound_path':'audible'}]}
                    r.ledger.initialize(w,p);do(r,'mother','CARE','nadia');w=r.ledger.world()[1];raw,=[c for c in w['cues'] if c['kind']=='care_bodily_contact'];ref=response_ref('nadia',raw)
                    if mode=='expired':do(r,'father','WAIT')
                    if mode=='orient':
                        snap=r.ledger.world()
                        with self.assertRaisesRegex(ValueError,'CONTACT_ORIENTATION_CANNOT_BE_EXTERNALLY_REBOUND'):r.step('nadia',object_ref='other')
                        self.assertEqual(r.ledger.world(),snap)
                    x=r.step('nadia');w=r.ledger.world()[1]
                    self.assertEqual(x['attempt'],'ORIENT' if mode=='orient' else 'WAIT');signs=[c for e in received for c in e['perceived_cues'] if c.get('prior_contact_cue_ref')]
                    self.assertEqual(len(signs),1 if mode=='orient' else 0)
                    if signs:
                        self.assertEqual(signs[0]['prior_contact_cue_ref'],raw['id']);self.assertTrue(signs[0]['no_second_contact_inferred']);self.assertEqual(signs[0]['source_actor'],'nadia');self.assertEqual(w['public_history'][-1]['object_ref'],ref)
                    self.assertEqual(len([c for c in w['cues'] if c['kind']=='care_bodily_contact']),1)
                    x=do(r,'nadia','ORIENT',obj=ref);self.assertEqual(x['status'],'BLOCKED');self.assertTrue(r.verify()['valid'])
                finally:r.close()
