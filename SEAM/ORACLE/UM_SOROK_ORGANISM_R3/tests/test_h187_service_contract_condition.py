"""An actually inspected independent restriction differs from own withdrawal."""
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from tests.test_h179_compensated_cultural_contribution import paid_habitat,neutral
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import drop_in_ref
from um_sorok_organism.labor_dependency import historical_service_wage_sign_matches,work_permission
from um_sorok_organism.ordinary_life import read_actor_lived_course

class ServiceContractCondition(unittest.TestCase):
    def test_own_personal_receipt_distinguishes_independent_suspension_and_withdrawal(self):
        with TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(neutral)))
            try:
                w,spec=paid_habitat(3.);r.ledger.initialize(w,[adult('a','A','workshop'),adult('b','B','workshop')])
                refs=r.register_sourcefree_work_regime(spec);desk=refs['wage_inquiry_notice_ref']
                for n in (refs['terms_notice_ref'],'song-notice'):
                    self.assertEqual(r.step('a',requested_action='INSPECT',object_ref=n)['status'],'PERFORMED')
                self.assertEqual(r.step('a',requested_action='ACCEPT_WORK_TERMS')['status'],'PERFORMED')
                self.assertEqual(r.step('a',requested_action='SING',object_ref=drop_in_ref('song',2))['status'],'PERFORMED')
                signs=[]
                def inquiry(expected):
                    self.assertEqual(r.step('a',requested_action='INSPECT',object_ref=desk)['status'],'PERFORMED')
                    w=r.ledger.world()[1]
                    c=next(c for c in w['cues'] if c.get('clock')==w['clock'] and 'own_wage_statement' in c.get('tags',[]))
                    self.assertEqual(c['own_service_wage_statement']['service_contract_condition'],expected)
                    self.assertEqual(c['private_to'],'a')
                    self.assertEqual(c['own_service_wage_statement']['earned_service_wage'],'0.25000')
                    signs.append(deepcopy(c))
                inquiry('ACTIVE_NOT_ASSURANCE_OF_OCCASION')
                self.assertEqual(r.step('b',requested_action='SUSPEND_WAGE_WORK',target='a')['status'],'PERFORMED')
                inquiry('EMPLOYER_SUSPENDED')
                while work_permission(r.ledger.world()[1],'a','workshop',service_program_ref='song')=='EMPLOYER_SANCTION_PREVENTS_PAID_WORK':
                    self.assertEqual(r.step('a',requested_action='REST')['status'],'PERFORMED')
                inquiry('ACTIVE_NOT_ASSURANCE_OF_OCCASION')
                self.assertEqual(r.step('a',requested_action='WITHDRAW_FROM_WAGE_WORK')['status'],'PERFORMED')
                inquiry('WORKER_WITHDREW')
                w=r.ledger.world()[1]
                for sign in signs:
                    self.assertTrue(historical_service_wage_sign_matches(w,'a',sign,'workshop'))
                    self.assertFalse(historical_service_wage_sign_matches(w,'b',sign,'workshop'))
                bad=deepcopy(signs[1]);bad['own_service_wage_statement']['service_contract_condition']='WORKER_WITHDREW'
                self.assertFalse(historical_service_wage_sign_matches(w,'a',bad,'workshop'))
                own=read_actor_lived_course(r.ledger,'a',0,w['clock'])
                received=[s['received_service_wage_statement'] for q in own['timeline'] for s in q.get('received_sign_sources',[]) if 'received_service_wage_statement' in s]
                self.assertEqual(received,[s['own_service_wage_statement'] for s in signs])
                self.assertFalse(r.ledger.actor('a')[1]['projects'])
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
