"""Actual independently financed breach of paid access is not automatic reconstitution."""
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from tests.test_h179_compensated_cultural_contribution import paid_habitat,neutral
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import drop_in_ref,history,next_boundary
from um_sorok_organism.labor_dependency import work_permission

class IndependentServiceBreach(unittest.TestCase):
    def test_employer_actual_restriction_prior_receipt_unpaid_activity_and_release(self):
        with TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(neutral)))
            try:
                w,spec=paid_habitat(3.0);r.ledger.initialize(w,[adult('a','A','workshop'),adult('b','B','workshop')])
                refs=r.register_sourcefree_work_regime(spec)
                for n in (refs['terms_notice_ref'],'song-notice'):
                    self.assertEqual(r.step('a',requested_action='INSPECT',object_ref=n)['status'],'PERFORMED')
                self.assertEqual(r.step('a',requested_action='ACCEPT_WORK_TERMS')['status'],'PERFORMED')
                first=drop_in_ref('song',2);second=drop_in_ref('song',22)
                self.assertEqual(r.step('a',requested_action='SING',object_ref=first)['status'],'PERFORMED')
                old=history(r.ledger.world()[1])[4][first]['a']
                while r.ledger.world()[1]['clock']<22:
                    w=r.ledger.world()[1];now=w['clock'];cut=next_boundary(w,22-now)
                    r.background((cut['at'] if cut else 22)-now)
                self.assertEqual(r.step('b',requested_action='SUSPEND_WAGE_WORK',target='a')['status'],'PERFORMED')
                w=r.ledger.world()[1]
                self.assertEqual(work_permission(w,'a','workshop',service_program_ref='song'),'EMPLOYER_SANCTION_PREVENTS_PAID_WORK')
                self.assertEqual(history(w)[4][first]['a'],old)
                bad=deepcopy(w);bad['work_regimes']['workshop']['suspensions'][-1]['service_payment_ref']='forged'
                with self.assertRaisesRegex(ValueError,'SANCTION_SOURCE_DIVERGENCE'):
                    work_permission(bad,'a','workshop',service_program_ref='song')
                n=len(w['material_claims'])
                self.assertEqual(r.step('a',requested_action='SING',object_ref=second)['status'],'BLOCKED')
                self.assertNotIn(second,history(r.ledger.world()[1])[4])
                self.assertEqual(r.step('a',requested_action='SING')['status'],'PERFORMED')
                self.assertEqual(len(r.ledger.world()[1]['material_claims']),n)
                while work_permission(r.ledger.world()[1],'a','workshop',service_program_ref='song')=='EMPLOYER_SANCTION_PREVENTS_PAID_WORK':
                    self.assertEqual(r.step('a',requested_action='REST')['status'],'PERFORMED')
                self.assertEqual(r.step('a',requested_action='SING',object_ref=second)['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(history(w)[4][first]['a'],old)
                self.assertEqual(history(w)[4][second]['a']['paid_service_basis']['wage_paid'],.25)
                self.assertFalse(r.ledger.actor('a')[1]['projects']);self.assertTrue(r.verify()['valid'])
            finally:r.close()
