"""One compound independent household history across an actual visitor absence."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
import test_h34_m2_quiet_company as bootstrap
import mii
from neighbor_runtime import NeighborEncounter
from test_h40_m2_household_reproduction import household_world,act
from test_h37_m2_food_production_household import semantic,wage_source
from test_h38_m2_institutional_supply import contract,HALL,WORK
from um_sorok_organism.runtime import ConstitutiveRuntime
class HouseholdContinuation(unittest.TestCase):
    def test_actual_absence_supply_wage_pledge_reentry_and_child_provision(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'w');r=ConstitutiveRuntime(db,semantic=semantic({}))
            try:
                w,people=household_world();people[0]['location']='home';w['sites']['workshop']['stock']=0;w['sites']['hall']['stock']=30;w['accounts']['workshop_steward']=100.
                w['ordinary_route_network']['edges'][0]['last_clock']=1000
                w['institutional_supply_contracts']=[contract('food-inputs',HALL,WORK,units=3,first=2,last=20,interval=3)]
                r.ledger.initialize(w,people);n=NeighborEncounter(r,'visitor',mii_module=mii)
                self.assertEqual(act(r,'father','PLEDGE_HOUSEHOLD_CASH')['status'],'PERFORMED')
                self.assertEqual(r.step('father',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                n.install_sourcefree_conditions({'grade':'SOURCEFREE_TEST_ONLY',
                    'user_conditions':{loc:{'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible','legibility':'readable'} for loc in ('home','workshop','hall')},
                    'actor_conditions':{a['id']:{'facing':'entrance','visual':True,'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible'} for a in people}},request_id='geometry')
                self.assertEqual(n.contribute('enter','MOVE',destination='home')['status'],'PERFORMED');dep=n.contribute('depart','LEAVE')
                start=r.ledger.world()[1]['clock'];p=wage_source(r,'father',start,30,4)
                before=r.ledger.world()[1];public=deepcopy(before['public_history']);human=deepcopy(before['neighbor_user_events'])
                x=n.continue_absent_life_until(dep['event_ref'],20,period_processes=[p],max_segments=60,
                    historical_cadence={'cadence_origin':start,'ordinary_span':30,'detail_beats':1})
                self.assertEqual(x['status'],'AT_OR_PAST_ABSENCE_TARGET');w=r.ledger.world()[1];self.assertEqual(w['clock'],20)
                self.assertEqual(w['public_history'],public);self.assertEqual(w['neighbor_user_events'],human)
                self.assertEqual(len(w['institutional_supply_history']),7)
                standing=[e for e in w['household_support_history'] if e['kind']=='STANDING_CASH_SETTLEMENT'];self.assertEqual(len(standing),4)
                self.assertGreaterEqual(w['accounts']['household-purse'],.25);self.assertGreater(w['sites']['workshop']['food'],0.)
                self.assertEqual(w['sites']['home']['food'],0.);self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=semantic({}));n=NeighborEncounter(r,'visitor',mii_module=mii)
            try:
                self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap)
                self.assertEqual(n.contribute('return','MOVE',destination='home')['status'],'PERFORMED')
                self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='workshop')['status'],'PERFORMED')
                self.assertEqual(act(r,'mother','BUY_HOUSEHOLD_FOOD')['status'],'PERFORMED')
                self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='home')['status'],'PERFORMED')
                self.assertEqual(act(r,'mother','DELIVER_HOUSEHOLD_FOOD')['status'],'PERFORMED')
                nutrition=r.ledger.actor('nadia')[1]['body']['nutrition'];self.assertEqual(r.step('mother',requested_action='FEED',target='nadia')['status'],'PERFORMED')
                self.assertGreater(r.ledger.actor('nadia')[1]['body']['nutrition'],nutrition)
                self.assertNotIn('visitor',r.ledger.actors());self.assertTrue(r.verify()['valid'])
            finally:r.close()
if __name__=='__main__':unittest.main()
