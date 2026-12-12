"""H325–328: controllerless material output supports independently lived household reproduction."""
from copy import deepcopy
from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
from um_sorok_organism.types import adult
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.material_provisioning import STOCK_POLICY,SUPPLY_POOL_RELEASE_POLICY,actual_controllerless_pool_allotment,institutional_supply_contracts,actual_controllerless_stock_beat
from tests.test_h37_m2_food_production_household import household,semantic

class StockAllotmentHousehold(unittest.TestCase):
    def test_material_output_allotment_then_independent_food_production_and_feed(self):
        for perform in (True,False):
            with self.subTest(perform=perform),TemporaryDirectory() as d:
                svc=semantic({});db=str(Path(d)/'life');w,people=household(inputs=0,initial_food=0)
                w['sites']['market']={'stock':0.,'food':0.,'access':'public','stock_production_input':2.,
                    'controllerless_stock_production':{'policy':STOCK_POLICY,'source_ref':'bounded local public production',
                        'stock_units_per_hour':.5,'stock_units_per_detailed_act':2.}}
                people.append(adult('producer','Producer','market'))
                w['institutional_supply_contracts']=[{'id':'release','source_ref':'explicit independent output allotment premise',
                    'policy':SUPPLY_POOL_RELEASE_POLICY,'supplier_site':'market','supplier':None,
                    'buyer_site':'workshop','buyer':'workshop_steward','commodity':'stock',
                    'first_due':1,'last_due':1,'interval':1,'units_per_delivery':2.,'unit_price':0.}]
                r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    r.ledger.initialize(w,people);cash=deepcopy(r.ledger.world()[1]['accounts'])
                    # Harness-selected actual material contrast, not a claim
                    # about autonomous assent to the independent allotment.
                    self.assertEqual(r.step('producer',requested_action='WORK' if perform else 'WAIT')['status'],'PERFORMED')
                    w=r.ledger.world()[1];self.assertEqual(w['clock'],1)
                    row=actual_controllerless_pool_allotment(w,'release',1)
                    self.assertIsNotNone(row);self.assertEqual(row['delivered_units'],2.*perform)
                    self.assertEqual(w['accounts'],cash)
                    self.assertEqual(w['sites']['workshop']['stock'],2.*perform)
                    self.assertEqual(w['sites']['market']['stock'],0.)
                    if perform:
                        self.assertEqual(row['minimum_group_output_released'],2.)
                        self.assertEqual(row['group_ref'],actual_controllerless_stock_beat(w,'producer',1)['id'])
                    else:self.assertEqual(row['group_provenance'],'UNKNOWN_NOT_EXACT_BOUNDARY')
                    self.assertEqual(r.step('father')['status'],'PERFORMED')
                    w=r.ledger.world()[1];self.assertEqual(w['material_claims'][-1]['food_production']['food_output_units'],2.*perform)
                    self.assertEqual(w['sites']['workshop']['food'],2.*perform)
                    if perform:self.assertEqual(r.step('mother')['status'],'PERFORMED')
                    else:self.assertEqual(r.step('mother',requested_action='BUY_FOOD')['status'],'BLOCKED')
                    self.assertEqual(r.step('mother',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                    nutrition=r.ledger.actor('nadia')[1]['body']['nutrition']
                    feed=r.step('mother',requested_action='FEED',target='nadia')
                    self.assertEqual(feed['status'],'PERFORMED' if perform else 'BLOCKED')
                    if perform:self.assertGreater(r.ledger.actor('nadia')[1]['body']['nutrition'],nutrition)
                    w=r.ledger.world()[1];self.assertEqual(actual_controllerless_pool_allotment(w,'release',1),row)
                    self.assertEqual(w['accounts'].get('producer',0),cash.get('producer',0))
                    bad=deepcopy(w);bad['institutional_supply_history'][0]['delivered_units']=3.
                    with self.assertRaises(ValueError):institutional_supply_contracts(bad)
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:self.assertEqual((r.ledger.world(),r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
                finally:r.close()
