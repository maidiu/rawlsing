"""H227–229: one material nourishment course, different possible lived sources.

Actual food and body effect do not entail sensory receipt of the giver.
Independent environmental obstruction and opt-in tactile contact are existing
world conditions, not artificially constructed actor affect or memory.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h40_m2_household_reproduction import household_world
from test_h37_m2_food_production_household import semantic
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.bodily_care_contact import FEED_POLICY
from um_sorok_organism.household_reproduction import read_household_nourishment_experience

class HouseholdNourishmentReception(unittest.TestCase):
    def test_same_food_transfer_different_receivable_history(self):
        material=[]
        for mode in ('lit','dark','contact'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                db=Path(d)/'life';svc=semantic({})
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    w,people=household_world();w['sites']['home']['food']=0
                    site=w['sites']['home']
                    site['ordinary_environment']={'source_ref':'ordinary illumination',
                        'origin_clock':0,'phases':[
                        {'ticks':20 if mode=='lit' else 8,'light':'lit','sound_path':'audible'},
                        {'ticks':20,'light':'dark','sound_path':'audible'}]}
                    if mode=='contact':
                        site['direct_feeding_contact']={'policy':FEED_POLICY,'source_ref':'ordinary food contact',
                            'quality':'warm','threshold':.05}
                    r.ledger.initialize(w,people)
                    def step(who,op,obj=None,target=None):
                        return r.step(who,requested_action=op,object_ref=obj,target=target)
                    for who,op,obj in [('father','WORK',None),('father','MOVE','home'),
                                       ('father','CONTRIBUTE_HOUSEHOLD_CASH','household'),
                                       ('mother','MOVE','workshop'),('mother','BUY_HOUSEHOLD_FOOD','household'),
                                       ('mother','MOVE','home'),('mother','DELIVER_HOUSEHOLD_FOOD','household')]:
                        self.assertEqual(step(who,op,obj)['status'],'PERFORMED')
                    w=r.ledger.world()[1];self.assertEqual(w['clock'],7)
                    delivery=w['household_support_history'][-1];self.assertEqual(w['sites']['home']['food'],1)
                    before=r.ledger.actor('nadia')[1]['body']['nutrition']
                    self.assertEqual(step('mother','FEED',target='nadia')['status'],'PERFORMED')
                    w=r.ledger.world()[1];feed=w['material_feeding_events'][-1]
                    self.assertEqual(w['clock'],8);self.assertEqual(w['sites']['home']['food'],0)
                    self.assertGreater(r.ledger.actor('nadia')[1]['body']['nutrition'],before)
                    result=read_household_nourishment_experience(r.ledger,'household',delivery['id'],feed['id'])
                    self.assertEqual(result['actual_material_relation_analyst_only']['feeding_ref'],feed['id'])
                    self.assertTrue(result['not_known_material_ancestry_or_affection_or_formed_orientation'])
                    signs=result['qualified_received_feeding_signs']
                    if mode=='lit':
                        self.assertEqual([x['kind'] for x in signs],['OWN_RECEIVED_VISIBLE_FEEDING_ACT'])
                        self.assertEqual(signs[0]['source_actor_as_received'],'mother')
                    elif mode=='contact':
                        self.assertEqual([x['kind'] for x in signs],['OWN_RECEIVED_SOURCE_ANONYMOUS_FEEDING_CONTACT'])
                        self.assertIsNone(signs[0]['source_actor_as_received'])
                    else:
                        self.assertEqual(signs,[])
                        self.assertIsNone(result['own_experience_ref'])
                        self.assertEqual(result['personal_source_status'],'NO_QUALIFIED_PARTICULAR_RECEIVED_FEEDING_SIGN_NOT_NO_EXPERIENCE')
                    material.append((feed['nutrition_before'],feed['nutrition_after'],feed['food_consumed']))
                    self.assertEqual(r.ledger.actor('nadia')[1]['projects'],[])
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    self.assertEqual(read_household_nourishment_experience(r.ledger,'household',delivery['id'],feed['id']),result)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
        self.assertEqual(len(material),3)
        if len(material)==3:self.assertEqual(material,[material[0]]*3)
