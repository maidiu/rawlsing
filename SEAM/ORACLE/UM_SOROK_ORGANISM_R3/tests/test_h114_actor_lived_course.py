"""H114: own aggregate course is neither another's history nor a microevent."""
from copy import deepcopy
import unittest
from um_sorok_organism.types import adult,newborn,blank_world,stable_id
from um_sorok_organism.ordinary_life import (passage,LIVED_COURSE_POLICY,
    resolve_actor_period_course,actor_local_period_basis)

class ActorCourse(unittest.TestCase):
    def test_unmodeled_ordinary_time_and_actor_separation(self):
        w=blank_world();w['sites']['home']['ordinary_lived_course']=LIVED_COURSE_POLICY
        w['sites']['home']['ordinary_environment']={'source_ref':'daily-cycle','origin_clock':0,'phases':[
            {'ticks':2,'light':'lit','sound_path':'audible'},
            {'ticks':2,'light':'dark','sound_path':'blocked'}]}
        a={'a':adult('a','A'),'b':adult('b','B','workshop'),'c':newborn('c','C')}
        w['positions']={k:v['location'] for k,v in a.items()}
        before=deepcopy(a);p=passage(w,a,4,[])
        self.assertEqual({r['actor'] for r in p['actor_lived_courses']},{'a','c'})
        self.assertIsNone(resolve_actor_period_course(w,p['id'],'b'))
        for aid in ('a','c'):
            q=resolve_actor_period_course(w,p['id'],aid)
            self.assertEqual(q['body_before']['nutrition'],before[aid]['body']['nutrition'])
            self.assertEqual(q['body_after']['nutrition'],a[aid]['body']['nutrition'])
            self.assertEqual(q['material_effects'],[])
            self.assertEqual(q['qualified_modeled_processes'],[])
            self.assertEqual(q['individual_occurrences'],'UNKNOWN_NOT_RENDERED')
            self.assertEqual(len(q['objective_environment_opportunity_refs']),1)
            basis=actor_local_period_basis(w,a[aid],p['id'])
            self.assertEqual(basis['qualified_personal_aggregate_receipt_refs'],[])
            self.assertNotIn('objective_environment_opportunity_refs',basis)
            self.assertNotIn('material_effects',basis)
        bad=deepcopy(w);q=bad['historical_periods'][-1]['actor_lived_courses'][0]
        q['material_effects']=[{'role':'CARE_RECEIVED','ref':'invented','digest':'forged'}]
        q['id']=stable_id('actor_lived_course',{k:v for k,v in q.items() if k!='id'})
        with self.assertRaisesRegex(ValueError,'LIVED_COURSE_EFFECT_SOURCE_MISMATCH'):
            resolve_actor_period_course(bad,p['id'],q['actor'])
        bad=deepcopy(w);bad['historical_time_allocations']=[]
        with self.assertRaisesRegex(ValueError,'LIVED_COURSE_SOURCE_MISMATCH'):
            resolve_actor_period_course(bad,p['id'],'a')
    def test_legacy_world_no_new_record(self):
        w=blank_world();a={'a':adult('a','A')};w['positions']={'a':'home'}
        p=passage(w,a,1,[])
        self.assertNotIn('actor_lived_courses',p)
        self.assertIsNone(actor_local_period_basis(w,a['a'],p['id']))

    def test_actual_plural_provision_and_absence_of_personal_receipt(self):
        from tests.test_material_provisioning_r16 import family,process
        for mode in ('stock','no_stock','severed_receipt'):
            with self.subTest(mode=mode):
                w,a=family(include_sibling=True)
                w['sites']['home']['ordinary_lived_course']=LIVED_COURSE_POLICY
                if mode=='no_stock':w['sites']['home']['food']=0
                ps=[process(w,a,'mother','nadia',days=5,units=.5,desc='own'),
                    process(w,a,'father','sibling',days=5,units=.5,desc='other')]
                p=passage(w,a,5,ps);period=p['id']
                n=resolve_actor_period_course(w,period,'nadia');s=resolve_actor_period_course(w,period,'sibling')
                m=resolve_actor_period_course(w,period,'mother')
                self.assertEqual([q['role'] for q in n['material_effects']],['PROVISION_RECEIVED'])
                self.assertEqual([q['role'] for q in m['material_effects']],['PROVISION_GIVEN'])
                self.assertEqual(n['material_effects'][0]['ref'],m['material_effects'][0]['ref'])
                self.assertNotEqual(n['material_effects'][0]['ref'],s['material_effects'][0]['ref'])
                reader=deepcopy(a['nadia'])
                if mode=='severed_receipt':reader['undergone_care_periods']=[]
                basis=actor_local_period_basis(w,reader,period)
                self.assertEqual(bool(basis['qualified_personal_aggregate_receipt_refs']),mode=='stock')
                if mode=='stock':
                    own=a['nadia']['undergone_care_periods'][0]
                    self.assertEqual(basis['qualified_personal_aggregate_receipt_refs'],[own['id']])
                    for field,value in [('id','forged'),('caregiver_ref','father'),('actor_identified_source_of_relief','KNOWN'),('aggregate_modeled_nutrition_gain',.99)]:
                        fake=deepcopy(a['nadia']);fake['undergone_care_periods'][0][field]=value
                        self.assertEqual(actor_local_period_basis(w,fake,period)['qualified_personal_aggregate_receipt_refs'],[])
                    # Ordering of independently settled recipients is not identity.
                    # Target the exact own effect, then contrast the sibling's effect.
                    bad=deepcopy(w)
                    own_effect=next(q for q in bad['material_provisioning_periods']
                                    if q['id']==n['material_effects'][0]['ref'])
                    own_effect['consumed_food_units']=99
                    with self.assertRaisesRegex(ValueError,'LIVED_COURSE_EFFECT_SOURCE_MISMATCH'):
                        resolve_actor_period_course(bad,period,'nadia')
                    other=deepcopy(w)
                    sibling_effect=next(q for q in other['material_provisioning_periods']
                                        if q['id']==s['material_effects'][0]['ref'])
                    sibling_effect['consumed_food_units']=99
                    self.assertEqual(resolve_actor_period_course(other,period,'nadia'),n)
                    with self.assertRaisesRegex(ValueError,'LIVED_COURSE_EFFECT_SOURCE_MISMATCH'):
                        resolve_actor_period_course(other,period,'sibling')
                self.assertNotIn('caregiver_ref',str(basis))
                self.assertFalse(a['nadia']['forms'])
