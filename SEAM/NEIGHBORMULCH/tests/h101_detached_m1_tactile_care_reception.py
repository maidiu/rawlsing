"""A prelinguistic body can encounter contact without seeing its source."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.bodily_care_contact import POLICY
from um_sorok_organism.constitution import actor_access
from test_h42_m2_dependent_care import fixture,do

class TactileCareReception(unittest.TestCase):
    def test_body_contact_not_visual_source_identification(self):
        experiences=[]
        def model(task,p):
            if task=='development':
                if p['actor']['id']=='nadia':experiences.append(deepcopy(p['experience']))
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':return {'task':task,'action':'WAIT'}
            raise AssertionError(task)
        with tempfile.TemporaryDirectory() as d:
            for mode in ('lit','dark','low_sensor','unmodeled','blocked'):
                experiences.clear();r=ConstitutiveRuntime(str(Path(d)/mode),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,p=fixture();child=next(a for a in p if a['id']=='nadia');child['body']['comfort']=.25
                    if mode=='low_sensor':child['body']['sensor']=.1
                    if mode!='unmodeled':w['sites']['home']['direct_care_contact']={'policy':POLICY,'source_ref':'bounded-contact-fixture','quality':'gentle pressure','threshold':.2}
                    if mode=='dark':w['sites']['home']['ordinary_environment']={'source_ref':'dark-room-fixture','origin_clock':0,'phases':[{'ticks':20,'light':'dark','sound_path':'audible'},{'ticks':20,'light':'lit','sound_path':'audible'}]}
                    r.ledger.initialize(w,p);before=r.ledger.actor('nadia')[1]['body']['comfort'];x=do(r,'mother','CARE','nadia' if mode!='blocked' else 'neighbor');after=r.ledger.actor('nadia')[1];w=r.ledger.world()[1]
                    raw=[c for c in w['cues'] if c['kind']=='care_bodily_contact'];seen=[c for e in experiences for c in e['perceived_cues'] if c['kind']=='care_bodily_contact']
                    self.assertEqual(len(raw),0 if mode in ('unmodeled','blocked') else 1)
                    self.assertEqual(len(seen),1 if mode in ('lit','dark') else 0)
                    if mode!='blocked':self.assertGreater(after['body']['comfort'],before);self.assertEqual(x['status'],'PERFORMED')
                    if seen:
                        self.assertEqual(seen[0]['source_actor'],None);self.assertNotIn('care_contact_labor_ref',seen[0]);self.assertEqual(seen[0]['contact_quality'],'gentle pressure')
                        self.assertFalse(any(c['kind']=='care_bodily_contact' for c in actor_access(r.ledger.actor('father')[1],w).cues))
                        bad=deepcopy(w);next(c for c in bad['cues'] if c['kind']=='care_bodily_contact')['contact_quality']='forged';self.assertFalse(any(c['kind']=='care_bodily_contact' for c in actor_access(after,bad).cues))
                    if mode=='dark':
                        self.assertFalse(any(c.get('kind')=='performed_care' for e in experiences for c in e['perceived_cues']));self.assertFalse(after['experienced_care_events']);self.assertEqual(after['body']['language'],0.)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
