"""H253–255: dependent actual transport is not the child's authored travel."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h39_m2_dependent_mobility import mobility_world
from test_h37_m2_food_production_household import semantic
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.ordinary_mobility import (feasible_dependent_transport,
    actual_dependent_transport,read_lived_dependent_transport)
from um_sorok_organism.continuity_clock import qualify_contingent_world_notice

def proposal(w,site,requirements):
    return {'offer_id':'dependent-transport','at_world_clock':w['clock'],'location':site,
        'kind':'ordinary_contact','tags':['ordinary'],'description':'A sign from nearby.',
        'required_actor_locations':{},'required_context':requirements}

class DependentTransportReception(unittest.TestCase):
    def test_material_transport_and_child_own_receipt_differ_by_actual_conditions(self):
        for mode in ('lit','dark','route_denied'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                db=Path(d)/'life';svc=semantic({});r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    w,people=mobility_world()
                    w['sites']['workshop']['ordinary_environment']={'source_ref':'independent destination light',
                        'origin_clock':0,'phases':[{'ticks':20,'light':'dark' if mode=='dark' else 'lit',
                                                    'sound_path':'audible'},
                            {'ticks':20,'light':'lit' if mode=='dark' else 'dark','sound_path':'audible'}]}
                    if mode=='route_denied':w['ordinary_route_network']['edges'][0]['modes']=['ACTOR','HUMAN']
                    r.ledger.initialize(w,people);w=r.ledger.world()[1];actors=r.ledger.actors()
                    q={'kind':'ACTOR_FEASIBLE_DEPENDENT_TRANSPORT','actor_ref':'mother',
                        'child_ref':'nadia','destination_ref':'workshop'}
                    opening=feasible_dependent_transport(w,actors,'home','mother','nadia','workshop')
                    self.assertEqual(opening is not None,mode!='route_denied')
                    self.assertEqual(qualify_contingent_world_notice(w,actors,proposal(w,'home',[q]))['status'],
                        'INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED' if mode=='route_denied' else 'ELIGIBLE_SOURCEFREE_NOTICE_ONLY')
                    weak=deepcopy(actors);weak['mother']['body']['rest']=0.
                    self.assertIsNone(feasible_dependent_transport(w,weak,'home','mother','nadia','workshop'))
                    self.assertEqual(r.ledger.world()[1],w);self.assertEqual(r.ledger.actors(),actors)
                    result=r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='workshop')
                    w=r.ledger.world()[1]
                    self.assertEqual(result['status'],'BLOCKED' if mode=='route_denied' else 'PERFORMED')
                    if mode=='route_denied':
                        self.assertFalse(w.get('ordinary_mobility_history'))
                        self.assertEqual(w['positions']['nadia'],'home')
                    else:
                        crossing=w['ordinary_mobility_history'][-1]
                        self.assertEqual(crossing['route_ref'],opening['route_ref'])
                        actual=actual_dependent_transport(w,crossing['id'])
                        self.assertEqual(actual['child_ref'],'nadia')
                        self.assertEqual(w['positions']['nadia'],'workshop')
                        lived=read_lived_dependent_transport(r.ledger,crossing['id'])
                        self.assertEqual(lived['actual_material_crossing_analyst_only'],actual)
                        self.assertIsNotNone(lived['own_participated_receipt_ref'])
                        self.assertEqual(bool(lived['qualified_received_transport_signs']),mode=='lit')
                        self.assertFalse(any(e['actor']=='nadia' and e['action']=='MOVE' for e in w['public_history']))
                        broken=deepcopy(w);broken['public_history']=[]
                        with self.assertRaises(ValueError):actual_dependent_transport(broken,crossing['id'])
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                    if mode!='route_denied':self.assertEqual(read_lived_dependent_transport(r.ledger,crossing['id']),lived)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
