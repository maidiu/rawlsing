"""Carry authored reference only on actual selected object-bound speech."""
import unittest
from modern_generation_port_r28 import ConditionalPolicy,policy_check

class MaterialReferenceBridge(unittest.TestCase):
    def test_reference_component_is_optional_and_scoped_to_actual_selected_object(self):
        for value in (True,False):
            policy={'expression':{'speech':'This piece is interesting.','material_reference_realized':value}}
            policy_check(policy)
            p=ConditionalPolicy({'a':policy})
            packet={'actor_id':'a','expression_phase':'LEXICAL_REALIZATION_BEFORE_EXPERIENCE',
                    'actor_accessible':{'selected_present_material_object':{'material_object_ref':'piece'}}}
            self.assertIs(p.propose('expression',packet)['material_reference_realized'],value)
            packet['actor_accessible']={}
            self.assertNotIn('material_reference_realized',p.propose('expression',packet))
        for invalid in ({'speech':'word','material_reference_realized':1},{'material_reference_realized':True}):
            with self.assertRaises(ValueError):policy_check({'expression':invalid})

if __name__=='__main__':unittest.main()
