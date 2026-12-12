"""H312: other people's actual material activity becomes a later practical means."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.parents import construct_parent
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.material_provisioning import STOCK_POLICY,STOCK_KIND,actual_controllerless_material_use,actual_controllerless_stock_beat
from tests.test_h285_controllerless_stock import elected_service

def service():
    base=elected_service().provider
    def cb(task,p):
        if task=='adult_constructor' and p['actor_id']=='b':
            return {'task':task,'forms':[{'id':'f','kind':'PRACTICE','content':'Making ordinary things',
                'object':'making','cues':['material_object','stock'],'enables':['MAKE_OBJECT']}],
                'projects':[{'id':'make','object':'a useful object','means':['MAKE_OBJECT'],'priority':.6,'status':'active'}]}
        if task=='actor_attempt' and p['actor']['id']=='b':
            rows=[q for q in p['practical_options'] if q.get('operation')=='MAKE_OBJECT' and q.get('project_id')=='make']
            return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
        return base.propose(task,p)
    return ValidatingSemanticService(CallbackLLMProvider(cb))

class StockToIndependentArtifact(unittest.TestCase):
    def test_stock_output_enables_distinct_maker_and_own_inspection(self):
        for opening in (0.,2.):
            with self.subTest(opening=opening),TemporaryDirectory() as d:
                svc=service();db=str(Path(d)/'life')
                a=construct_parent('a','A',{'answers':{'q':'yes'}},svc);a['location']='workshop'
                b=construct_parent('b','B',{'answers':{'q':'yes'}},svc);b['location']='workshop'
                c=adult('c','C','home')
                w=blank_world();site=w['sites']['workshop'];site.pop('controller')
                w['institutions'].pop('workshop_steward')
                site.update(stock=opening,stock_production_input=4.,
                    controllerless_stock_production={'policy':STOCK_POLICY,'source_ref':'finite work means',
                        'stock_units_per_hour':.5,'stock_units_per_detailed_act':2.})
                r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    r.ledger.initialize(w,[a,b,c])
                    self.assertEqual((r.step('a')['status']),'PERFORMED')
                    w=r.ledger.world()[1];g=actual_controllerless_stock_beat(w,'a',1)
                    self.assertIsNotNone(g);accounts=deepcopy(w['accounts'])
                    # Independently selected material activity, not an assignment to b.
                    result=r.step('b')
                    self.assertEqual((result['attempt'],result['status']),('MAKE_OBJECT','PERFORMED'))
                    w=r.ledger.world()[1];ref,=w['material_objects']
                    obj=w['material_objects'][ref]
                    self.assertEqual((obj['maker'],obj['owner']),('b','b'))
                    self.assertEqual(w['sites']['workshop']['stock'],opening)
                    self.assertEqual(w['accounts'],accounts)
                    receipt=actual_controllerless_material_use(w,ref,2)
                    self.assertIsNotNone(receipt)
                    self.assertEqual(receipt['group_ref'],g['id'])
                    self.assertEqual(receipt['minimum_group_output_used'],max(0.,2.-opening))
                    self.assertEqual(receipt['maximum_group_output_used'],2.)
                    self.assertEqual(receipt['producer_contribution_bounds'],[{'actor':'a','minimum_output_used':max(0.,2.-opening),'maximum_output_used':2.}])
                    bad=deepcopy(w);bad['controllerless_stock_history'][0]['closing_stock']+=1
                    self.assertIsNone(actual_controllerless_material_use(bad,ref,2))
                    bad=deepcopy(w);bad['material_claims']=[]
                    self.assertIsNone(actual_controllerless_material_use(bad,ref,2))
                    # A later actual encounter, without analytic provenance
                    # being supplied to the actor as personal knowledge.
                    self.assertEqual(r.step('c',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                    self.assertEqual(r.step('c',requested_action='INSPECT',object_ref=ref)['status'],'PERFORMED')
                    self.assertTrue(any(q.get('material_object_ref')==ref for q in r.ledger.actor('c')[1]['object_encounters']))
                    self.assertNotIn('controllerless_pool_use_basis',str(r.ledger.actor('c')[1]['object_encounters']))
                    w=r.ledger.world()[1];self.assertEqual(actual_controllerless_material_use(w,ref,2),receipt)
                    self.assertTrue(r.verify()['valid']);snap=(r.ledger.world(),r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:self.assertEqual((r.ledger.world(),r.ledger.actors()),snap);self.assertTrue(r.verify()['valid'])
                finally:r.close()

    def test_aggregate_output_enables_other_material_activity(self):
        with TemporaryDirectory() as d:
            svc=service();a=construct_parent('a','A',{'answers':{'q':'yes'}},svc);a['location']='workshop'
            b=construct_parent('b','B',{'answers':{'q':'yes'}},svc);b['location']='workshop'
            w=blank_world();site=w['sites']['workshop'];site.pop('controller');w['institutions'].pop('workshop_steward')
            site.update(stock=0.,stock_production_input=4.,controllerless_stock_production={'policy':STOCK_POLICY,
                'source_ref':'finite work means','stock_units_per_hour':.5,'stock_units_per_detailed_act':2.})
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=svc)
            try:
                r.ledger.initialize(w,[a,b]);self.assertEqual(r.step('a')['status'],'PERFORMED')
                # Spend the first two units through an actual independent maker.
                self.assertEqual(r.step('b')['status'],'PERFORMED')
                r.step('b',requested_action='REST')
                p=r.background(2,[],electing_actor_ids=['a'])['period']
                w=r.ledger.world()[1];self.assertEqual(w['sites']['workshop']['stock'],2.)
                self.assertEqual(r.step('b')['status'],'PERFORMED')
                w=r.ledger.world()[1];ref=next(q for q in w['material_objects'] if w['material_objects'][q]['created_clock']==p['end']+1)
                row=actual_controllerless_material_use(w,ref,p['end']+1)
                self.assertIsNotNone(row);self.assertEqual(row['minimum_group_output_used'],2.)
                self.assertEqual(row['producer_contribution_bounds'][0]['actor'],'a')
                self.assertEqual(w['sites']['workshop']['stock'],0.)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
