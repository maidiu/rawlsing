"""H319–322: prospective current-cut contract on an already living ledger."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import blank_world
from um_sorok_organism.parents import construct_parent
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.material_provisioning import SUPPLY_GRANT_POLICY,STOCK_KIND,actual_controllerless_stock_period,actual_controllerless_stock_beat
from um_sorok_organism.routine_sources import adult_trial_course_options
from tests.test_h285_controllerless_stock import elected_service

class ProspectiveStock(unittest.TestCase):
    def test_current_cut_zero_feedstock_preserves_actual_prior_life(self):
        with TemporaryDirectory() as d:
            db=str(Path(d)/'life');svc=elected_service()
            a=construct_parent('a','A',{'answers':{'q':'yes'}},svc);a['location']='workshop'
            w=blank_world();site=w['sites']['workshop'];site.pop('controller');w['institutions'].pop('workshop_steward')
            site['stock']=0.;w['sites']['hall']['stock']=2.
            r=ConstitutiveRuntime(db,semantic=svc)
            try:
                r.ledger.initialize(w,[a])
                self.assertEqual(r.step('a')['status'],'PERFORMED')
                old=r.ledger.world()[1];actors=r.ledger.actors();events=r.verify()['events']
                self.assertEqual(old['sites']['workshop']['stock'],2.)
                self.assertIsNone(actual_controllerless_stock_beat(old,'a',1))
                self.assertFalse([x for x in adult_trial_course_options(old,actors['a'],2) if x['kind']==STOCK_KIND])
                s={'at_world_clock':1,'location':'workshop',
                    'contract':{'policy':'SOURCEFREE_FINITE_CONTROLLERLESS_STOCK_R1','source_ref':'explicit present material premise',
                        'stock_units_per_hour':.5,'stock_units_per_detailed_act':2.},
                    'input_grants':[{'id':'grant','source_ref':'future independent charter','policy':SUPPLY_GRANT_POLICY,
                        'supplier_site':'hall','supplier':'hall_board','buyer_site':'workshop','buyer':None,'commodity':'stock',
                        'first_due':3,'last_due':3,'interval':1,'units_per_delivery':2.,'unit_price':0.}]}
                for mode in ('past','excess','wrong_donor','future','invented_grant'):
                    bad=deepcopy(s)
                    if mode=='past':bad['at_world_clock']=0
                    elif mode=='future':bad['at_world_clock']=2
                    elif mode=='excess':bad['opening_input_from_existing_stock']=3.
                    elif mode=='wrong_donor':bad['input_grants'][0]['supplier']='invented'
                    else:bad['input_grants'][0]['first_due']=1
                    with self.subTest(mode=mode),self.assertRaises(ValueError):r.post_sourcefree_stock_means(bad)
                    self.assertEqual((r.ledger.world()[1],r.ledger.actors(),r.verify()['events']),(old,actors,events))
                out=r.post_sourcefree_stock_means(s)
                self.assertEqual(out['status'],'POSTED_SOURCEFREE')
                w=r.ledger.world()[1];self.assertEqual(w['clock'],old['clock'])
                self.assertEqual(r.ledger.actors(),actors)
                for k in ('public_history','historical_periods','cues','accounts','routine_source_registry'):
                    self.assertEqual(w[k],old[k])
                self.assertEqual(w['sites']['workshop']['stock'],2.)
                self.assertEqual(w['sites']['workshop']['stock_production_input'],0.)
                self.assertIsNone(actual_controllerless_stock_beat(w,'a',1))
                self.assertEqual(len([x for x in adult_trial_course_options(w,actors['a'],2) if x['kind']==STOCK_KIND]),3)
                p=r.background(2,[],electing_actor_ids=['a'])['period'];w=r.ledger.world()[1]
                proc,=p['processes'];self.assertEqual(actual_controllerless_stock_period(w,p['id'],proc['source_ref'])['stock_units_produced'],0.)
                self.assertEqual(w['sites']['workshop']['stock_production_input'],2.)
                self.assertEqual(w['sites']['hall']['stock'],0.)
                self.assertEqual(w['sites']['workshop']['stock'],2.)
                self.assertEqual(w['public_history'],old['public_history'])
                p2=r.background(2,[],electing_actor_ids=['a'])['period'];w=r.ledger.world()[1]
                proc2,=p2['processes'];self.assertEqual(actual_controllerless_stock_period(w,p2['id'],proc2['source_ref'])['stock_units_produced'],2.)
                self.assertEqual(w['sites']['workshop']['stock'],4.)
                self.assertEqual(w['sites']['workshop']['stock_production_input'],0.)
                self.assertEqual(actual_controllerless_stock_period(w,p['id'],proc['source_ref'])['stock_units_produced'],0.)
                snap=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
                self.assertEqual(r.post_sourcefree_stock_means(s)['status'],'ALREADY_POSTED')
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.verify()['events']),snap)
                bad=deepcopy(s);bad['contract']['stock_units_per_hour']=1.
                with self.assertRaises(ValueError):r.post_sourcefree_stock_means(bad)
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.verify()['events']),snap)
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=svc)
            try:
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.verify()['events']),snap)
                self.assertTrue(r.verify()['valid'])
                self.assertEqual(r.step('a',requested_action='WORK')['status'],'BLOCKED')
                self.assertIsNone(actual_controllerless_stock_beat(r.ledger.world()[1],'a',6))
                self.assertIsNone(actual_controllerless_stock_beat(r.ledger.world()[1],'a',1))
            finally:r.close()
