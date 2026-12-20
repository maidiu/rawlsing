"""A visitor leaves a socially distributed household and returns to changed life."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
import test_h34_m2_quiet_company as bootstrap
import mii
from neighbor_runtime import NeighborEncounter
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.dependent_care import POLICY,active_grant
from test_h40_m2_household_reproduction import household_world,act
from test_h42_m2_dependent_care import registered,do
from test_h37_m2_food_production_household import semantic,wage_source
from test_h38_m2_institutional_supply import contract,HALL,WORK
from um_sorok_organism.types import canonical

class CareEncounter(unittest.TestCase):
    def test_absence_expiry_livelihood_and_child_actual_return(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'w');r=ConstitutiveRuntime(db,semantic=semantic({}))
            try:
                w,people=household_world();people[0]['location']='home';people[1]['projects']=[{'id':'childcare','object':'care for child','means':['CARE','FEED'],'status':'active'}];w['holdings']['neighbor']={'food':2}
                w['ordinary_route_network']['edges'][0]['last_clock']=1000;w['sites']['workshop']['stock']=0;w['sites']['hall']['stock']=30;w['accounts']['workshop_steward']=100.
                w['institutional_supply_contracts']=[contract('food-inputs',HALL,WORK,units=3,first=2,last=20,interval=3)]
                w['dependent_care_programs']={'nursery':{'id':'nursery','policy':POLICY,'source_ref':'private-institutional-care-contract','site':'workshop','providers':['neighbor'],'permitted_destinations':['workshop','home'],'places':1,'offer_window':5,'duration':8}}
                r.ledger.initialize(w,people);n=NeighborEncounter(r,'visitor',mii_module=mii)
                self.assertEqual(act(r,'father','PLEDGE_HOUSEHOLD_CASH')['status'],'PERFORMED');self.assertEqual(do(r,'father','MOVE',obj='workshop')['status'],'PERFORMED')
                n.install_sourcefree_conditions({'grade':'SOURCEFREE_TEST_ONLY','user_conditions':{loc:{'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible','legibility':'readable'} for loc in ('home','workshop','hall')},'actor_conditions':{a['id']:{'facing':'entrance','visual':True,'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible'} for a in people}},request_id='geometry')
                self.assertEqual(n.contribute('enter','MOVE',destination='home')['status'],'PERFORMED');self.assertEqual(do(r,'mother','CARRY_CHILD','nadia','workshop')['status'],'PERFORMED');self.assertEqual(n.contribute('travel','MOVE',destination='workshop')['status'],'PERFORMED')
                self.assertEqual(do(r,'mother','OFFER_DEPENDENT_CARE','neighbor','nadia')['status'],'PERFORMED');o=r.ledger.world()[1]['dependent_care_history'][-1]['id'];self.assertEqual(do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)['status'],'PERFORMED');g=active_grant(r.ledger.world()[1],'neighbor','nadia');self.assertEqual(do(r,'mother','MOVE',obj='home')['status'],'PERFORMED')
                self.assertEqual(do(r,'neighbor','FEED','nadia')['status'],'PERFORMED');w=r.ledger.world()[1];self.assertEqual(w['material_feeding_events'][-1]['managed_dependent_care_grant_ref'],g['id'])
                surface=canonical(n.private_surface(n.new_private_profile()));self.assertNotIn(g['id'],surface);self.assertNotIn('private-institutional-care-contract',surface)
                dep=n.contribute('leave','LEAVE');start=r.ledger.world()[1]['clock'];p=wage_source(r,'father',start,35,4);p2=registered(r,'QUALIFIED_REPRODUCTIVE_CARE','neighbor','workshop','nadia')
                self.assertLess(start,g['end_clock']);before=r.ledger.world()[1];pub=deepcopy(before['public_history']);human=deepcopy(before['neighbor_user_events']);
                result=n.continue_absent_life_until(dep['event_ref'],20,period_processes=[p,p2],max_segments=60,historical_cadence={'cadence_origin':start,'ordinary_span':30,'detail_beats':1});self.assertEqual(result['status'],'AT_OR_PAST_ABSENCE_TARGET');w=r.ledger.world()[1]
                self.assertEqual(w['public_history'],pub);self.assertEqual(w['neighbor_user_events'],human);self.assertIsNone(active_grant(w,'neighbor','nadia'));self.assertEqual(w['positions']['nadia'],'workshop')
                rows=[x for x in w['reproductive_labor_periods'] if x['giver']=='neighbor'];self.assertTrue(rows);self.assertTrue(all(x['end_clock']<=g['end_clock'] and x['managed_dependent_care_grant_ref']==g['id'] for x in rows));self.assertGreater(w['accounts']['household-purse'],0);self.assertGreater(w['sites']['workshop']['food'],0);self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=semantic({}));n=NeighborEncounter(r,'visitor',mii_module=mii)
            try:
                self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);self.assertEqual(n.contribute('return','MOVE',destination='home')['status'],'PERFORMED');self.assertEqual(do(r,'mother','MOVE',obj='workshop')['status'],'PERFORMED');self.assertEqual(act(r,'mother','BUY_HOUSEHOLD_FOOD')['status'],'PERFORMED');self.assertEqual(do(r,'mother','CARRY_CHILD','nadia','home')['status'],'PERFORMED');self.assertEqual(act(r,'mother','DELIVER_HOUSEHOLD_FOOD')['status'],'PERFORMED');self.assertEqual(do(r,'mother','FEED','nadia')['status'],'PERFORMED');self.assertNotIn('visitor',r.ledger.actors());self.assertTrue(r.verify()['valid'])
            finally:r.close()
if __name__=='__main__':unittest.main()
