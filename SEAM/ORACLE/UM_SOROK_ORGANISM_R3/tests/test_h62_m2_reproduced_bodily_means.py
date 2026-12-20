"""Finite material support is reproduced through independently settled labor."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.bodily_vulnerability import REPLENISH_POLICY,history
from um_sorok_organism.material_provisioning import RECOVERY_PRODUCTION_POLICY,recovery_production_history
from test_h47_m2_bodily_livelihood import exposed_household,semantic,wage_source


def fixture(inputs):
    w,p=exposed_household(protection=20,recovery=0);s=w['sites']['workshop'];s.pop('food_production');s['stock']=inputs
    s['bodily_support'].update(policy=REPLENISH_POLICY,illness_relief_per_use=0.,replenishment={'rest':.6,'comfort':.3})
    s['recovery_production']={'id':'support-work','source_ref':'authored-material-conversion','controller':'workshop_steward','policy':RECOVERY_PRODUCTION_POLICY,'effective_from':0,'units_per_work_beat':1.,'units_per_work_hour':1.}
    return w,p

class ReproducedBodilyMeans(unittest.TestCase):
    def test_labor_creates_support_not_guaranteed_recovery(self):
        for inputs in (0,1):
            with self.subTest(inputs=inputs),tempfile.TemporaryDirectory() as d:
                r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=semantic({}))
                try:
                    w,p=fixture(inputs);food=w['sites']['workshop']['food'];r.ledger.initialize(w,p)
                    self.assertEqual(r.step('father',requested_action='WORK')['status'],'PERFORMED')
                    w=r.ledger.world()[1];row=w['material_claims'][-1]['recovery_production'];self.assertEqual(row['recovery_output_units'],inputs);self.assertEqual(row['stock_input_consumed'],inputs);self.assertEqual(w['sites']['workshop']['food'],food);self.assertEqual(w['accounts']['father'],.25)
                    before=r.ledger.actor('father')[1]['body']['rest'];self.assertEqual(r.step('father',requested_action='USE_BODILY_SUPPORT',object_ref='recovery-resource')['status'],'PERFORMED' if inputs else 'BLOCKED')
                    w=r.ledger.world()[1];self.assertEqual(w['sites']['workshop']['recovery_stock'],0.);self.assertEqual(w['accounts']['father'],0. if inputs else .25)
                    if inputs:self.assertGreater(r.ledger.actor('father')[1]['body']['rest'],before)
                    bad=deepcopy(w);bad['material_claims'][0]['recovery_production']['recovery_output_units']=3.
                    with self.assertRaisesRegex(ValueError,'RECOVERY_PRODUCTION_ALLOCATION_DIVERGENCE'):history(bad)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
    def test_simultaneous_aggregate_labor_no_fictitious_microevents(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=semantic({}))
            try:
                w,p=fixture(3);r.ledger.initialize(w,p);rows=[wage_source(r,aid,0,8,1) for aid in ('father','neighbor')]
                r.background(2,rows);w=r.ledger.world()[1];produced=[q['recovery_production'] for q in w['wage_labor_periods']]
                self.assertEqual(sorted(q['recovery_output_units'] for q in produced),[1.5,1.5]);self.assertEqual(w['sites']['workshop']['stock'],0.);self.assertEqual(w['sites']['workshop']['recovery_stock'],3.);self.assertFalse(w['public_history'])
                self.assertEqual(set(w['historical_periods'][-1]['recovery_production_period_refs']),{q['id'] for q in produced});self.assertNotIn('food_production_period_refs',w['historical_periods'][-1]);history(w)
                r.background(2,rows);w=r.ledger.world()[1];self.assertEqual(w['sites']['workshop']['recovery_stock'],3.);self.assertEqual([q['recovery_production']['recovery_output_units'] for q in w['wage_labor_periods'][-2:]],[0.,0.]);self.assertFalse(w['public_history']);self.assertTrue(r.verify()['valid'])
            finally:r.close()
