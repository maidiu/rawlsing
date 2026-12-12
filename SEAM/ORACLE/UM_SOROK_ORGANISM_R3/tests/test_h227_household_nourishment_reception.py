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
from um_sorok_organism.bodily_care_contact import FEED_POLICY,FEED_KIND
from um_sorok_organism.constitution import actor_access
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.household_reproduction import read_household_nourishment_experience

class HouseholdNourishmentReception(unittest.TestCase):
    def test_same_food_transfer_bare_runtime_receipt_and_secondary_sign_gap(self):
        self.matched_course(joined=False)

    def test_responsive_feeding_bare_receipt_distinct_from_passive_reception(self):
        self.matched_course(joined=False,responsive=True)

    def matched_course(self,*,joined,responsive=False):
        def model(task,p):
            if task=='actor_attempt':
                action='FEED' if p['actor']['id']=='mother' and p.get('requesting_actor')=='nadia' else 'WAIT'
                return {'task':task,'action':action}
            if task=='development':return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        material=[]
        for mode in ('lit','dark','contact'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(model)) if responsive else semantic({})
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
                    performed=(step('nadia','SIGNAL',target='mother') if responsive
                               else step('mother','FEED',target='nadia'))
                    self.assertEqual(performed['status'],'PERFORMED')
                    if responsive:self.assertEqual(performed['coactor'],'FEED')
                    w=r.ledger.world()[1];feed=w['material_feeding_events'][-1]
                    self.assertEqual(w['clock'],8);self.assertEqual(w['sites']['home']['food'],0)
                    self.assertGreater(r.ledger.actor('nadia')[1]['body']['nutrition'],before)
                    result=read_household_nourishment_experience(r.ledger,'household',delivery['id'],feed['id'])
                    self.assertEqual(result['actual_material_relation_analyst_only']['feeding_ref'],feed['id'])
                    self.assertTrue(result['not_known_material_ancestry_or_affection_or_formed_orientation'])
                    signs=result['qualified_received_feeding_signs']
                    if mode=='lit':
                        if not responsive or joined:
                            self.assertEqual([x['kind'] for x in signs],['OWN_RECEIVED_VISIBLE_FEEDING_ACT'])
                            self.assertEqual(signs[0]['source_actor_as_received'],'mother')
                        else:
                            self.assertEqual(signs,[])
                            self.assertIsNone(result['own_experience_ref'])
                    elif mode=='contact':
                        child=r.ledger.actor('nadia')[1]
                        raw=[q for q in w['cues'] if q.get('feeding_contact_material_ref')==feed['id']]
                        self.assertEqual(len(raw),1)
                        accessible=[q for q in actor_access(child,w).cues if q['kind']==FEED_KIND]
                        self.assertEqual([q['id'] for q in accessible],[raw[0]['id']])
                        self.assertIsNone(accessible[0]['source_actor'])
                        if joined:
                            self.assertEqual([x['kind'] for x in signs],['OWN_RECEIVED_SOURCE_ANONYMOUS_FEEDING_CONTACT'])
                            self.assertIsNone(signs[0]['source_actor_as_received'])
                        else:
                            # Executed adverse H227: bare runtime omits a
                            # secondary accessible contact from the receipt.
                            self.assertEqual(signs,[])
                            self.assertIsNone(result['own_experience_ref'])
                            self.assertEqual(result['personal_source_status'],
                                'NO_QUALIFIED_PARTICULAR_RECEIVED_FEEDING_SIGN_NOT_NO_EXPERIENCE')
                    else:
                        self.assertEqual(signs,[])
                        self.assertIsNone(result['own_experience_ref'])
                        self.assertEqual(result['personal_source_status'],'NO_QUALIFIED_PARTICULAR_RECEIVED_FEEDING_SIGN_NOT_NO_EXPERIENCE')
                    if signs:
                        self.assertEqual(result['personal_participation_source'],
                            'OWN_SIGNAL_WITH_ACTUAL_INDEPENDENT_FEEDING_NOT_SIGNAL_MOTIVE' if responsive
                            else 'OWN_PASSIVE_RECEIVED_FEEDING')
                    else:self.assertIsNone(result['personal_participation_source'])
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
