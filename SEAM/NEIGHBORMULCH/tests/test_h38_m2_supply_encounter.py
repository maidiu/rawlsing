"""The human does not author the independently continuing supply network."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
import test_h34_m2_quiet_company as bootstrap
import mii
from neighbor_runtime import NeighborEncounter
from um_sorok_organism.runtime import ConstitutiveRuntime
from test_h37_m2_food_production_household import household,semantic,wage_source
from test_h38_m2_institutional_supply import contract,HALL,WORK

class SupplyEncounter(unittest.TestCase):
    def test_actual_human_return_and_independently_produced_means(self):
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/'world';r=ConstitutiveRuntime(str(db),semantic=semantic({}))
            try:
                w,people=household(inputs=0,initial_food=0);w['sites']['hall']['stock']=30;w['accounts']['workshop_steward']=100.
                w['institutional_supply_contracts']=[contract('renew-input',HALL,WORK,units=3,first=2,last=32,interval=5)]
                r.ledger.initialize(w,people);n=NeighborEncounter(r,'visitor',mii_module=mii)
                n.install_sourcefree_conditions({'grade':'SOURCEFREE_TEST_ONLY',
                    'user_conditions':{loc:{'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible','legibility':'readable'} for loc in ('home','workshop','hall')},
                    'actor_conditions':{a['id']:{'facing':'entrance','visual':True,'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible'} for a in people}},request_id='geometry')
                arrive=n.contribute('enter','MOVE',destination='workshop');self.assertEqual(arrive['status'],'PERFORMED')
                w=r.ledger.world()[1];self.assertEqual(w['clock'],2);self.assertEqual(w['sites']['workshop']['stock'],3)
                self.assertEqual(w['institutional_supply_history'][0]['clock'],2)
                self.assertEqual(n.contribute('enter','MOVE',destination='workshop')['receipt'],arrive['receipt'])
                self.assertEqual(len(r.ledger.world()[1]['institutional_supply_history']),1)
                dep=n.contribute('leave','LEAVE');start=r.ledger.world()[1]['clock'];source=wage_source(r,'father',start,32,4)
                user_rows=deepcopy(r.ledger.world()[1]['neighbor_user_events'])
                x=n.continue_absent_life_until(dep['event_ref'],32,period_processes=[source],max_segments=40,
                    historical_cadence={'cadence_origin':start,'ordinary_span':30,'detail_beats':1})
                self.assertEqual(x['status'],'AT_OR_PAST_ABSENCE_TARGET');w=r.ledger.world()[1]
                self.assertEqual(w['neighbor_user_events'],user_rows);self.assertEqual(len(w['institutional_supply_history']),7)
                self.assertEqual(w['sites']['workshop']['food'],18.);self.assertEqual(w['sites']['workshop']['stock'],3.)
                self.assertEqual(len(w['public_history']),0);snap=(w,r.ledger.actors());self.assertTrue(r.verify()['valid'])
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=semantic({}));n=NeighborEncounter(r,'visitor',mii_module=mii)
            try:
                self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap)
                self.assertEqual(n.contribute('return','MOVE',destination='workshop')['status'],'PERFORMED')
                self.assertNotIn('visitor',r.ledger.actors());self.assertTrue(r.verify()['valid'])
                self.assertEqual(len(r.ledger.world()[1]['institutional_supply_history']),7)
            finally:r.close()
if __name__=='__main__':unittest.main()
