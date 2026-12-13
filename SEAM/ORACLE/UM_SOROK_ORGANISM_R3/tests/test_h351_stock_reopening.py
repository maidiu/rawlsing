"""H351–354: actual historical shortage, independent replenishment and own local inquiry."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import blank_world,adult
from um_sorok_organism.parents import construct_parent
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.material_provisioning import (STOCK_POLICY,SUPPLY_GRANT_POLICY,stock_input_notice_ref,
    personally_lived_stock_input_observation,actual_controllerless_input_grant,feasible_stock_work_after_grant,
    qualified_stock_input_sign)
from um_sorok_organism.ordinary_life import read_actor_lived_course
from um_sorok_organism.continuity_clock import qualify_contingent_world_notice
from tests.test_h285_controllerless_stock import elected_service

class StockReopening(unittest.TestCase):
    def test_own_snapshot_grant_and_current_opening_stay_distinct(self):
        for deliver in (True,False):
            with self.subTest(deliver=deliver),TemporaryDirectory() as d:
                svc=elected_service();db=str(Path(d)/'life')
                a=construct_parent('a','A',{'answers':{'q':'yes'}},svc);a['location']='workshop'
                b=adult('b','B','workshop')
                w=blank_world();s=w['sites']['workshop'];s.pop('controller');w['institutions'].pop('workshop_steward')
                notice=stock_input_notice_ref('workshop')
                s.update(stock=0.,stock_production_input=0.,controllerless_stock_input_notice_ref=notice,
                    controllerless_stock_production={'policy':STOCK_POLICY,'source_ref':'fictional bounded production',
                        'stock_units_per_hour':.5,'stock_units_per_detailed_act':2.})
                w['public_notices']=[{'id':notice,'location':'workshop','public':True,
                    'public_terms':['local_stock_input_inquiry'],'public_text':'Local work input may be inspected.'}]
                w['sites']['hall']['stock']=2.*deliver
                w['institutional_supply_contracts']=[{'id':'grant','source_ref':'independent supply premise','policy':SUPPLY_GRANT_POLICY,
                    'supplier_site':'hall','supplier':'hall_board','buyer_site':'workshop','buyer':None,
                    'commodity':'stock','first_due':2,'last_due':2,'interval':1,'units_per_delivery':2.,'unit_price':0.}]
                r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    r.ledger.initialize(w,[a,b])
                    def world():return r.ledger.world()[1]
                    def people():return r.ledger.actors()
                    def actor():return r.ledger.actor('a')[1]
                    def feasible(w,actors):return feasible_stock_work_after_grant(w,actors,'workshop','a',1,'grant',2,8)
                    self.assertEqual(r.step('a',requested_action='WORK')['status'],'BLOCKED')
                    self.assertIsNone(feasible(world(),people()))
                    self.assertEqual(r.step('a',requested_action='INSPECT',object_ref=notice)['status'],'PERFORMED')
                    w=world();cue=next(q for q in w['cues'] if 'stock_input_inspection' in q)
                    prior=personally_lived_stock_input_observation(w,actor(),cue['id'])
                    self.assertIsNotNone(prior)
                    self.assertEqual(prior['available_input_units_as_received'],0.)
                    self.assertIsNone(personally_lived_stock_input_observation(w,people()['b'],cue['id']))
                    grant=actual_controllerless_input_grant(w,'grant',2)
                    self.assertEqual(grant['delivered_input_units'],2.*deliver)
                    q={'kind':'ACTOR_FEASIBLE_STOCK_WORK_AFTER_GRANT','actor_ref':'a','shortage_clock':1,
                        'grant_contract_ref':'grant','grant_clock':2,'max_age':8}
                    offer={'offer_id':'local-opening','at_world_clock':2,'location':'workshop','kind':'ordinary_contact',
                        'tags':['ordinary'],'description':'An ordinary work occasion may be available.',
                        'required_actor_locations':{},'required_context':[q]}
                    original=(r.ledger.world(),people())
                    opening=feasible(w,original[1])
                    self.assertEqual(opening is not None,deliver)
                    verdict=qualify_contingent_world_notice(w,original[1],offer)
                    self.assertEqual(verdict['status'],'ELIGIBLE_SOURCEFREE_NOTICE_ONLY' if deliver else 'INAPPLICABLE_ACTUAL_CONTEXT_DIVERGED')
                    self.assertEqual((r.ledger.world(),people()),original)
                    if deliver:
                        self.assertEqual(opening['possible_stock_units'],2.)
                        fatigued=deepcopy(original[1]);fatigued['a']['body']['rest']=0.
                        self.assertIsNone(feasible(w,fatigued))
                        bad=deepcopy(w);bad['institutional_supply_history'][0]['delivered_units']=3.
                        self.assertIsNone(feasible(bad,original[1]))
                    self.assertEqual(r.step('a',requested_action='INSPECT',object_ref=notice)['status'],'PERFORMED')
                    w=world();cue2=next(q for q in w['cues'] if 'stock_input_inspection' in q and q['clock']==3)
                    later=personally_lived_stock_input_observation(w,actor(),cue2['id'])
                    self.assertEqual(later['available_input_units_as_received'],2.*deliver)
                    self.assertEqual(personally_lived_stock_input_observation(w,actor(),cue['id']),prior)
                    self.assertFalse(qualified_stock_input_sign(w,actor(),cue,'workshop'))
                    self.assertEqual(r.step('a',requested_action='WORK')['status'],'PERFORMED' if deliver else 'BLOCKED')
                    w=world();self.assertIsNone(feasible(w,people()))
                    self.assertEqual(personally_lived_stock_input_observation(w,actor(),cue2['id']),later)
                    timeline=read_actor_lived_course(r.ledger,'a',1,4)['timeline']
                    snaps=[s['received_stock_input_snapshot'] for row in timeline
                        for s in row.get('received_sign_sources',[]) if 'received_stock_input_snapshot' in s]
                    self.assertEqual([s['available_input_units_as_received'] for s in snaps],[0.,2.*deliver])
                    foreign=read_actor_lived_course(r.ledger,'b',1,4)['timeline']
                    self.assertFalse(any('received_stock_input_snapshot' in s for row in foreign for s in row.get('received_sign_sources',[])))
                    bad=deepcopy(w);bad['stock_input_inspections'][0]['inspection']['available_input_units']=3.
                    self.assertIsNone(personally_lived_stock_input_observation(bad,actor(),cue['id']))
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),people(),timeline)
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    self.assertEqual((r.ledger.world(),people(),read_actor_lived_course(r.ledger,'a',1,4)['timeline']),snap)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
