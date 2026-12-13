"""H251: receiving-compatible actual standing cash, rent, and re-entry.
No H209–H242 service/payroll dependency in this narrow owner join.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h46_m2_residential_continuity import housing_world
from test_h37_m2_food_production_household import semantic
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.household_reproduction import actual_household_standing_settlement
from um_sorok_organism.residential_tenure import (residence_entry_allowed,feasible_residential_application,
    actual_residential_rent_boundary,same_boundary_standing_support_and_rent,
    actual_residential_reentry_after_lapse,read_lived_residential_reentry)
from um_sorok_organism.continuity_clock import qualify_contingent_world_notice

def proposal(w,site,requirements):
    return {'offer_id':'particular-context','at_world_clock':w['clock'],'location':site,
        'kind':'ordinary_contact','tags':['ordinary'],'description':'A sign from nearby.',
        'required_actor_locations':{},'required_context':requirements}

class StandingRentOwnerCompatibility(unittest.TestCase):
    def test_actual_standing_rent_and_new_residence_without_service_payroll(self):
        for funded in (False,True):
            with self.subTest(funded=funded),TemporaryDirectory() as d:
                db=Path(d)/'life';svc=semantic({});r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    w,people=housing_world();w['accounts'].update(mother=.5 if funded else .35,neighbor=.25)
                    c=w['household_reproduction_charters']['household'];c.update(standing_interval=7,standing_count=1)
                    c['members'].append('neighbor');c['contributors'].append('neighbor')
                    next(a for a in people if a['id']=='neighbor')['location']='home'
                    r.ledger.initialize(w,people);cash=sum(r.ledger.world()[1]['accounts'].values())
                    def step(who,op,obj=None):
                        return r.step(who,requested_action=op,object_ref=obj)
                    self.assertEqual(step('mother','CONTRIBUTE_HOUSEHOLD_CASH','household')['status'],'PERFORMED')
                    self.assertEqual(step('father','TAKE_RESIDENCE','home-tenure')['status'],'PERFORMED')
                    self.assertEqual(step('mother','PLEDGE_HOUSEHOLD_CASH','household')['status'],'PERFORMED')
                    w=r.ledger.world()[1];self.assertEqual(w['clock'],3)
                    history=deepcopy(w['public_history']);pos=deepcopy(w['positions'])
                    r.background(7);w=r.ledger.world()[1];self.assertEqual(w['clock'],10)
                    self.assertEqual(w['public_history'],history);self.assertEqual(w['positions'],pos)
                    standing=w['household_support_history'][-1];rent=w['residential_tenure_history'][-1]
                    basis=actual_household_standing_settlement(w,'household',standing['id'])
                    self.assertEqual(basis['cash_paid'],.25 if funded else .1)
                    actual=actual_residential_rent_boundary(w,'home-tenure',rent['id'])
                    self.assertEqual(actual['kind'],'RENT_PAID' if funded else 'RENT_UNFUNDED')
                    effect=same_boundary_standing_support_and_rent(w,'home-tenure',rent['id'],standing['id'])
                    self.assertEqual(effect['local_rent_payment_difference'],.25 if funded else 0.)
                    q={'kind':'RECENT_STANDING_RENT_EFFECT','terms_ref':'home-tenure','rent_ref':rent['id'],
                       'standing_ref':standing['id'],'max_age':2,'minimum':.25}
                    self.assertEqual(qualify_contingent_world_notice(w,r.ledger.actors(),proposal(w,'home',[q]))['status'],
                        'ELIGIBLE_SOURCEFREE_NOTICE_ONLY' if funded else 'INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED')
                    self.assertEqual(residence_entry_allowed(w,'father','home'),funded)
                    self.assertEqual(step('father','MOVE','home')['status'],'PERFORMED' if funded else 'BLOCKED')
                    if not funded:
                        w=r.ledger.world()[1]
                        self.assertIsNone(feasible_residential_application(w,r.ledger.actors(),'workshop','father','home-tenure'))
                        self.assertEqual(step('neighbor','CONTRIBUTE_HOUSEHOLD_CASH','household')['status'],'PERFORMED')
                        w=r.ledger.world()[1]
                        self.assertIsNotNone(feasible_residential_application(w,r.ledger.actors(),'workshop','father','home-tenure'))
                        self.assertEqual(step('father','TAKE_RESIDENCE','home-tenure')['status'],'PERFORMED')
                        w=r.ledger.world()[1];lease=w['residential_tenure_history'][-1]
                        self.assertEqual(w['positions']['father'],'workshop')
                        self.assertEqual(step('father','MOVE','home')['status'],'PERFORMED')
                        w=r.ledger.world()[1]
                        x=actual_residential_reentry_after_lapse(w,'home-tenure',rent['id'],lease['id'],'father',11,14)
                        self.assertIsNotNone(x)
                        lived=read_lived_residential_reentry(r.ledger,'home-tenure',rent['id'],lease['id'],'father',11,14)
                        self.assertEqual([(q['own_operation'],q['own_status']) for q in lived['qualified_own_movement_receipts']],
                                         [('MOVE','BLOCKED'),('MOVE','PERFORMED')])
                    w=r.ledger.world()[1]
                    self.assertEqual(w['positions']['nadia'],'home');self.assertEqual(w['positions']['father'],'home')
                    self.assertAlmostEqual(sum(w['accounts'].values()),cash)
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
