"""Controlled component ports for the HA CIX/CXI mixed-source joins."""
import unittest
from unittest.mock import patch
from copy import deepcopy
from um_sorok_organism import historical_work_care as work
from um_sorok_organism import historical_new_direction as direction
from um_sorok_organism.types import digest


class MixedWorkAndMaterialSources(unittest.TestCase):
    def test_mixed_controllers_without_fabricated_claim(self):
        a={'id':'a'};w={'material_claims':[{'controller':'steward'}]}
        obs={'id':'blocked','opening':{'controller':'steward'}}
        b={'recurrent_work_care_courses':[{'work':{}},{'work':{'location':'shop','clock':4,'own_sign_ref':'blocked-sign'}}],
           'objective_settlements':{'settlements':[{'settlement_kind':'PAID','material_claim_ref':1},
             {'settlement_kind':'INSTITUTIONALLY_BLOCKED','obstruction_ref':'blocked','obstruction_digest':digest(obs)}]}}
        before=deepcopy((a,w,b))
        with patch.object(work,'_world_recurrent_work_care_receipt',return_value=b['objective_settlements']), \
             patch('um_sorok_organism.labor_dependency.qualified_work_obstruction',return_value=obs) as read:
            self.assertEqual(work._recurrent_world_controllers(w,a,b),{'steward'})
            read.assert_called_once_with(w,'a','shop',4,'blocked-sign')
            read.return_value=None
            self.assertIsNone(work._recurrent_world_controllers(w,a,b))
            read.return_value={**obs,'opening':{'controller':'other'}}
            self.assertIsNone(work._recurrent_world_controllers(w,a,b))
            read.return_value=obs
            cut=deepcopy(w);cut['material_claims'][0]['controller']='other'
            self.assertEqual(work._recurrent_world_controllers(cut,a,b),{'other','steward'})
        with patch.object(work,'_world_recurrent_work_care_receipt',return_value=None):
            self.assertIsNone(work._recurrent_world_controllers(w,a,b))
        self.assertEqual((a,w,b),before)

    def test_distinct_material_facility_and_inspection(self):
        a={'id':'a'};site='shop'
        tech={'id':'facility','basis':{'aggregate_practice_refs':['period']}}
        b={'location':site,'facility':{'facility_ref':'facility','facility_digest':digest(tech),
           'sources':[{'location':site,'sign_ref':'r1','clock':8},{'location':site,'sign_ref':'r2','clock':9}],
           'objects':['first','second']},'origin_inspection':{'location':site,'sign_ref':'i','clock':15},
           'world_material_object_ref':'third'}
        w={'public_history':[],'cues':[]}
        for sign,clock,obj,op,field in [('r1',8,'first','REPAIR','worked_material_object_ref'),
                  ('r2',9,'second','REPAIR','worked_material_object_ref'),('i',15,'third','INSPECT','inspected_material_object_ref')]:
            w['public_history'].append({'primary_occurrence_cue_ref':sign,'clock':clock,'actor':'a',
                                      'action':op,'status':'PERFORMED',field:obj})
            w['cues'].append({'id':sign,'clock':clock,'source_actor':'a','location':site,
                             'kind':'performed_'+op.lower(),'material_object_ref':obj})
        before=deepcopy((a,w,b))
        with patch.object(direction,'active_repair_technique',return_value=tech) as facility, \
             patch('um_sorok_organism.mediated_efficacy.settled_aggregate_practice_witness',return_value={'period_ref':'p'}) as period:
            self.assertTrue(direction._world_direction_material_standing(w,a,b))
            period.assert_called_once_with(w,a,'period')
            for i in range(3):
                for collection in ('public_history','cues'):
                    cut=deepcopy(w);cut[collection].pop(i)
                    self.assertFalse(direction._world_direction_material_standing(cut,a,b))
            cut=deepcopy(w);cut['public_history'][1]['worked_material_object_ref']='third'
            self.assertFalse(direction._world_direction_material_standing(cut,a,b))
            cut=deepcopy(w);cut['cues'][2]['source_actor']='other'
            self.assertFalse(direction._world_direction_material_standing(cut,a,b))
            cut=deepcopy(w);cut['public_history'].append(cut['public_history'][0])
            self.assertFalse(direction._world_direction_material_standing(cut,a,b))
            period.return_value=None
            self.assertFalse(direction._world_direction_material_standing(w,a,b))
            period.return_value={'period_ref':'p'};facility.return_value=None
            self.assertFalse(direction._world_direction_material_standing(w,a,b))
        self.assertEqual((a,w,b),before)
