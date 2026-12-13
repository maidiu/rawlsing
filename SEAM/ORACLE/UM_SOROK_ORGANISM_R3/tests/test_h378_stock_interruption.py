"""H378–381: independent future interruption without rewriting supply history."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import blank_world,adult
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.material_provisioning import (
    STOCK_POLICY,STOCK_INTERRUPTION_POLICY,SUPPLY_POOL_RELEASE_POLICY,
    actual_controllerless_pool_transfer,actual_stock_circulation_interruption,institutional_supply_contracts)
from um_sorok_organism.continuity_clock import qualify_contingent_world_notice
from tests.test_h363_polycentric_stock import contract
from tests.test_h285_controllerless_stock import elected_service

class StockInterruption(unittest.TestCase):
    def test_actual_withholding_competition_then_resumed_circulation(self):
        for interrupt in (True,False):
            with self.subTest(interrupt=interrupt),TemporaryDirectory() as d:
                w=blank_world();w['institutions'].pop('workshop_steward');w['sites']['workshop'].pop('controller')
                for site,stock in (('workshop',5.),('home',0.)):
                    w['sites'][site].update(stock=stock,stock_production_input=0.,
                        controllerless_stock_production={'policy':STOCK_POLICY,'source_ref':'local pool '+site,
                            'stock_units_per_hour':.5,'stock_units_per_detailed_act':2.})
                w['sites']['hall']['stock']=0.
                w['institutional_supply_contracts']=[contract('ab','workshop','home',1,3,2.),
                    {'id':'allot','source_ref':'independent competing destination','policy':SUPPLY_POOL_RELEASE_POLICY,
                     'supplier_site':'workshop','supplier':None,'buyer_site':'hall','buyer':'hall_board','commodity':'stock',
                     'first_due':2,'last_due':2,'interval':1,'units_per_delivery':2.,'unit_price':0.}]
                db=str(Path(d)/'life');svc=elected_service();r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    r.ledger.initialize(w,[adult('a','A','workshop'),adult('b','B','home')])
                    self.assertEqual(r.step('a',requested_action='WAIT')['status'],'PERFORMED')
                    w=r.ledger.world()[1];earlier=actual_controllerless_pool_transfer(w,'ab',1)
                    self.assertEqual(earlier['delivered_input_units'],2.)
                    spec={'policy':STOCK_INTERRUPTION_POLICY,'source_ref':'independent prospective interruption',
                          'at_world_clock':1,'contract_ref':'ab','first_withheld':2,'last_withheld':2}
                    before=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
                    for key,value in (('first_withheld',1),('last_withheld',4),('at_world_clock',0),('contract_ref','unknown')):
                        bad=deepcopy(spec);bad[key]=value
                        with self.assertRaises(ValueError):r.post_sourcefree_stock_interruption(bad)
                        self.assertEqual((r.ledger.world(),r.ledger.actors(),r.verify()['events']),before)
                    if interrupt:
                        result=r.post_sourcefree_stock_interruption(spec)
                        self.assertEqual(result['status'],'POSTED_SOURCEFREE')
                        posted=r.ledger.world()[1]
                        self.assertEqual(posted['sites'],w['sites']);self.assertEqual(posted['accounts'],w['accounts'])
                        self.assertEqual(posted['institutional_supply_contracts'],w['institutional_supply_contracts'])
                        self.assertEqual(posted['institutional_supply_history'],w['institutional_supply_history'])
                        self.assertEqual(r.ledger.actors(),before[1])
                        self.assertIsNone(actual_stock_circulation_interruption(posted,'ab',2))
                        cut=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
                        bad={**spec,'source_ref':'overlap'}
                        with self.assertRaises(ValueError):r.post_sourcefree_stock_interruption(bad)
                        self.assertEqual((r.ledger.world(),r.ledger.actors(),r.verify()['events']),cut)
                    self.assertEqual(r.step('b',requested_action='WORK')['status'],'PERFORMED')
                    w=r.ledger.world()[1];actual=actual_stock_circulation_interruption(w,'ab',2)
                    self.assertEqual(actual is not None,interrupt)
                    row=next(q for q in w['institutional_supply_history'] if q['contract_ref']=='ab' and q['clock']==2)
                    allot=next(q for q in w['institutional_supply_history'] if q['contract_ref']=='allot')
                    self.assertEqual((row['delivered_units'],allot['delivered_units']),(0.,2.) if interrupt else (1.5,1.5))
                    if interrupt:
                        self.assertEqual(actual['withheld_units'],2.)
                        self.assertEqual(row['stock_shortfall_units'],0.)
                        self.assertEqual(row['pool_transfer_claim_units'],0.)
                        bad=deepcopy(w);bad['stock_circulation_interruptions']=[]
                        with self.assertRaises(ValueError):institutional_supply_contracts(bad)
                    else:self.assertEqual(row['stock_shortfall_units'],.5)
                    prior=(r.ledger.world(),r.ledger.actors())
                    offer={'offer_id':'changed-material-arrangement','at_world_clock':2,'location':'home','kind':'ordinary_contact',
                        'tags':['ordinary'],'description':'An ordinary public occasion.','required_actor_locations':{},
                        'required_context':[{'kind':'RECENT_STOCK_CIRCULATION_INTERRUPTION','contract_ref':'ab',
                            'delivery_clock':2,'max_age':1,'minimum':1.}]}
                    self.assertEqual(qualify_contingent_world_notice(w,prior[1],offer)['status'],
                        'ELIGIBLE_SOURCEFREE_NOTICE_ONLY' if interrupt else 'INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED')
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),prior)
                    self.assertEqual(r.step('a',requested_action='WAIT')['status'],'PERFORMED')
                    w=r.ledger.world()[1];resumed=actual_controllerless_pool_transfer(w,'ab',3)
                    self.assertEqual(resumed['delivered_input_units'],1. if interrupt else 0.)
                    self.assertEqual(actual_controllerless_pool_transfer(w,'ab',1),earlier)
                    self.assertIsNone(actual_stock_circulation_interruption(w,'ab',3))
                    self.assertEqual(w['accounts'],before[0][1]['accounts'])
                    self.assertTrue(r.verify()['valid'])
                    snap=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
                    if interrupt:
                        self.assertEqual(r.post_sourcefree_stock_interruption(spec)['status'],'ALREADY_POSTED')
                        self.assertEqual((r.ledger.world(),r.ledger.actors(),r.verify()['events']),snap)
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:self.assertEqual((r.ledger.world(),r.ledger.actors(),r.verify()['events']),snap);self.assertTrue(r.verify()['valid'])
                finally:r.close()
