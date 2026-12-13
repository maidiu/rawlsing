"""H435: dynamically interrupted independent carrier route, not a fixed plot."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.ordinary_mobility import route_available,record_crossing,feasible_dependent_transport
from um_sorok_organism.ordinary_route_interruptions import (
    POLICY,post_sourcefree_route_interruption,actual_route_interruption)
from tests.test_h421_paid_ordinary_mobility import travel_world
from tests.test_h37_m2_food_production_household import semantic

def spec(clock=1,start=1,end=4,route='workshop-home',source='carrier-repair'):
    return {'policy':POLICY,'source_ref':source,'at_world_clock':clock,
            'route_ref':route,'provider':'transport_board',
            'first_withheld':start,'last_withheld':end}

class DynamicCarrierRoute(unittest.TestCase):
    def test_paid_prior_crossing_current_posting_refusal_reopening_cold(self):
        with TemporaryDirectory() as d:
            db=str(Path(d)/'life');svc=semantic({})
            r=ConstitutiveRuntime(db,semantic=svc)
            try:
                w,people=travel_world();cash=sum(w['accounts'].values())
                r.ledger.initialize(w,people)
                self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='workshop')['status'],'PERFORMED')
                before=deepcopy(r.ledger.world()[1]);actors=deepcopy(r.ledger.actors())
                self.assertEqual(before['clock'],1)
                self.assertIsNotNone(feasible_dependent_transport(before,actors,'workshop','mother','nadia','home'))
                s=spec()
                p=r.post_sourcefree_route_interruption(s)
                self.assertEqual(p['status'],'POSTED_SOURCEFREE')
                after=r.ledger.world()[1]
                self.assertEqual(r.ledger.actors(),actors)
                self.assertEqual(after['clock'],before['clock'])
                for k in ('accounts','positions','ordinary_mobility_history','material_claims','ordinary_route_network','public_history','cues'):
                    self.assertEqual(after[k],before[k])
                self.assertEqual(r.post_sourcefree_route_interruption(s)['status'],'ALREADY_POSTED')
                self.assertEqual(r.ledger.world()[1],after)
                self.assertIsNone(actual_route_interruption(after,'workshop-home',1))
                self.assertFalse(route_available(after,'workshop','home','DEPENDENT')[0])
                self.assertIsNone(feasible_dependent_transport(after,actors,'workshop','mother','nadia','home'))
                forged=deepcopy(after)
                edge=forged['ordinary_route_network']['edges'][1]
                with self.assertRaisesRegex(ValueError,'MOBILITY_ROUTE_INTERRUPTED'):
                    record_crossing(forged,'mother','workshop','home','DEPENDENT',edge,dependent='nadia')
                self.assertEqual(forged,after)
                self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='home')['status'],'BLOCKED')
                w=r.ledger.world()[1]
                self.assertEqual(w['positions']['mother'],'workshop')
                self.assertEqual(w['positions']['nadia'],'workshop')
                self.assertEqual(w['ordinary_mobility_history'],before['ordinary_mobility_history'])
                self.assertEqual(w['accounts'],before['accounts'])
                self.assertEqual(actual_route_interruption(w,'workshop-home',1)['interruption_refs'],[p['source']['id']])
                while r.ledger.world()[1]['clock']<5:
                    self.assertEqual(r.step('mother',requested_action='REST')['status'],'PERFORMED')
                w=r.ledger.world()[1]
                self.assertTrue(route_available(w,'workshop','home','DEPENDENT')[0])
                self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='home')['status'],'PERFORMED')
                w=r.ledger.world()[1]
                self.assertEqual(w['positions']['nadia'],'home')
                self.assertEqual(w['accounts']['transport_board'],1.)
                self.assertAlmostEqual(sum(w['accounts'].values()),cash)
                self.assertEqual(len(w['ordinary_mobility_history']),2)
                self.assertEqual(w['ordinary_mobility_history'][0],before['ordinary_mobility_history'][0])
                self.assertTrue(r.verify()['valid']);snapshot=(w,r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=svc)
            try:
                self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snapshot)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()

    def test_invalid_sources_and_conflicting_replays_do_not_mutate(self):
        w,_=travel_world();w['clock']=1
        good=spec()
        for k,v in [('policy','invented'),('provider','unknown'),('at_world_clock',0),
                    ('first_withheld',0),('last_withheld',6),('first_withheld',True),
                    ('route_ref','missing'),('source_ref','')]:
            bad=deepcopy(w);s={**good,k:v};old=deepcopy(bad)
            with self.subTest(k=k),self.assertRaises(ValueError):
                post_sourcefree_route_interruption(bad,s)
            self.assertEqual(bad,old)
        post_sourcefree_route_interruption(w,good)
        old=deepcopy(w)
        with self.assertRaises(ValueError):
            post_sourcefree_route_interruption(w,{**good,'last_withheld':3})
        self.assertEqual(w,old)
        for field in ('id','network_digest','route_digest','spec_digest'):
            bad=deepcopy(w);bad['ordinary_route_interruptions'][0][field]='forged'
            with self.subTest(field=field),self.assertRaises(ValueError):
                route_available(bad,'workshop','home','ACTOR')

if __name__=='__main__':unittest.main()
