"""Human presence and independently situated bodies share the route world."""
from pathlib import Path
import tempfile,unittest
import test_h34_m2_quiet_company as bootstrap
import mii
from neighbor_runtime import NeighborEncounter
from test_h39_m2_dependent_mobility import mobility_world
from test_h37_m2_food_production_household import semantic
from um_sorok_organism.runtime import ConstitutiveRuntime
class SpatialEncounter(unittest.TestCase):
    def test_human_and_child_same_objective_route_time(self):
        with tempfile.TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=semantic({}))
            try:
                w,people=mobility_world();r.ledger.initialize(w,people);n=NeighborEncounter(r,'visitor',mii_module=mii)
                n.install_sourcefree_conditions({'grade':'SOURCEFREE_TEST_ONLY',
                    'user_conditions':{loc:{'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible','legibility':'readable'} for loc in ('home','workshop','hall')},
                    'actor_conditions':{a['id']:{'facing':'entrance','visual':True,'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible'} for a in people}},request_id='geometry')
                self.assertEqual(n.contribute('enter','MOVE',destination='home')['status'],'PERFORMED')
                self.assertEqual(n.contribute('travel','MOVE',destination='workshop')['status'],'PERFORMED')
                self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='workshop')['status'],'PERFORMED')
                self.assertEqual(r.ledger.world()[1]['ordinary_mobility_history'][-1]['dependent'],'nadia')
                self.assertEqual(n.contribute('back','MOVE',destination='home')['status'],'PERFORMED')
                self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='home')['status'],'PERFORMED')
                r.background(20,[])
                self.assertEqual(n.contribute('closed','MOVE',destination='workshop')['status'],'BLOCKED')
                self.assertEqual(r.step('mother',requested_action='MOVE',object_ref='workshop')['status'],'BLOCKED')
                self.assertEqual(len(r.ledger.world()[1]['ordinary_mobility_history']),4)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
if __name__=='__main__':unittest.main()
