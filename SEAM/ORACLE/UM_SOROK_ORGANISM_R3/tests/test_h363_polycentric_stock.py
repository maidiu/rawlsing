"""H363: independently settled inter-pool reproduction, no cash or inferred assent."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import blank_world,adult
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.material_provisioning import (
    STOCK_POLICY,SUPPLY_POOL_TRANSFER_POLICY,SUPPLY_POOL_RELEASE_POLICY,
    PROSPECTIVE_STOCK_CIRCULATION_POLICY,institutional_supply_contracts,
    actual_controllerless_pool_transfer,actual_controllerless_stock_beat,
    feasible_stock_work_after_grant,stock_input_notice_ref,personally_lived_stock_input_observation)
from tests.test_h285_controllerless_stock import elected_service

def contract(ref,origin,dest,first,last,units):
    return {'id':ref,'source_ref':'explicit fictional inter-pool arrangement',
        'policy':SUPPLY_POOL_TRANSFER_POLICY,'supplier_site':origin,'supplier':None,
        'buyer_site':dest,'buyer':None,'commodity':'stock','first_due':first,'last_due':last,
        'interval':1,'units_per_delivery':units,'unit_price':0.}

class PolycentricStock(unittest.TestCase):
    def test_actual_two_pool_reproduction_and_optional_nonproduction(self):
        for produce,compete in ((True,False),(False,False),(True,True)):
            with self.subTest(produce=produce,compete=compete),TemporaryDirectory() as d:
                db=str(Path(d)/'life');svc=elected_service();w=blank_world()
                w['institutions'].pop('workshop_steward')
                w['sites']['workshop'].pop('controller')
                for site,opening in (('workshop',2.),('home',0.)):
                    w['sites'][site].update(stock=0.,stock_production_input=opening,
                        controllerless_stock_production={'policy':STOCK_POLICY,'source_ref':'bounded local production '+site,
                            'stock_units_per_hour':.5,'stock_units_per_detailed_act':2.})
                notice=stock_input_notice_ref('home')
                w['sites']['home']['controllerless_stock_input_notice_ref']=notice
                w['public_notices']=[{'id':notice,'location':'home','public':True,
                    'public_terms':['local_stock_input_inquiry'],'public_text':'Local work input may be inspected.'}]
                r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    r.ledger.initialize(w,[adult('a','A','workshop'),adult('b','B','home')])
                    self.assertEqual(r.step('b',requested_action='WORK')['status'],'BLOCKED')
                    before=r.ledger.world()[1];actors=r.ledger.actors();cash=deepcopy(before['accounts'])
                    spec={'policy':PROSPECTIVE_STOCK_CIRCULATION_POLICY,'source_ref':'future independent material circulation',
                          'at_world_clock':1,'contracts':[contract('ab','workshop','home',2,2,2.),
                              contract('ba','home','workshop',2,3,2.)]}
                    if compete:spec['contracts'].append({'id':'release','source_ref':'independent competing allotment',
                        'policy':SUPPLY_POOL_RELEASE_POLICY,'supplier_site':'workshop','supplier':None,'buyer_site':'hall',
                        'buyer':'hall_board','commodity':'stock','first_due':2,'last_due':2,'interval':1,
                        'units_per_delivery':2.,'unit_price':0.})
                    for key,value in (('buyer','b'),('supplier','a'),('unit_price',1.),('buyer_site','workshop'),
                                      ('buyer_site','hall'),('commodity','food')):
                        bad=deepcopy(spec);bad['contracts'][0][key]=value
                        with self.assertRaises(ValueError):r.post_sourcefree_stock_circulation(bad)
                        self.assertEqual((r.ledger.world()[1],r.ledger.actors()),(before,actors))
                    self.assertEqual(r.post_sourcefree_stock_circulation(spec)['status'],'POSTED_SOURCEFREE')
                    posted=r.ledger.world()[1];self.assertEqual(posted['sites'],before['sites'])
                    self.assertFalse(posted.get('institutional_supply_history'))
                    self.assertEqual(r.ledger.actors(),actors)
                    self.assertEqual(r.step('a',requested_action='WORK' if produce else 'WAIT')['status'],'PERFORMED')
                    w=r.ledger.world()[1];n=(1. if compete else 2.) if produce else 0.
                    ab=actual_controllerless_pool_transfer(w,'ab',2)
                    self.assertEqual(ab['delivered_input_units'],n)
                    self.assertEqual(actual_controllerless_pool_transfer(w,'ba',2)['delivered_input_units'],0.)
                    self.assertEqual(w['sites']['home']['stock_production_input'],n)
                    self.assertEqual(w['sites']['home']['stock'],0.)
                    self.assertEqual(w['sites']['workshop']['stock'],0.)
                    if produce:
                        self.assertEqual(ab['minimum_group_output_transferred'],n)
                        self.assertEqual(ab['group_ref'],actual_controllerless_stock_beat(w,'a',2)['id'])
                    else:self.assertEqual(ab['group_provenance'],'UNKNOWN_NOT_EXACT_BOUNDARY')
                    opening=feasible_stock_work_after_grant(w,r.ledger.actors(),'home','b',1,'ab',2,8)
                    self.assertEqual(opening is not None,produce)
                    if produce:self.assertEqual(opening['possible_stock_units'],n)
                    self.assertEqual(r.step('b',requested_action='WORK')['status'],'PERFORMED' if produce else 'BLOCKED')
                    w=r.ledger.world()[1];self.assertEqual(w['sites']['workshop']['stock_production_input'],n if produce else 2.)
                    self.assertEqual(w['sites']['home']['stock'],0.)
                    self.assertEqual(actual_controllerless_pool_transfer(w,'ba',3)['delivered_input_units'],n)
                    self.assertEqual(r.step('a',requested_action='WORK')['status'],'PERFORMED')
                    w=r.ledger.world()[1];self.assertEqual(w['sites']['workshop']['stock'],n if produce else 2.)
                    self.assertEqual(w['accounts'],cash)
                    self.assertFalse(w.get('wage_labor_periods'))
                    self.assertEqual(actual_controllerless_pool_transfer(w,'ab',2),ab)
                    for key,value in (('delivered_units',3.),('pool_transfer_output_commodity','stock'),
                                      ('no_cash_or_either_pool_owner',False),('grant_delivery_claim_units',2.)):
                        bad=deepcopy(w);q=next(q for q in bad['institutional_supply_history'] if q['contract_ref']=='ab')
                        q[key]=value
                        with self.assertRaises(ValueError):institutional_supply_contracts(bad)
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
                    self.assertEqual(r.post_sourcefree_stock_circulation(spec)['status'],'ALREADY_POSTED')
                    self.assertEqual((r.ledger.world(),r.ledger.actors(),r.verify()['events']),snap)
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:self.assertEqual((r.ledger.world(),r.ledger.actors(),r.verify()['events']),snap);self.assertTrue(r.verify()['valid'])
                finally:r.close()
