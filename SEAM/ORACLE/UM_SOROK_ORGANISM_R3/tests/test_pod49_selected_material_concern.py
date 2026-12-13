"""POD49R: selecting one concern does not collapse the contradictory field."""
import copy
import unittest
from unittest.mock import patch
from um_sorok_organism.material_investments import (freeze_open_material_exercise,
    material_exercise_choices, annotate_material_alternatives)
from um_sorok_organism.types import digest,stable_id

class SelectedMaterialConcern(unittest.TestCase):
    def setUp(self):
        self.rows=[{'id':'care','actor':'a','status':'ACTIVE','orientation':'SUSTAIN',
                    'material_object_ref':'o','open_material_basis':{'location':'home','later_inspection':{'clock':3}}},
                   {'id':'withdraw','actor':'a','status':'ACTIVE','orientation':'WITHHOLD',
                    'material_object_ref':'o','open_material_basis':{'location':'home','later_inspection':{'clock':3}}}]
        self.actor={'id':'a','material_investments':self.rows}
        self.alt={'option_id':'repair','operation':'REPAIR','project_id':None,
                  'grounds_status':'PRESENT_MATERIAL_OBJECT_NOT_ASSUMED_MOTIVE',
                  'world_request':{'material_object_ref':'o'},
                  'source_investment_refs':['care','withdraw'],'acquired_object_orientations':['SUSTAIN','WITHHOLD']}
    def offer(self):
        self.alt['material_exercise_choices']=material_exercise_choices(self.rows,self.alt,'home',6)
    def test_exact_selected_concern_does_not_modify_opposed_concern(self):
        self.offer();self.assertEqual([x['investment_ref'] for x in self.alt['material_exercise_choices']],['care'])
        before=copy.deepcopy(self.actor)
        with patch('um_sorok_organism.material_investments.material_investment_standing',return_value=True):
            self.assertIsNone(freeze_open_material_exercise(self.actor,self.alt,'home',6))
            b=freeze_open_material_exercise(self.actor,self.alt,'home',6,selected_investment_ref='care')
            self.assertEqual(b['investment_ref'],'care');self.assertEqual(b['explicit_selected_investment_ref'],'care')
            self.assertEqual(b['investment_digest'],digest(self.rows[0]))
            self.assertEqual(b['id'],stable_id('selected_open_material_exercise',{k:v for k,v in b.items() if k!='id'}))
            self.assertIsNone(freeze_open_material_exercise(self.actor,self.alt,'home',6,selected_investment_ref='withdraw'))
            self.assertIsNone(freeze_open_material_exercise(self.actor,self.alt,'home',6,selected_investment_ref='unknown'))
        self.assertEqual(self.actor,before)
    def test_no_forged_offer_or_historical_standing(self):
        self.offer()
        with patch('um_sorok_organism.material_investments.material_investment_standing',return_value=False):
            self.assertIsNone(freeze_open_material_exercise(self.actor,self.alt,'home',6,selected_investment_ref='care'))
        with patch('um_sorok_organism.material_investments.material_investment_standing',return_value=True):
            cut=copy.deepcopy(self.alt);cut.pop('material_exercise_choices')
            self.assertIsNone(freeze_open_material_exercise(self.actor,cut,'home',6,selected_investment_ref='care'))
            cut=copy.deepcopy(self.alt);cut['material_exercise_choices'][0]['investment_digest']='forged'
            self.assertIsNone(freeze_open_material_exercise(self.actor,cut,'home',6,selected_investment_ref='care'))
            self.assertIsNone(freeze_open_material_exercise(self.actor,self.alt,'elsewhere',6,selected_investment_ref='care'))
    def test_legacy_single_concern_receipt_preserved(self):
        self.alt.update(source_investment_refs=['care'],acquired_object_orientations=['SUSTAIN'])
        with patch('um_sorok_organism.material_investments.material_investment_standing',return_value=True):
            b=freeze_open_material_exercise(self.actor,self.alt,'home',6)
            self.assertEqual(b['investment_ref'],'care')
            self.assertNotIn('explicit_selected_investment_ref',b)
            self.assertNotIn('operation',b)
    def test_opposed_inspection_offers_withhold_not_sustain(self):
        self.alt['operation']='INSPECT'
        self.offer()
        self.assertEqual([x['investment_ref'] for x in self.alt['material_exercise_choices']],['withdraw'])


class JoinedMaterialConcernWire(unittest.TestCase):
    def test_full_native_and_indexed_mixing(self):
        from um_sorok_organism.inference_handoffs import expand_actor_attempt_selection
        p={'practical_options':[{'option_id':'issued','operation':'REPAIR'}]}
        native={'task':'actor_attempt','action':'REPAIR','practical_option_id':'issued',
                'material_exercise_investment_ref':'own-concern'}
        self.assertEqual(expand_actor_attempt_selection(p,native),native)
        with self.assertRaisesRegex(ValueError,'ACTOR_INDEX_MIXED_NATIVE_SELECTION'):
            expand_actor_attempt_selection(p,{'task':'actor_attempt','selection':{'roster':'practical_options','index':0},
                                             'material_exercise_investment_ref':'own-concern'})
