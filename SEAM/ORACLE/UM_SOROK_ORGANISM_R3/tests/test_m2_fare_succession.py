"""Dated independent fare succession in a continuing actual household."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.ordinary_mobility import route_available,route_fare_plan,feasible_dependent_transport
from um_sorok_organism.ordinary_route_interruptions import (
    FARE_REVISION_POLICY,post_sourcefree_carrier_fare_revision)
from tests.test_h421_paid_ordinary_mobility import travel_world
from tests.test_h37_m2_food_production_household import semantic


def revision(clock=1,effective=1,amount=.75,source='fare-raised',prior=None):
    return {'policy':FARE_REVISION_POLICY,'source_ref':source,'at_world_clock':clock,
            'effective_clock':effective,'route_ref':'workshop-home','provider':'transport_board',
            'prior_fare_source_ref':prior or 'fictional-carrier-fare-workshop-home',
            'amount':amount}


class FareSuccession(unittest.TestCase):
    def test_later_terms_change_dependent_access_without_rewriting_prior_fare(self):
        for arm in ('raised','future','unchanged'):
            with self.subTest(arm=arm),TemporaryDirectory() as d:
                db=str(Path(d)/'life');svc=semantic({});r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    w,people=travel_world();cash=sum(w['accounts'].values())
                    r.ledger.initialize(w,people)
                    self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='workshop')['status'],'PERFORMED')
                    old=deepcopy(r.ledger.world()[1]);actors=deepcopy(r.ledger.actors())
                    self.assertEqual(old['clock'],1)
                    if arm!='unchanged':
                        s=revision(effective=1 if arm=='raised' else 3)
                        self.assertEqual(r.post_sourcefree_carrier_fare_revision(s)['status'],'POSTED_SOURCEFREE')
                        now=r.ledger.world()[1]
                        self.assertEqual(r.ledger.actors(),actors)
                        self.assertEqual({k:v for k,v in now.items() if k!='ordinary_carrier_fare_revisions'},old)
                        self.assertEqual(r.post_sourcefree_carrier_fare_revision(s)['status'],'ALREADY_POSTED')
                    x=r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='home')
                    w=r.ledger.world()[1]
                    self.assertEqual(x['status'],'BLOCKED' if arm=='raised' else 'PERFORMED')
                    self.assertEqual(w['positions']['nadia'],'workshop' if arm=='raised' else 'home')
                    self.assertEqual(w['ordinary_mobility_history'][0],old['ordinary_mobility_history'][0])
                    if arm=='raised':
                        self.assertEqual(w['accounts'],old['accounts'])
                        self.assertEqual(len(w['ordinary_mobility_history']),1)
                        # Same provider independently lowers the fare, not a grant of cash.
                        self.assertEqual(r.post_sourcefree_carrier_fare_revision(
                            revision(clock=2,effective=2,amount=.25,source='fare-lowered',prior='fare-raised'))['status'],'POSTED_SOURCEFREE')
                        self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='home')['status'],'PERFORMED')
                        w=r.ledger.world()[1]
                        self.assertEqual(w['positions']['nadia'],'home')
                        self.assertEqual(w['accounts']['mother'],.25)
                        self.assertEqual(w['ordinary_mobility_history'][1]['fare_settlement']['source_ref'],'fare-lowered')
                        self.assertEqual(w['accounts']['transport_board'],.75)
                        for mutation in ('remove','price','source'):
                            bad=deepcopy(w)
                            if mutation=='remove':bad['ordinary_carrier_fare_revisions'].pop()
                            elif mutation=='price':bad['ordinary_carrier_fare_revisions'][1]['spec']['amount']=.5
                            else:bad['ordinary_carrier_fare_revisions'][1]['spec']['prior_fare_source_ref']='wrong'
                            with self.assertRaises(ValueError):route_available(bad,'home','workshop','ACTOR')
                    else:
                        self.assertEqual(w['ordinary_mobility_history'][1]['fare_settlement']['source_ref'],'fictional-carrier-fare-workshop-home')
                        self.assertEqual(w['accounts']['transport_board'],1.)
                    self.assertAlmostEqual(sum(w['accounts'].values()),cash)
                    self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
                finally:r.close()

    def test_invalid_revision_and_conflicting_replay_are_atomic(self):
        w,_=travel_world();w['clock']=1
        for key,val in [('provider','missing'),('effective_clock',0),('effective_clock',6),
                        ('at_world_clock',True),('prior_fare_source_ref','unrelated'),
                        ('source_ref','fictional-carrier-fare-workshop-home'),('amount',0.),
                        ('amount',.000001),('route_ref','missing')]:
            with self.subTest(key=key,val=val):
                bad=deepcopy(w)
                with self.assertRaises(ValueError):post_sourcefree_carrier_fare_revision(bad,{**revision(),key:val})
                self.assertEqual(bad,w)
        post_sourcefree_carrier_fare_revision(w,revision())
        old=deepcopy(w)
        for s in (revision(amount=.25),revision(source='competing',prior='fare-raised',amount=.25)):
            with self.assertRaises(ValueError):post_sourcefree_carrier_fare_revision(w,s)
            self.assertEqual(w,old)


if __name__=='__main__':unittest.main()
