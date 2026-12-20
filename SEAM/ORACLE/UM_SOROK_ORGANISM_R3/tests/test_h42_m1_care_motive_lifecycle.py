"""Attributed B-G17 R1 owner intake; independent motive and permission.
Exact original probes retained; assert their consequential outcomes in unittest.
"""
import sys,unittest
from pathlib import Path
root=Path(__file__).resolve().parents[4]
for path in (root/'WORKER_RETURNS'/'SOROK-P6-ONE-LIVING-HOUSE-R1',root/'SEAM'/'NEIGHBORMULCH',root/'SEAM'/'NEIGHBORMULCH'/'tests'):
    sys.path.insert(0,str(path))
import h42_bg17_probe_local as local
import h42_bg17_probe_joined as joined
import h42_bg17_probe_household as household
import h42_bg17_probe_negotiated as negotiated

class CareMotiveLifecycle(unittest.TestCase):
    def test_dormancy_reactivation_and_actual_local_feed(self):
        rows=local.run();self.assertEqual(len(rows),6)
        for mode in ('wake','no_sleep'):
            self.assertEqual(rows[mode]['after_later'],['FEED','PERFORMED']);self.assertAlmostEqual(rows[mode]['later_nutrition'],.708)
        for mode in ('stay_dormant','wait','wrong_site'):
            self.assertEqual(rows[mode]['after_later'],['WAIT','PERFORMED']);self.assertAlmostEqual(rows[mode]['later_nutrition'],.6)
        self.assertTrue(rows['forge_wake']['wake_atomic'])
    def test_independent_affect_and_care_organization(self):
        rows=joined.run();self.assertEqual(len(rows),4)
        for mode,r in rows.items():
            self.assertEqual(r['care_after_affect'],'ACTIVE' if mode.startswith('wake') else 'DORMANT')
            self.assertEqual(r['aff_exercise'],['WAIT' if mode.endswith('change') else 'SPEAK','PERFORMED'])
            self.assertAlmostEqual(r['final_nutrition_after_affect'],.708 if mode.startswith('wake') else .6)
            self.assertTrue(r['private_not_public'])
    def test_same_motive_competing_household_and_local_need(self):
        rows=household.run();self.assertEqual(len(rows),3)
        for mode,r in rows.items():
            self.assertEqual(r['after_later'],['FEED','PERFORMED' if mode=='personal' else 'BLOCKED'])
            self.assertAlmostEqual(r['later_nutrition'],.708 if mode=='personal' else .6)
            self.assertAlmostEqual(r['home_nutrition_after_allocation'],.7 if mode=='home' else .592)
            self.assertTrue(r['cash_total_conserved'])
    def test_expired_permission_and_independent_renewal(self):
        rows=negotiated.run();self.assertEqual(len(rows),4)
        for mode,r in rows.items():
            expected={'renew_accept':['FEED','PERFORMED'],'renew_accept_dormant':['WAIT','PERFORMED'],'renew_decline':['FEED','BLOCKED'],'renew_wait':['FEED','BLOCKED']}[mode]
            self.assertEqual(r['after_later'],expected);self.assertAlmostEqual(r['later_nutrition'],.708 if mode=='renew_accept' else .6)

if __name__=='__main__':unittest.main()
