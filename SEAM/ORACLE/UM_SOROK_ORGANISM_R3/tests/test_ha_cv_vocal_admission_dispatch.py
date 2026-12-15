"""Actual admission dispatch must carry the same world into staged owners."""
from copy import deepcopy
from unittest.mock import patch
import unittest
from um_sorok_organism import development as d


class VocalAdmissionWorldDispatch(unittest.TestCase):
    def test_world_is_forwarded_and_actor_commit_is_atomic(self):
        actor={'id':'a'}
        experience={'actor':'a','ref':'x','participated':True}
        world={'public_history':[]}
        for kind,owner in (
                ('ACQUIRE_SOCIAL_VOCAL_COORDINATION','admit_vocal_coordination'),
                ('ACQUIRE_GENETIC_POSSIBLE_END','admit_contrast_end')):
            before=deepcopy(actor)
            def accept(stage, exp, event, candidate, *, world=None):
                self.assertIs(world, expected_world)
                self.assertIsNot(stage,actor)
                self.assertEqual(exp,experience)
                stage['accepted']=kind
                return {'kind':kind}
            expected_world=world
            with patch.object(d,owner,accept):
                result=d.admit(actor,experience,'e',[{'kind':kind}],vocal_world=world)
            self.assertEqual(result,[{'kind':kind}])
            self.assertEqual(actor['accepted'],kind)
            actor.clear();actor.update(before)
            expected_world=None
            with patch.object(d,owner,accept):
                d.admit(actor,experience,'e',[{'kind':kind}])
            self.assertEqual(actor['accepted'],kind)
            actor.clear();actor.update(before)
            def reject(stage, exp, event, candidate, *, world=None):
                self.assertIs(world, expected_world)
                stage['leak']=True
                raise ValueError('source rejected')
            expected_world=world
            with patch.object(d,owner,reject), self.assertRaises(d.InvalidDevelopment):
                d.admit(actor,experience,'e',[{'kind':kind}],vocal_world=world)
            self.assertEqual(actor,before)


if __name__=='__main__':unittest.main()
