"""C81 actual care formation retains its original genesis and world standing."""
import unittest
from copy import deepcopy
from tests import test_ag104r_care_formation as native
from um_sorok_organism.constitution import materialize
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.ordinary_life import projected_regulation_orientations, require_regulation_admission_sources


class CareDescendantGate(unittest.TestCase):
    def test_actual_form_cannot_launder_withdrawn_material_source(self):
        state=native.CareFormation().arm(True,True)
        actor=state['actors']['nadia'];world=state['world'];form=actor['forms']['supported_play']
        orientation,=actor['co_regulation_orientations']
        self.assertTrue(historical_form_standing(actor,form))
        self.assertTrue(historical_form_standing(materialize(actor,world),form))
        for kind in ('ADD_FORM','DIFFERENTIATE'):
            candidate={'kind':kind,'formation_basis':{'source_form_refs':[form['id']]}}
            require_regulation_admission_sources(world,actor,[candidate])
            for key in ('historical_periods','historical_time_allocations','reproductive_labor_periods'):
                cut=deepcopy(world);cut[key]=[]
                self.assertFalse(historical_form_standing(materialize(actor,cut),form),key)
                with self.assertRaisesRegex(ValueError,'LIVED_CARE_DESCENDANT_UNQUALIFIED_WORLD_SOURCE'):
                    require_regulation_admission_sources(cut,actor,[candidate])
        changed=deepcopy(actor)
        changed['evidence_paths']=[p for p in changed['evidence_paths'] if p.get('event')!=orientation['origin_event']]
        self.assertEqual(projected_regulation_orientations(world,changed),[])
        self.assertFalse(historical_form_standing(materialize(changed,world),form))
        self.assertEqual(changed['co_regulation_orientations'],actor['co_regulation_orientations'])
        self.assertEqual(changed['forms'],actor['forms'])
