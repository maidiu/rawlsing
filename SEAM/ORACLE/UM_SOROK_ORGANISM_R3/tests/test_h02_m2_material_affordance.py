"""Particular actual artifact opens/closes a cultural practice opportunity."""
import tempfile
import unittest
from pathlib import Path
from um_sorok_organism.types import adult,newborn,blank_world,stable_id
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.material_conjunction import (
    admit_authored_structural_history,evaluate_material_conjunction,next_material_gate_discontinuity)
from um_sorok_organism.constitution import actor_access


class MaterialAffordance(unittest.TestCase):
    def arm(self,path,repair):
        def model(task,packet):
            if task=='development':return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                actions={x['action'] for x in packet['options']}
                return {'task':task,'action':'PRACTICE' if packet['actor']['id']=='nadia' and 'PRACTICE' in actions else 'REST'}
            raise AssertionError(task)
        svc=ValidatingSemanticService(CallbackLLMProvider(model))
        rt=ConstitutiveRuntime(str(path),semantic=svc)
        try:
            w=blank_world();a=[adult('father','Father'),adult('mother','Mother'),newborn('nadia','Nadia'),adult('other','Other')]
            a[2]['projects']=[{'id':'practice','object':'ordinary cultural practice','means':['PRACTICE'],'status':'active','priority':.4,'cue_terms':['home']}]
            a[3]['body']['sensor']=.01
            ref=stable_id('material_artifact',{'actor':'father','world':w['id'],'clock':1,'count':0})
            spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':'fixture:particular-practice-equipment',
                'positions':[],'rules':[{'id':'equipment','operation':'PRACTICE','location':'home',
                    'source_ref':'fixture:particular-practice-equipment','effective_from':0,'effective_until':None,
                    'all_of':[{'kind':'MATERIAL_OBJECT_CONDITION','object_ref':ref,'minimum_condition':.75}]}]}
            admit_authored_structural_history(w,{p['id'] for p in a},spec)
            rt.ledger.initialize(w,a,source_seals=[('authored_structural_history','FICTIONAL_WORLD_CONDITIONING',spec)])
            def world():return rt.ledger.world()[1]
            def gate():return evaluate_material_conjunction(world(),'nadia','home','PRACTICE')['decision']
            self.assertEqual(gate(),'UNRESOLVED')
            self.assertEqual(rt.step('father',requested_action='MAKE_OBJECT')['status'],'PERFORMED')
            self.assertEqual(world()['material_objects'][ref]['condition'],.56)
            self.assertEqual(gate(),'BLOCKED')
            self.assertEqual(rt.step('nadia',requested_action='PRACTICE')['status'],'BLOCKED')
            if repair:
                self.assertEqual(rt.step('mother',requested_action='REPAIR',object_ref=ref)['status'],'PERFORMED')
                self.assertEqual(gate(),'PERMITTED_BY_ALL_RULES')
                cue=world()['cues'][-1]
                self.assertEqual(cue['material_object_ref'],ref)
                self.assertTrue(cue['actual_visible_repair_demonstration'])
                self.assertEqual((cue['material_appearance_before'],cue['material_appearance_after']),('visibly_worn','apparently_repaired'))
                actors=rt.ledger.actors()
                self.assertIn(cue['id'],actor_access(actors['nadia'],world()).access_receipts)
                self.assertNotIn(cue['id'],actor_access(actors['other'],world()).access_receipts)
                self.assertEqual(world()['material_objects'][ref]['owner'],'father')
            else:
                self.assertEqual(rt.step('mother',requested_action='REST')['status'],'PERFORMED')
            result=rt.step('nadia')
            self.assertEqual(result['attempt'],'PRACTICE')
            self.assertEqual(result['status'],'PERFORMED' if repair else 'BLOCKED')
            if repair:
                clock=world()['clock'];boundary=next_material_gate_discontinuity(world(),rt.ledger.actors(),200)
                self.assertEqual(boundary['at'],clock+101)
                source=rt.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'home','start_clock':clock,'end_clock':clock+102,'max_hours_per_active_day':1,'description':'condition-bound fictional practice'})
                p={'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'home','source_ref':source['source_ref'],'hours_per_active_day':1,'provisional_exposure_fraction':.1,'operation':'PRACTICE','mode':'SOLO_COMPONENT_PRACTICE'}
                before=world();count=rt.verify()['events']
                with self.assertRaisesRegex(ValueError,'HISTORICAL_TIME_SPLIT_AT_STRUCTURAL_GATE'):
                    rt.background(102,[p])
                self.assertEqual(world(),before);self.assertEqual(rt.verify()['events'],count)
                rt.background(101,[p]);self.assertEqual(gate(),'BLOCKED')
                self.assertEqual(world()['material_objects'][ref]['condition'],.7495)
            saved=world();self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
        cold=ConstitutiveRuntime(str(path),semantic=svc)
        try:
            self.assertEqual(cold.ledger.world()[1],saved)
            self.assertEqual(cold.step('nadia')['status'],'BLOCKED')
            self.assertTrue(cold.verify()['valid'])
        finally:cold.close()

    def test_repair_opens_and_wear_closes_practice(self):
        with tempfile.TemporaryDirectory() as d:
            self.arm(Path(d)/'repair.db',True)
            self.arm(Path(d)/'null.db',False)


if __name__=='__main__':unittest.main()
