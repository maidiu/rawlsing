"""Service performance, actual food purchase and embodied life remain one ledger."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from tests.test_h179_compensated_cultural_contribution import paid_habitat,neutral
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import drop_in_ref
from um_sorok_organism.ordinary_life import read_actor_lived_course

class ServiceMaterialContinuity(unittest.TestCase):
    def test_actual_income_enables_purchase_and_own_received_history_survives(self):
        with TemporaryDirectory() as d:
            db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(neutral))
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                w,spec=paid_habitat(.5);w['sites']['workshop']['food_price']=.25
                w['accounts']['a']=0.;r.ledger.initialize(w,[adult('a','A','workshop'),adult('b','B','workshop')])
                refs=r.register_sourcefree_work_regime(spec)
                self.assertEqual(r.step('a',requested_action='BUY_FOOD')['status'],'BLOCKED')
                for n in (refs['terms_notice_ref'],'song-notice'):
                    self.assertEqual(r.step('a',requested_action='INSPECT',object_ref=n)['status'],'PERFORMED')
                self.assertEqual(r.step('a',requested_action='ACCEPT_WORK_TERMS')['status'],'PERFORMED')
                self.assertEqual(r.step('a',requested_action='SING',object_ref=drop_in_ref('song',2))['status'],'PERFORMED')
                self.assertEqual(r.step('a',requested_action='INSPECT',object_ref=refs['wage_inquiry_notice_ref'])['status'],'PERFORMED')
                at=r.ledger.world()[1]['clock']
                self.assertEqual(r.step('a',requested_action='BUY_FOOD')['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(w['accounts']['a'],0.);self.assertEqual(w['holdings']['a']['food'],1)
                self.assertEqual(r.step('a',requested_action='EAT')['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(w['holdings']['a']['food'],0)
                now=w['clock'];course=read_actor_lived_course(r.ledger,'a',0,now)
                signs=[s['received_service_wage_statement'] for q in course['timeline'] for s in q.get('received_sign_sources',[])
                       if 'received_service_wage_statement' in s]
                self.assertEqual(len(signs),1);self.assertEqual(signs[0]['as_of_clock'],at-1)
                self.assertEqual(signs[0]['received_service_wage_total'],'0.25000')
                self.assertEqual(signs[0]['performed_service_count'],1)
                other=read_actor_lived_course(r.ledger,'b',0,now)
                self.assertFalse(any('received_service_wage_statement' in s for q in other['timeline'] for s in q.get('received_sign_sources',[])))
                self.assertFalse(r.ledger.actor('a')[1]['projects'])
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:self.assertEqual(read_actor_lived_course(r.ledger,'a',0,now),course);self.assertTrue(r.verify()['valid'])
            finally:r.close()
