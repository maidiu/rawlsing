"""Independent institutional history: observer access does not create knowledge."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
import test_h34_m2_quiet_company as bootstrap
import mii
from neighbor_runtime import NeighborEncounter
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import canonical
from um_sorok_organism.institutional_lifecycle import history,phase_at
from test_h48_m2_institutional_lifecycle import lifecycle_world
from test_h39_m2_dependent_mobility import mobility_world
from test_h43_m2_produced_cultural_life import geometry
from test_h37_m2_food_production_household import semantic,wage_source

class HistoricalInstitutionEncounter(unittest.TestCase):
    def test_absence_through_closure_reopening_and_end(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=semantic({}));w,people=lifecycle_world();mob,_=mobility_world()
            w['ordinary_route_network']=mob['ordinary_route_network'];w['ordinary_route_network']['edges'][0]['last_clock']=1000;w['neighbor_routes']=mob['neighbor_routes'];w['dependent_mobility_authorities']=mob['dependent_mobility_authorities']
            people[2]['location']='home'
            transitions=w['institutional_lifecycle_charters']['workshop']['transitions']
            transitions[0]['clock']=4;transitions[1]['clock']=9;transitions[2]['clock']=14
            transitions[-1]['notice']['public_terms']=['workshop','ceased operating']
            r.ledger.initialize(w,people);n=NeighborEncounter(r,'visitor',mii_module=mii);geometry(n,people)
            try:
                self.assertEqual(n.contribute('entry','MOVE',destination='home')['status'],'PERFORMED')
                self.assertEqual(n.contribute('work-visit','MOVE',destination='workshop')['status'],'PERFORMED')
                self.assertEqual(r.step('father',requested_action='WORK')['status'],'PERFORMED')
                self.assertEqual(r.step('father',requested_action='WORK')['status'],'BLOCKED')
                w=r.ledger.world()[1];self.assertEqual(phase_at(w,'workshop')['phase'],'SUSPENDED');self.assertEqual(w['neighbor_users']['visitor']['location'],'workshop')
                self.assertEqual(n.contribute('homeward','MOVE',destination='home')['status'],'PERFORMED')
                self.assertEqual(n.contribute('denied','MOVE',destination='workshop')['status'],'BLOCKED')
                dep=n.contribute('leave','LEAVE');start=r.ledger.world()[1]['clock'];p=wage_source(r,'father',start,30,4)
                w=r.ledger.world()[1];old=deepcopy(w['neighbor_user_events']);prior=deepcopy(w['public_history'])
                out=n.continue_absent_life_until(dep['event_ref'],16,period_processes=[p],max_segments=80,historical_cadence={'cadence_origin':start,'ordinary_span':30,'detail_beats':1})
                self.assertEqual(out['status'],'AT_OR_PAST_ABSENCE_TARGET');w=r.ledger.world()[1];self.assertEqual([x['clock'] for x in history(w)],[4,9,14]);self.assertEqual(w['neighbor_user_events'],old);self.assertEqual(w['public_history'][:len(prior)],prior)
                self.assertEqual(w['positions']['father'],'workshop');self.assertEqual(w['positions']['nadia'],'home');self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=semantic({}));n=NeighborEncounter(r,'visitor',mii_module=mii)
            try:
                self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap)
                self.assertEqual(n.contribute('return','MOVE',destination='home')['status'],'PERFORMED')
                self.assertEqual(n.contribute('former-site','MOVE',destination='workshop')['status'],'BLOCKED')
                w=r.ledger.world()[1];notice=next(x for x in w['public_notices'] if x['public_text']=='The workshop has ceased operating.')
                before=canonical(n.private_surface(n.new_private_profile()));self.assertNotIn(notice['public_text'],before)
                self.assertEqual(n.contribute('notice-look','LOOK',target_object_ref=notice['id'])['status'],'PERFORMED')
                seen=canonical(n.private_surface(n.new_private_profile(),command='look',target=notice['id']));self.assertIn(notice['public_text'],seen)
                self.assertNotIn('authored-workplace-history',seen);self.assertEqual(r.ledger.actor('father')[1].get('notice_exposures',[]),[])
                self.assertEqual(r.step('father',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                self.assertEqual(r.step('father',requested_action='INSPECT',object_ref=notice['id'])['status'],'PERFORMED')
                self.assertEqual(r.ledger.actor('father')[1]['notice_exposures'][-1]['public_notice_ref'],notice['id']);self.assertTrue(r.verify()['valid'])
            finally:r.close()
if __name__=='__main__':unittest.main()
