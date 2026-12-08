"""H125 source-level birth care premise, no inferred biological rights."""
import unittest
from copy import deepcopy
from um_sorok_organism.types import blank_world,adult
from um_sorok_organism.historical_parent_bridge import (qualify_birth_care_model,qualify_family_pathways,
    BIRTH_CARE_MODEL_POLICY)
from tests.test_existing_family_continuity_r62 import pathway

class PostnatalCareSource(unittest.TestCase):
    def test_explicit_independent_adult_roster_and_adoption_guard(self):
        w=blank_world();actors={a:adult(a,a.title()) for a in ('mother','father','aunt')}
        w['positions']={a:x['location'] for a,x in actors.items()}
        model={'policy':BIRTH_CARE_MODEL_POLICY,'source_ref':'explicit fictional care grant',
            'caregivers':['aunt'],'duration_clock_units':30,'max_age_days':100}
        p=pathway();p['postnatal_care_authority']=model
        self.assertEqual(qualify_birth_care_model(w,actors,'nadia',model),model)
        with self.assertRaisesRegex(ValueError,'FAMILY_BIRTH_CARE_CONSUMER_NOT_ADOPTED'):
            qualify_family_pathways(w,actors['mother'],[p],actors)
        sealed=qualify_family_pathways(w,actors['mother'],[p],actors,allow_birth_care_authority=True)
        self.assertEqual(sealed['candidates'][0]['postnatal_care_authority'],model)
        for mode in ('missing','duplicate','child','bad_duration','existing'):
            bad=deepcopy(model);world=deepcopy(w);people=deepcopy(actors)
            if mode=='missing':bad['caregivers']=['nonexistent']
            if mode=='duplicate':bad['caregivers']=['aunt','aunt']
            if mode=='child':people['aunt']['role']='child'
            if mode=='bad_duration':bad['duration_clock_units']=True
            if mode=='existing':world['dependent_mobility_authorities']={'nadia':{'id':'already'}}
            with self.assertRaises(ValueError):qualify_birth_care_model(world,people,'nadia',bad)
