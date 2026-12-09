"""Actual worker-only inquiry distinguishes settled cultural contribution from receipt."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from tests.test_h179_compensated_cultural_contribution import paid_habitat,neutral
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import drop_in_ref

class CompensatedServiceReceipt(unittest.TestCase):
    def test_own_private_earned_and_received_wage_not_other_or_motive(self):
        with TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(neutral)))
            try:
                w,spec=paid_habitat(.1);r.ledger.initialize(w,[adult('a','A','workshop'),adult('b','B','workshop')])
                refs=r.register_sourcefree_work_regime(spec);desk=refs['wage_inquiry_notice_ref']
                for n in (refs['terms_notice_ref'],'song-notice'):
                    self.assertEqual(r.step('a',requested_action='INSPECT',object_ref=n)['status'],'PERFORMED')
                self.assertEqual(r.step('a',requested_action='ACCEPT_WORK_TERMS')['status'],'PERFORMED')
                self.assertEqual(r.step('a',requested_action='SING',object_ref=drop_in_ref('song',2))['status'],'PERFORMED')
                self.assertEqual(r.step('b',requested_action='INSPECT',object_ref=desk)['status'],'BLOCKED')
                self.assertEqual(r.step('a',requested_action='INSPECT',object_ref=desk)['status'],'PERFORMED')
                w=r.ledger.world()[1]
                sign=next(c for c in w['cues'] if c.get('clock')==w['clock'] and 'own_wage_statement' in c.get('tags',[]))
                self.assertEqual(sign['private_to'],'a')
                self.assertIn('earned_service_wage:0.25000',sign['tags'])
                self.assertIn('received_service_wage_total:0.10000',sign['tags'])
                self.assertIn('outstanding_arrears:0.15000',sign['tags'])
                a=r.ledger.actor('a')[1];b=r.ledger.actor('b')[1]
                self.assertTrue(any(sign['id'] in q.get('received_cue_refs',[]) for q in a['evidence_paths']))
                self.assertFalse(any(sign['id'] in q.get('received_cue_refs',[]) for q in b['evidence_paths']))
                self.assertFalse(a['projects'])
                from copy import deepcopy
                from um_sorok_organism.world import project_recursive_actor_sign
                self.assertIsNotNone(project_recursive_actor_sign(w,a,sign,'workshop'))
                self.assertIsNone(project_recursive_actor_sign(w,b,sign,'workshop'))
                for field in ('earned_service_wage','received_service_wage_total','as_of_clock','worker'):
                    bad=deepcopy(sign);bad['own_service_wage_statement'][field]='forged'
                    self.assertIsNone(project_recursive_actor_sign(w,a,bad,'workshop'))
                bad=deepcopy(sign);bad['tags'].append('received_service_wage_total:99')
                self.assertIsNone(project_recursive_actor_sign(w,a,bad,'workshop'))
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
