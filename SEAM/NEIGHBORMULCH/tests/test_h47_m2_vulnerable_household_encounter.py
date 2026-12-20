"""An absent visitor does not suspend a worker's material vulnerability."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
import test_h34_m2_quiet_company as bootstrap
import mii
from neighbor_runtime import NeighborEncounter
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.bodily_vulnerability import history
from test_h47_m2_bodily_livelihood import exposed_household
from test_h46_m2_residential_continuity import housing_world,tenure
from test_h40_m2_household_reproduction import act
from test_h37_m2_food_production_household import semantic,wage_source
from test_h43_m2_produced_cultural_life import geometry
from test_h38_m2_institutional_supply import contract,HALL,WORK

class VulnerableHouseholdEncounter(unittest.TestCase):
    def test_protection_changes_household_and_reentry_after_absence(self):
        results=[]
        for protection in (0,30):
            with self.subTest(protection=protection),tempfile.TemporaryDirectory() as d:
                db=str(Path(d)/'w');r=ConstitutiveRuntime(db,semantic=semantic({}))
                try:
                    w,people=housing_world();hazard,_=exposed_household(protection=protection)
                    for k in ('occupational_exposure','bodily_support','protective_stock','recovery_stock'):
                        w['sites']['workshop'][k]=deepcopy(hazard['sites']['workshop'][k])
                    w['sites']['workshop']['stock']=30.;w['accounts']['workshop_steward']=100.
                    w['sites']['hall']['stock']=30.;w['accounts']['hall_board']=0.
                    w['institutional_supply_contracts']=[contract('food-inputs',HALL,WORK,units=3,first=2,last=30,interval=3)]
                    r.ledger.initialize(w,people);n=NeighborEncounter(r,'visitor',mii_module=mii);geometry(n,people)
                    self.assertEqual(act(r,'mother','CONTRIBUTE_HOUSEHOLD_CASH')['status'],'PERFORMED')
                    self.assertEqual(tenure(r)['status'],'PERFORMED')
                    self.assertEqual(r.step('father',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                    self.assertEqual(act(r,'father','PLEDGE_HOUSEHOLD_CASH')['status'],'PERFORMED')
                    self.assertEqual(r.step('father',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                    self.assertEqual(n.contribute('enter','MOVE',destination='home')['status'],'PERFORMED')
                    dep=n.contribute('depart','LEAVE');start=r.ledger.world()[1]['clock'];p=wage_source(r,'father',start,30,4)
                    w=r.ledger.world()[1];human=deepcopy(w['neighbor_user_events']);end=start+8
                    out=n.continue_absent_life_until(dep['event_ref'],end,period_processes=[p],max_segments=80,historical_cadence={'cadence_origin':start,'ordinary_span':30,'detail_beats':1})
                    self.assertEqual(out['status'],'AT_OR_PAST_ABSENCE_TARGET');w=r.ledger.world()[1];a=r.ledger.actor('father')[1]
                    self.assertEqual(w['neighbor_user_events'],human);self.assertEqual(w['positions']['nadia'],'home')
                    self.assertEqual(a['body']['illness'],0. if protection else 1.);history(w)
                    results.append((sum(x['actual_paid_model'] for x in w['wage_labor_periods']),a['body']['illness'],w['sites']['workshop']['food']))
                    self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=semantic({}));n=NeighborEncounter(r,'visitor',mii_module=mii)
                try:
                    self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap)
                    x=n.contribute('return','MOVE',destination='home');self.assertIn(x['status'],('PERFORMED','BLOCKED'))
                    self.assertEqual(r.ledger.world()[1]['positions']['nadia'],'home')
                    # Bodily support is a separate actual action, not implied
                    # by wages, household membership or the human's return.
                    if not protection:
                        x=r.step('father',requested_action='USE_BODILY_SUPPORT',object_ref='recovery-resource')
                        self.assertEqual(x['status'],'BLOCKED',x)
                        self.assertEqual(r.ledger.actor('father')[1]['body']['illness'],1.)
                        self.assertEqual(r.ledger.world()[1]['sites']['workshop']['recovery_stock'],1.)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
        self.assertLess(results[0][0],results[1][0]);self.assertLess(results[0][2],results[1][2])
if __name__=='__main__':unittest.main()
