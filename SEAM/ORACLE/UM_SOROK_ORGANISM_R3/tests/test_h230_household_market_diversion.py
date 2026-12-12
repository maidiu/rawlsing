"""H230–232: independent institutional changes reconstitute procurement.

No actor or household is moved by an analyst projection. Real circulation
can make a second market materially possible after an earlier one closes.
"""
from pathlib import Path
from copy import deepcopy
from tempfile import TemporaryDirectory
import unittest
from tests.test_h40_m2_household_reproduction import household_world
from test_h37_m2_food_production_household import semantic
from tests.test_h38_m2_institutional_supply import contract,WORK,HALL
from tests.test_h155_particular_material_contexts import proposal
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.institutional_lifecycle import POLICY
from um_sorok_organism.continuity_clock import qualify_contingent_world_notice
from um_sorok_organism.household_reproduction import (actual_household_market_diversion,
    read_lived_household_market_diversion)

class HouseholdMarketDiversion(unittest.TestCase):
    def test_independent_closure_and_food_circulation_change_actual_destination(self):
        for supply_allowed in (True,False):
            with self.subTest(supply_allowed=supply_allowed),TemporaryDirectory() as d:
                db=Path(d)/'life';svc=semantic({})
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    w,people=household_world()
                    w['household_reproduction_charters']['household']['markets']=['workshop','hall']
                    w['sites']['hall'].update(food=0,food_price=.25,access='public')
                    w['sites']['home']['food']=0
                    w['accounts']['hall_board']=.25
                    w['institutional_lifecycle_charters']={'workshop':{'id':'workshop-closure','policy':POLICY,
                        'source_ref':'finite independent closure','controller':'workshop_steward',
                        'operations':['BUY_FOOD','BUY_HOUSEHOLD_FOOD'],'restrict_entry':True,
                        'restrict_supply':not supply_allowed,
                        'transitions':[{'id':'retail-closes','clock':4,'state':'SUSPENDED'},
                                       {'id':'retail-reopens','clock':20,'state':'OPERATING'}]}}
                    w['institutional_supply_contracts']=[contract('hall-food',WORK,HALL,
                        first=5,last=5,units=1,price=.25,commodity='food')]
                    r.ledger.initialize(w,people)
                    cash=sum(r.ledger.world()[1]['accounts'].values())
                    def step(who,op,obj=None,target=None):
                        return r.step(who,requested_action=op,object_ref=obj,target=target)
                    for op,obj in [('WORK',None),('MOVE','home'),('CONTRIBUTE_HOUSEHOLD_CASH','household')]:
                        self.assertEqual(step('father',op,obj)['status'],'PERFORMED')
                    q={'kind':'ACTOR_DEPARTABLE_HOUSEHOLD_MARKET','actor_ref':'mother',
                        'household_ref':'household','destination_ref':'workshop'}
                    hall={**q,'destination_ref':'hall'}
                    def verdict(q):
                        w=r.ledger.world()[1]
                        return qualify_contingent_world_notice(w,r.ledger.actors(),proposal(w,'home',[q]))
                    good='ELIGIBLE_SOURCEFREE_NOTICE_ONLY';bad='INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED'
                    self.assertEqual(verdict(q)['status'],good)
                    self.assertEqual(verdict(hall)['status'],bad)
                    r.background(1);self.assertEqual(verdict(q)['status'],bad)
                    self.assertEqual(verdict(hall)['status'],bad)
                    self.assertEqual(step('mother','MOVE','workshop')['status'],'BLOCKED')
                    w=r.ledger.world()[1];self.assertEqual(w['clock'],5)
                    self.assertEqual(w['sites']['hall']['food'],int(supply_allowed))
                    self.assertEqual(w['institutional_supply_history'][-1]['delivered_units'],int(supply_allowed))
                    self.assertEqual(verdict(q)['status'],bad)
                    self.assertEqual(verdict(hall)['status'],good if supply_allowed else bad)
                    self.assertEqual(w['positions']['mother'],'home')
                    self.assertEqual(w['accounts']['household-purse'],.25)
                    if supply_allowed:
                        basis=verdict(hall)['qualified_context_analyst_only'][0]['basis']
                        self.assertEqual(basis['route_ref'],'home-hall')
                        self.assertEqual(basis['market_material_opening_analyst_only']['seller'],'hall_board')
                        self.assertTrue(basis['not_arrival_or_future_price_or_stock_or_destination_actor_gate'])
                    # Even an actual visit does not conjure absent material.
                    self.assertEqual(step('mother','MOVE','hall')['status'],'PERFORMED')
                    self.assertEqual(step('mother','BUY_HOUSEHOLD_FOOD','household')['status'],
                                     'PERFORMED' if supply_allowed else 'BLOCKED')
                    w=r.ledger.world()[1];supply=w['institutional_supply_history'][-1]
                    if supply_allowed:
                        purchase=w['household_support_history'][-1]
                        history=actual_household_market_diversion(w,'household','mother','workshop',5,supply['id'],purchase['id'])
                        self.assertEqual(history['alternative_market'],'hall')
                        self.assertEqual(history['purchase_clock'],7)
                        self.assertTrue(history['not_exclusive_causal_reason_or_identical_food_unit_or_actor_knowledge'])
                        lived=read_lived_household_market_diversion(r.ledger,'household','mother','workshop',5,supply['id'],purchase['id'])
                        self.assertEqual(lived['actual_material_course_analyst_only'],history)
                        self.assertEqual([(q['operation'],q['own_status']) for q in lived['qualified_own_receipts']],
                                         [('MOVE','BLOCKED'),('BUY_HOUSEHOLD_FOOD','PERFORMED')])
                        self.assertIsNone(actual_household_market_diversion(w,'household','father','workshop',5,supply['id'],purchase['id']))
                        self.assertIsNone(actual_household_market_diversion(w,'household','mother','workshop',4,supply['id'],purchase['id']))
                        broken=deepcopy(w);broken['institutional_lifecycle_history']=[]
                        with self.assertRaises(ValueError):actual_household_market_diversion(broken,'household','mother','workshop',5,supply['id'],purchase['id'])
                    self.assertEqual(step('mother','MOVE','home')['status'],'PERFORMED')
                    self.assertEqual(step('mother','DELIVER_HOUSEHOLD_FOOD','household')['status'],
                                     'PERFORMED' if supply_allowed else 'BLOCKED')
                    w=r.ledger.world()[1];self.assertEqual(w['sites']['home']['food'],int(supply_allowed))
                    self.assertEqual(w['accounts']['household-purse'],0. if supply_allowed else .25)
                    if supply_allowed:
                        self.assertEqual(actual_household_market_diversion(w,'household','mother','workshop',5,supply['id'],purchase['id']),history)
                    self.assertAlmostEqual(sum(w['accounts'].values()),cash)
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
