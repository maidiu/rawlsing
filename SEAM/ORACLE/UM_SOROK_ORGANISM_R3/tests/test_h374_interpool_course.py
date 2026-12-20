"""H374–377: historical composition of mixed transferred input over several actual works."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import blank_world,adult
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.material_provisioning import (
    STOCK_POLICY,SUPPLY_GRANT_POLICY,actual_interpool_reproduction_course,actual_interpool_reproduction)
from um_sorok_organism.continuity_clock import qualify_contingent_world_notice
from tests.test_h363_polycentric_stock import contract
from tests.test_h285_controllerless_stock import elected_service

class HistoricalInterpoolCourse(unittest.TestCase):
    def test_dilution_partial_and_cumulative_actual_consumption(self):
        for finish in (True,False):
            with self.subTest(finish=finish),TemporaryDirectory() as d:
                w=blank_world();w['institutions'].pop('workshop_steward');w['sites']['workshop'].pop('controller')
                for site,stock,inputs in (('workshop',2.,2.),('home',0.,2.)):
                    w['sites'][site].update(stock=stock,stock_production_input=inputs,
                        controllerless_stock_production={'policy':STOCK_POLICY,'source_ref':'local pool '+site,
                            'stock_units_per_hour':.5,'stock_units_per_detailed_act':2.})
                w['sites']['hall']['stock']=1.
                w['institutional_supply_contracts']=[contract('ab','workshop','home',1,1,3.),
                    {'id':'later','source_ref':'independent later feedstock','policy':SUPPLY_GRANT_POLICY,
                     'supplier_site':'hall','supplier':'hall_board','buyer_site':'home','buyer':None,'commodity':'stock',
                     'first_due':2,'last_due':2,'interval':1,'units_per_delivery':1.,'unit_price':0.}]
                db=str(Path(d)/'life');svc=elected_service();r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    r.ledger.initialize(w,[adult('a','A','workshop'),adult('b','B','home')])
                    self.assertEqual(r.step('a',requested_action='WORK')['status'],'PERFORMED')
                    self.assertEqual(r.step('b',requested_action='WORK')['status'],'PERFORMED')
                    w=r.ledger.world()[1]
                    early=actual_interpool_reproduction_course(w,'ab',1,2)
                    self.assertIsNotNone(early)
                    self.assertEqual((early['minimum_transferred_input_consumed'],early['maximum_transferred_input_consumed']),(0.,2.))
                    self.assertEqual(early['closing_input'],4.)
                    self.assertEqual([q['kind'] for q in early['course']],['ACTUAL_PRODUCTION','ACTUAL_INCOMING_INPUT'])
                    self.assertEqual(r.step('b',requested_action='REST')['status'],'PERFORMED')
                    self.assertEqual(r.step('b',requested_action='WORK')['status'],'PERFORMED')
                    w=r.ledger.world()[1]
                    middle=actual_interpool_reproduction_course(w,'ab',1,4)
                    self.assertEqual((middle['minimum_transferred_input_consumed'],middle['maximum_transferred_input_consumed']),(1.,3.))
                    self.assertEqual(middle['closing_input'],2.)
                    self.assertIsNone(actual_interpool_reproduction(w,'ab',1,4))
                    self.assertEqual(r.step('b',requested_action='WORK' if finish else 'WAIT')['status'],'PERFORMED')
                    w=r.ledger.world()[1];end=actual_interpool_reproduction_course(w,'ab',1,5)
                    self.assertEqual(end is not None,finish)
                    if finish:
                        self.assertEqual((end['minimum_transferred_input_consumed'],end['maximum_transferred_input_consumed']),(3.,3.))
                        self.assertEqual((end['minimum_source_group_output_reconstituted'],end['maximum_source_group_output_reconstituted']),(1.,2.))
                        self.assertEqual(end['closing_input'],0.)
                    self.assertEqual(actual_interpool_reproduction_course(w,'ab',1,2),early)
                    self.assertEqual(actual_interpool_reproduction_course(w,'ab',1,4),middle)
                    offer={'offer_id':'historical-material-course','at_world_clock':5,'location':'home','kind':'ordinary_contact',
                        'tags':['ordinary'],'description':'An ordinary occasion.','required_actor_locations':{},
                        'required_context':[{'kind':'RECENT_INTERPOOL_REPRODUCTION_COURSE','contract_ref':'ab','transfer_clock':1,
                            'production_end_clock':4,'max_age':2,'minimum':1.}]}
                    prior=(r.ledger.world(),r.ledger.actors())
                    self.assertEqual(qualify_contingent_world_notice(w,prior[1],offer)['status'],'ELIGIBLE_SOURCEFREE_NOTICE_ONLY')
                    offer['required_context'][0]['minimum']=2.
                    self.assertEqual(qualify_contingent_world_notice(w,prior[1],offer)['status'],'INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED')
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),prior)
                    bad=deepcopy(w);bad['controllerless_stock_history']=[q for q in bad['controllerless_stock_history'] if q['end_clock']!=2]
                    self.assertIsNone(actual_interpool_reproduction_course(bad,'ab',1,4))
                    bad=deepcopy(w);bad['institutional_supply_history']=[q for q in bad['institutional_supply_history'] if q['contract_ref']!='later']
                    self.assertIsNone(actual_interpool_reproduction_course(bad,'ab',1,4))
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                    self.assertEqual(actual_interpool_reproduction_course(r.ledger.world()[1],'ab',1,4),middle)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()


class AggregateInterpoolCourse(unittest.TestCase):
    def test_actual_actor_elected_compressed_work_then_detailed_work(self):
        from um_sorok_organism.parents import construct_parent
        from um_sorok_organism.organism import eligible
        from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY
        from um_sorok_organism.material_provisioning import STOCK_KIND,actual_controllerless_stock_period
        with TemporaryDirectory() as d:
            svc=elected_service();w=blank_world()
            w['institutions'].pop('workshop_steward');w['sites']['workshop'].pop('controller')
            for site,stock,inputs in (('home',2.,2.),('workshop',0.,4.)):
                w['sites'][site].update(stock=stock,stock_production_input=inputs,
                    controllerless_stock_production={'policy':STOCK_POLICY,'source_ref':'bounded local means '+site,
                        'stock_units_per_hour':.5,'stock_units_per_detailed_act':2.})
            w['sites']['workshop']['ordinary_lived_course']=LIVED_COURSE_POLICY
            w['sites']['hall']['stock']=1.
            w['institutional_supply_contracts']=[contract('ab','home','workshop',2,2,3.),
                {'id':'later','source_ref':'independent later feedstock','policy':SUPPLY_GRANT_POLICY,
                 'supplier_site':'hall','supplier':'hall_board','buyer_site':'workshop','buyer':None,'commodity':'stock',
                 'first_due':4,'last_due':4,'interval':1,'units_per_delivery':1.,'unit_price':0.}]
            b=construct_parent('b','B',{'answers':{'q':'yes'}},svc);b['location']='workshop'
            db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=svc)
            try:
                r.ledger.initialize(w,[adult('a','A','home'),b])
                out=r.step('b');self.assertEqual((out['attempt'],out['status']),('WORK','PERFORMED'))
                self.assertEqual(r.step('a',requested_action='WORK')['status'],'PERFORMED')
                w=r.ledger.world()[1];before=deepcopy(w['public_history'])
                p=r.background(2,[],electing_actor_ids=['b'])['period']
                w=r.ledger.world()[1]
                proc,=[q for q in p['processes'] if q['kind']==STOCK_KIND]
                self.assertEqual(actual_controllerless_stock_period(w,p['id'],proc['source_ref'])['stock_units_produced'],2.)
                self.assertEqual(w['public_history'],before)
                early=actual_interpool_reproduction_course(w,'ab',2,4)
                self.assertIsNotNone(early)
                self.assertEqual(early['course'][0]['mode'],'AGGREGATE_PERIOD')
                self.assertEqual((early['minimum_transferred_input_consumed'],early['maximum_transferred_input_consumed']),(0.,2.))
                self.assertEqual(early['closing_input'],4.)
                for _ in range(3):
                    if eligible(r.ledger.actor('b')[1]['body'],'WORK')[0]:break
                    self.assertEqual(r.step('b',requested_action='REST')['status'],'PERFORMED')
                self.assertTrue(eligible(r.ledger.actor('b')[1]['body'],'WORK')[0])
                self.assertEqual(r.step('b',requested_action='WORK')['status'],'PERFORMED')
                w=r.ledger.world()[1];late=actual_interpool_reproduction_course(w,'ab',2,w['clock'])
                self.assertIsNotNone(late)
                self.assertEqual((late['minimum_transferred_input_consumed'],late['maximum_transferred_input_consumed']),(1.,3.))
                self.assertEqual([q['mode'] for q in late['course'] if q['kind']=='ACTUAL_PRODUCTION'],['AGGREGATE_PERIOD','DETAILED_ACT'])
                self.assertEqual(actual_interpool_reproduction_course(w,'ab',2,4),early)
                self.assertFalse(w.get('wage_labor_periods'))
                self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=svc)
            try:
                self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                self.assertEqual(actual_interpool_reproduction_course(r.ledger.world()[1],'ab',2,4),early)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
