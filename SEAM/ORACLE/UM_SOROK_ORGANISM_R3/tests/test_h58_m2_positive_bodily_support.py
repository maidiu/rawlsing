"""Finite material replenishment, distinct from illness and symbolic welfare."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.bodily_vulnerability import REPLENISH_POLICY,history,_record_id
from test_h47_m2_bodily_livelihood import exposed_household,semantic

class PositiveBodilySupport(unittest.TestCase):
    def test_material_replenishment_can_enable_later_activity(self):
        for stock in (0,1):
            with self.subTest(stock=stock),tempfile.TemporaryDirectory() as d:
                r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=semantic({}))
                try:
                    w,p=exposed_household(recovery=stock);s=w['sites']['workshop'];s['bodily_support'].update(policy=REPLENISH_POLICY,illness_relief_per_use=0.,replenishment={'rest':.55,'comfort':.4})
                    a=next(x for x in p if x['id']=='father');a['body'].update(rest=.04,comfort=.35,illness=0.)
                    w['accounts']['father']=.5;r.ledger.initialize(w,p);cash=sum(w['accounts'].values())
                    with self.assertRaisesRegex(ValueError,'ACTOR_ACTION_BODILY_INELIGIBLE:FATIGUE'):r.step('father',requested_action='WORK')
                    x=r.step('father',requested_action='USE_BODILY_SUPPORT',object_ref='recovery-resource')
                    self.assertEqual(x['status'],'PERFORMED' if stock else 'BLOCKED')
                    w=r.ledger.world()[1];body=r.ledger.actor('father')[1]['body'];self.assertEqual(body['illness'],0.)
                    self.assertEqual(w['accounts']['father'],.25 if stock else .5);self.assertEqual(sum(w['accounts'].values()),cash)
                    if stock:
                        row=w['bodily_material_history'][-1];self.assertEqual(row['replenishment']['rest'],{'before':.04,'after':.59});self.assertEqual(row['replenishment']['comfort'],{'before':.35,'after':.75})
                        self.assertAlmostEqual(body['rest'],.564);self.assertAlmostEqual(body['comfort'],.746)
                        bad=deepcopy(w);q=bad['bodily_material_history'][-1];q['replenishment']['rest']['after']=.99;q['id']=_record_id({k:v for k,v in q.items() if k!='id'})
                        with self.assertRaisesRegex(ValueError,'BODILY_SUPPORT_REPLENISHMENT_DIVERGENCE'):history(bad)
                        self.assertEqual(r.step('father',requested_action='WORK')['status'],'PERFORMED')
                    else:
                        with self.assertRaisesRegex(ValueError,'ACTOR_ACTION_BODILY_INELIGIBLE:FATIGUE'):r.step('father',requested_action='WORK')
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
    def test_saturated_body_does_not_consume_finite_stock(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=semantic({}))
            try:
                w,p=exposed_household();w['sites']['workshop']['bodily_support'].update(policy=REPLENISH_POLICY,illness_relief_per_use=0.,replenishment={'comfort':.3})
                a=next(x for x in p if x['id']=='father');a['body']['comfort']=1.;w['accounts']['father']=.5;r.ledger.initialize(w,p)
                self.assertEqual(r.step('father',requested_action='USE_BODILY_SUPPORT',object_ref='recovery-resource')['status'],'BLOCKED')
                w=r.ledger.world()[1];self.assertEqual(w['sites']['workshop']['recovery_stock'],1);self.assertEqual(w['accounts']['father'],.5);self.assertFalse(w.get('bodily_material_history'));self.assertTrue(r.verify()['valid'])
            finally:r.close()
