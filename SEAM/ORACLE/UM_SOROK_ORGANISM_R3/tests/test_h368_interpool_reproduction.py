"""H368: an actual inter-pool delivery may be an operative material ingredient."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import blank_world,adult
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.material_provisioning import (
    STOCK_POLICY,SUPPLY_GRANT_POLICY,actual_controllerless_pool_transfer,
    actual_interpool_reproduction,institutional_supply_contracts)
from um_sorok_organism.continuity_clock import qualify_contingent_world_notice
from tests.test_h363_polycentric_stock import contract
from tests.test_h285_controllerless_stock import elected_service

class InterpoolReproduction(unittest.TestCase):
    def test_exact_next_conversion_bounded_not_imputed_material_origin(self):
        for rate in (2.,6.):
            with self.subTest(rate=rate),TemporaryDirectory() as d:
                w=blank_world();w['institutions'].pop('workshop_steward');w['sites']['workshop'].pop('controller')
                for site,stock,inputs,work in (('workshop',2.,2.,2.),('home',0.,2.,rate)):
                    w['sites'][site].update(stock=stock,stock_production_input=inputs,
                        controllerless_stock_production={'policy':STOCK_POLICY,'source_ref':'local pool '+site,
                            'stock_units_per_hour':.5,'stock_units_per_detailed_act':work})
                w['sites']['hall']['stock']=1.
                w['institutional_supply_contracts']=[contract('ab','workshop','home',1,1,3.),
                    {'id':'grant','source_ref':'independent additional feedstock','policy':SUPPLY_GRANT_POLICY,
                     'supplier_site':'hall','supplier':'hall_board','buyer_site':'home','buyer':None,'commodity':'stock',
                     'first_due':1,'last_due':1,'interval':1,'units_per_delivery':1.,'unit_price':0.}]
                db=str(Path(d)/'life');svc=elected_service();r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    r.ledger.initialize(w,[adult('a','A','workshop'),adult('b','B','home')])
                    self.assertEqual(r.step('a',requested_action='WORK')['status'],'PERFORMED')
                    w=r.ledger.world()[1];receipt=actual_controllerless_pool_transfer(w,'ab',1)
                    self.assertEqual((receipt['recipient_opening_input'],receipt['recipient_closing_input']),(2.,6.))
                    self.assertEqual((receipt['minimum_group_output_transferred'],receipt['maximum_group_output_transferred']),(1.,2.))
                    self.assertIsNone(actual_interpool_reproduction(w,'ab',1,2))
                    self.assertEqual(r.step('b',requested_action='WORK')['status'],'PERFORMED')
                    w=r.ledger.world()[1];row=actual_interpool_reproduction(w,'ab',1,2)
                    self.assertIsNotNone(row)
                    self.assertEqual(row['receiving_input_consumed'],rate)
                    self.assertEqual((row['minimum_transferred_input_consumed'],row['maximum_transferred_input_consumed']),
                        (0.,2.) if rate==2. else (3.,3.))
                    self.assertEqual((row['minimum_source_group_output_reconstituted'],row['maximum_source_group_output_reconstituted']),
                        (0.,2.) if rate==2. else (1.,2.))
                    before=(r.ledger.world(),r.ledger.actors())
                    offer={'offer_id':'material-reproduction-context','at_world_clock':2,'location':'home','kind':'ordinary_contact',
                        'tags':['ordinary'],'description':'An ordinary occasion.','required_actor_locations':{},
                        'required_context':[{'kind':'RECENT_INTERPOOL_REPRODUCTION','contract_ref':'ab','transfer_clock':1,
                            'production_end_clock':2,'max_age':2,'minimum':1.}]}
                    verdict=qualify_contingent_world_notice(w,before[1],offer)
                    self.assertEqual(verdict['status'],'ELIGIBLE_SOURCEFREE_NOTICE_ONLY' if rate==6. else 'INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED')
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),before)
                    old=deepcopy(w);q=next(q for q in old['institutional_supply_history'] if q['contract_ref']=='ab')
                    del q['pool_transfer_recipient_opening_input'];del q['pool_transfer_recipient_closing_input']
                    self.assertIsNotNone(actual_controllerless_pool_transfer(old,'ab',1))
                    self.assertIsNone(actual_interpool_reproduction(old,'ab',1,2))
                    for key,value in (('pool_transfer_recipient_closing_input',5.),('pool_transfer_recipient_opening_input',3.)):
                        bad=deepcopy(w);next(q for q in bad['institutional_supply_history'] if q['contract_ref']=='ab')[key]=value
                        with self.assertRaises(ValueError):institutional_supply_contracts(bad)
                        self.assertIsNone(actual_interpool_reproduction(bad,'ab',1,2))
                    bad=deepcopy(w);bad['controllerless_stock_history']=[q for q in bad['controllerless_stock_history'] if q['site']!='home']
                    self.assertIsNone(actual_interpool_reproduction(bad,'ab',1,2))
                    self.assertEqual(r.step('a',requested_action='WAIT')['status'],'PERFORMED')
                    self.assertEqual(actual_interpool_reproduction(r.ledger.world()[1],'ab',1,2),row)
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                    self.assertEqual(actual_interpool_reproduction(r.ledger.world()[1],'ab',1,2),row)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
