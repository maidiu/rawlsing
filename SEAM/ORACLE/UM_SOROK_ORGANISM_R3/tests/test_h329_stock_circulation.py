"""H329–332: independent material arrangements may change during actual life."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import blank_world
from um_sorok_organism.parents import construct_parent
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.material_provisioning import (STOCK_POLICY,PROSPECTIVE_STOCK_CIRCULATION_POLICY,
    SUPPLY_POOL_RELEASE_POLICY,SUPPLY_GRANT_POLICY,institutional_supply_contracts,
    actual_controllerless_pool_allotment,actual_controllerless_stock_period,controllerless_stock_contract)
from tests.test_h285_controllerless_stock import elected_service

class StockCirculationEntrance(unittest.TestCase):
    def test_current_charter_after_actual_work_no_delivery_until_boundary(self):
        with TemporaryDirectory() as d:
            db=str(Path(d)/'life');svc=elected_service()
            a=construct_parent('a','A',{'answers':{'q':'yes'}},svc);a['location']='workshop'
            w=blank_world();site=w['sites']['workshop'];site.pop('controller');w['institutions'].pop('workshop_steward')
            site.update(stock=0.,stock_production_input=4.,controllerless_stock_production={'policy':STOCK_POLICY,
                'source_ref':'initial fictional local material means','stock_units_per_hour':.5,'stock_units_per_detailed_act':2.})
            w['sites']['hall']['stock']=1.
            r=ConstitutiveRuntime(db,semantic=svc)
            try:
                r.ledger.initialize(w,[a]);self.assertEqual(r.step('a')['status'],'PERFORMED')
                w=r.ledger.world()[1];actors=r.ledger.actors();n=r.verify()['events']
                s={'policy':PROSPECTIVE_STOCK_CIRCULATION_POLICY,'source_ref':'new independent public circulation',
                    'at_world_clock':1,'contracts':[
                        {'id':'release','source_ref':'future allotment','policy':SUPPLY_POOL_RELEASE_POLICY,
                         'supplier_site':'workshop','supplier':None,'buyer_site':'hall','buyer':'hall_board',
                         'commodity':'stock','first_due':3,'last_due':3,'interval':1,'units_per_delivery':4.,'unit_price':0.},
                        {'id':'grant','source_ref':'future input grant','policy':SUPPLY_GRANT_POLICY,
                         'supplier_site':'hall','supplier':'hall_board','buyer_site':'workshop','buyer':None,
                         'commodity':'stock','first_due':3,'last_due':3,'interval':1,'units_per_delivery':2.,'unit_price':0.}]}
                for mode in ('past','duplicate','wrong_policy','bad_owner'):
                    bad=deepcopy(s)
                    if mode=='past':bad['at_world_clock']=0
                    elif mode=='duplicate':bad['contracts'][1]['id']='release'
                    elif mode=='wrong_policy':bad['contracts'][0]['policy']='invented'
                    else:bad['contracts'][0]['buyer']='unknown'
                    with self.subTest(mode=mode),self.assertRaises(ValueError):r.post_sourcefree_stock_circulation(bad)
                    self.assertEqual((r.ledger.world()[1],r.ledger.actors(),r.verify()['events']),(w,actors,n))
                self.assertEqual(r.post_sourcefree_stock_circulation(s)['status'],'POSTED_SOURCEFREE')
                q=r.ledger.world()[1]
                self.assertEqual(q['sites'],w['sites']);self.assertEqual(q['clock'],w['clock']);self.assertEqual(q['public_history'],w['public_history'])
                self.assertEqual(q['accounts'],w['accounts']);self.assertEqual(r.ledger.actors(),actors)
                self.assertFalse(q.get('institutional_supply_history'))
                p=r.background(2,[],electing_actor_ids=['a'])['period'];q=r.ledger.world()[1]
                proc,=p['processes']
                self.assertEqual(actual_controllerless_stock_period(q,p['id'],proc['source_ref'])['stock_units_produced'],2.)
                release=actual_controllerless_pool_allotment(q,'release',3)
                self.assertEqual(release['delivered_units'],4.)
                self.assertEqual(release['minimum_group_output_released'],2.)
                self.assertEqual(q['sites']['hall']['stock'],4.)
                self.assertEqual(q['sites']['workshop']['stock'],0.)
                self.assertEqual(q['sites']['workshop']['stock_production_input'],1.)
                # Hall's simultaneous incoming allotment cannot fund its
                # grant; the opening 1 unit limits it.
                self.assertEqual(next(x for x in q['institutional_supply_history'] if x['contract_ref']=='grant')['delivered_units'],1.)
                self.assertEqual(q['accounts'],w['accounts'])
                snap=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
                self.assertEqual(r.post_sourcefree_stock_circulation(s)['status'],'ALREADY_POSTED')
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.verify()['events']),snap)
                bad=deepcopy(q);bad['institutional_supply_contracts'][0]['units_per_delivery']=1.
                with self.assertRaises(ValueError):institutional_supply_contracts(bad)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=svc)
            try:self.assertEqual((r.ledger.world(),r.ledger.actors(),r.verify()['events']),snap);self.assertTrue(r.verify()['valid'])
            finally:r.close()
