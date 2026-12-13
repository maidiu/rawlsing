"""Detached M1 exact material-play possible-end consumer; no empirical claims."""
from copy import deepcopy
import unittest
from um_sorok_organism.prospective_horizon import (
    bind_ordinary_offer_trials, ordinary_material_play_trial_shape)
from um_sorok_organism.types import stable_id


class MaterialPlayTrialBinding(unittest.TestCase):
    def fixture(self, op='TURN_OBJECT'):
        base=stable_id('end_trial',{'actor':'a','clock':12,'possible_end':'end',
            'operation':op,'functional_bridge':None})
        trial={'trial_id':base,'actor':'a','as_of_clock':12,'possible_end_ref':'end',
            'operation':op,'source_material_object_ref':'tile',
            'same_object_world_continuity_not_actor_concept':True,
            'not_a_world_affordance_grant':True,'not_acquired_durable_motive':True}
        def option(ref, obj='tile', **extra):
            return {'actor':'a','as_of_clock':12,'operation':op,'project_id':None,
                'option_id':ref,'grounds_status':'ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION',
                'occasion_basis':'OWN_INSPECTED_PUBLIC_TERMS',
                'world_request':{'operation':op,'addressed_party_ref':None,
                    'material_object_ref':'window:'+ref},
                'occasion_terms':{'activity':op,'activity_object_ref':obj,
                    **({'activity_mark_form':'circle'} if op=='MARK_OBJECT' else {})},**extra}
        return {'action':op,'possible_end_trials':[trial],
            'practical_alternatives':[option('one'),option('two'),option('alien','board')]}

    def test_exact_same_object_plural_options_not_generic_action(self):
        for op in ('TURN_OBJECT','MARK_OBJECT','ERASE_OBJECT_MARK'):
            with self.subTest(op=op):
                packet=self.fixture(op);before=deepcopy(packet['practical_alternatives'])
                base=packet['possible_end_trials'][0]['trial_id']
                bind_ordinary_offer_trials(packet)
                rows=packet['possible_end_trials']
                self.assertEqual([t['selected_occasion_option_ref'] for t in rows],['one','two'])
                self.assertEqual(len({t['trial_id'] for t in rows}),2)
                for t in rows:
                    self.assertTrue(ordinary_material_play_trial_shape(t))
                    self.assertEqual(t['source_material_object_ref'],'tile')
                    self.assertTrue(t['not_a_world_affordance_grant'])
                    self.assertEqual(t['trial_id'],stable_id('end_trial_ordinary_material_play',
                        {'trial':base,'option':t['selected_occasion_option_ref'],
                         'request':t['selected_occasion_world_request'],
                         'terms':t['selected_occasion_terms']}))
                self.assertEqual(packet['practical_alternatives'],before)

    def test_no_ticket_without_independent_qualified_current_option(self):
        for field,value in (
            ('actor','b'),('as_of_clock',11),('project_id','some-project'),
            ('occasion_basis','VISIBLE_PUBLIC_NOTICE_NOT_YET_READ'),
            ('grounds_status','PRESENT_MATERIAL_OBJECT_NOT_ASSUMED_MOTIVE')):
            with self.subTest(field=field):
                packet=self.fixture();q=packet['practical_alternatives'][0];q[field]=value
                packet['practical_alternatives']=[q];bind_ordinary_offer_trials(packet)
                self.assertEqual(packet['possible_end_trials'],[])
        packet=self.fixture();packet['possible_end_trials'][0]['source_material_object_ref']=None
        bind_ordinary_offer_trials(packet);self.assertEqual(packet['possible_end_trials'],[])

    def test_forged_binding_and_cross_object_are_not_qualified(self):
        packet=self.fixture('MARK_OBJECT')
        self.assertFalse(ordinary_material_play_trial_shape(packet['possible_end_trials'][0]))
        bind_ordinary_offer_trials(packet)
        for path,value in (
            (('operation',),['MARK_OBJECT']),
            (('selected_occasion_terms','activity_object_ref'),'different'),
            (('selected_occasion_world_request','addressed_party_ref'),'b'),
            (('same_object_world_continuity_not_actor_concept',),False),
            (('functional_bridge_ref',),'unqualified-cross-object'),
            (('selected_offer_option_ref',),'unrelated-food-offer')):
            t=deepcopy(packet['possible_end_trials'][0]);q=t
            for part in path[:-1]:q=q[part]
            q[path[-1]]=value
            self.assertFalse(ordinary_material_play_trial_shape(t),path)
