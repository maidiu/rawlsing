"""Absent human, independent provision, rent and child actual whereabouts."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
import test_h34_m2_quiet_company as bootstrap
import mii
from neighbor_runtime import NeighborEncounter,EncounterRefusal
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.residential_tenure import residence_history
from test_h46_m2_residential_continuity import housing_world,tenure
from test_h40_m2_household_reproduction import act
from test_h37_m2_food_production_household import semantic,wage_source
from test_h38_m2_institutional_supply import contract,HALL,WORK
from test_h43_m2_produced_cultural_life import geometry
from test_h44_m2_directional_encounter import path,register

class ResidentialEncounter(unittest.TestCase):
    def test_absence_and_reentry_diverge_after_actual_support_and_due_rent(self):
        for support in (True,False):
            with self.subTest(support=support),tempfile.TemporaryDirectory() as d:
                db=str(Path(d)/'w');r=ConstitutiveRuntime(db,semantic=semantic({}));w,people=housing_world()
                w['sites']['workshop']['stock']=0;w['sites']['hall']['stock']=30;w['accounts']['workshop_steward']=100.
                w['institutional_supply_contracts']=[contract('food-inputs',HALL,WORK,units=3,first=2,last=30,interval=3)]
                r.ledger.initialize(w,people);n=NeighborEncounter(r,'visitor',mii_module=mii);geometry(n,people)
                try:
                    self.assertEqual(act(r,'mother','CONTRIBUTE_HOUSEHOLD_CASH')['status'],'PERFORMED');self.assertEqual(tenure(r)['status'],'PERFORMED')
                    if support:
                        self.assertEqual(r.step('father',requested_action='MOVE',object_ref='home')['status'],'PERFORMED');self.assertEqual(act(r,'father','PLEDGE_HOUSEHOLD_CASH')['status'],'PERFORMED');self.assertEqual(r.step('father',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                    self.assertEqual(n.contribute('enter','MOVE',destination='home')['status'],'PERFORMED');start=r.ledger.world()[1]['clock']
                    register(r,[path('visitor','mother',start,start+1),path('mother','visitor',start,start+1)])
                    dep=n.contribute('depart','LEAVE');start=r.ledger.world()[1]['clock'];p=wage_source(r,'father',start,30,4);w=r.ledger.world()[1];human=deepcopy(w['neighbor_user_events']);end=residence_history(w)[1]['home-tenure']['next_due']+2
                    out=n.continue_absent_life_until(dep['event_ref'],end,period_processes=[p],max_segments=80,historical_cadence={'cadence_origin':start,'ordinary_span':30,'detail_beats':1})
                    self.assertEqual(out['status'],'AT_OR_PAST_ABSENCE_TARGET');w=r.ledger.world()[1];self.assertEqual(w['neighbor_user_events'],human);self.assertEqual(w['positions']['nadia'],'home');self.assertGreater(w['sites']['workshop']['food'],0.);self.assertGreater(w['accounts']['father'],0.);self.assertEqual(residence_history(w)[1]['home-tenure']['status'],'ACTIVE' if support else 'UNFUNDED_LAPSE');self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=semantic({}));n=NeighborEncounter(r,'visitor',mii_module=mii)
                try:
                    self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap)
                    if support:self.assertEqual(n.contribute('return','MOVE',destination='home')['status'],'PERFORMED')
                    else:
                        self.assertEqual(n.contribute('return','MOVE',destination='home')['status'],'BLOCKED')
                    self.assertEqual(r.ledger.world()[1]['positions']['nadia'],'home');self.assertNotIn('visitor',r.ledger.actors());self.assertTrue(r.verify()['valid'])
                finally:r.close()
if __name__=='__main__':unittest.main()
