"""Actual paid reproductive labor and independently finite compensation."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.care_compensation import POLICY
from um_sorok_organism.dependent_care import history,active_grant
from test_h42_m2_dependent_care import fixture,offer,do,semantic

class PaidDependentCare(unittest.TestCase):
    def test_actual_service_not_grant_or_payment_and_finite_cash(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=semantic({}))
            try:
                w,p=fixture();w['dependent_care_programs']['nursery'].update(duration=20,care_compensation={'policy':POLICY,'payer':'workshop_steward','per_act':.5});w['accounts']['workshop_steward']=.25
                r.ledger.initialize(w,p);cash=sum(w['accounts'].values());self.assertEqual(do(r,'mother','CARRY_CHILD','nadia','workshop')['status'],'PERFORMED')
                self.assertEqual(do(r,'neighbor','CARE','nadia')['status'],'BLOCKED');_,o=offer(r);self.assertEqual(do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)['status'],'PERFORMED')
                self.assertEqual(r.ledger.world()[1]['accounts']['neighbor'],0.);self.assertFalse(r.ledger.world()[1]['social_reproductive_labor'])
                before=r.ledger.actor('nadia')[1]['body']['comfort'];self.assertEqual(do(r,'neighbor','CARE','nadia')['status'],'PERFORMED');self.assertGreater(r.ledger.actor('nadia')[1]['body']['comfort'],before)
                self.assertEqual(do(r,'neighbor','CARE','nadia')['status'],'PERFORMED');w=r.ledger.world()[1];rows=[q['care_compensation'] for q in w['social_reproductive_labor']];self.assertEqual([q['paid'] for q in rows],[.25,0.]);self.assertEqual([q['unfunded'] for q in rows],[.25,.5]);self.assertEqual(w['accounts']['neighbor'],.25);self.assertEqual(w['accounts']['workshop_steward'],0.);self.assertEqual(sum(w['accounts'].values()),cash)
                bad=deepcopy(w);bad['social_reproductive_labor'][0]['care_compensation']['paid']=.5
                with self.assertRaisesRegex(ValueError,'CARE_COMPENSATION_TRANSFER_DIVERGENCE'):history(bad)
                bad=deepcopy(w);bad['social_reproductive_labor'][0].pop('care_compensation')
                with self.assertRaisesRegex(ValueError,'CARE_COMPENSATION_MISSING_OR_DUPLICATE'):history(bad)
                bad=deepcopy(w);bad['public_history']=[e for e in bad['public_history'] if e.get('social_reproductive_labor_ref')!=rows[0]['care_ref']]
                with self.assertRaisesRegex(ValueError,'CARE_COMPENSATION_ACTUAL_SERVICE_DIVERGENCE'):history(bad)
                self.assertEqual(do(r,'mother','CARE','nadia')['status'],'PERFORMED');w=r.ledger.world()[1];self.assertNotIn('care_compensation',w['social_reproductive_labor'][-1]);self.assertEqual(w['accounts']['mother'],1.)
                g=active_grant(w,'neighbor','nadia');self.assertEqual(do(r,'neighbor','END_DEPENDENT_CARE',obj=g['id'])['status'],'PERFORMED');self.assertEqual(do(r,'neighbor','CARE','nadia')['status'],'BLOCKED');self.assertTrue(r.verify()['valid']);history(r.ledger.world()[1])
            finally:r.close()
