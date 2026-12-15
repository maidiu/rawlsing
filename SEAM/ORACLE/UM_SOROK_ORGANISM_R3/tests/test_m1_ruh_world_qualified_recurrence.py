"""Boundary contrast: all three recurrent issuers consume the same qualified view.

Mock only the boundary readers here, not evidence of historical standing.
Native H13 and RŪḤ fixtures separately exercise actual history and world cuts.
"""
import unittest
from unittest.mock import patch
from um_sorok_organism.slow_recurrence import world_qualified_recurrent_offers

class WorldQualifiedRecurrenceBoundary(unittest.TestCase):
    def test_same_ephemeral_view_for_all_three_entrances(self):
        actor={'id':'a','forms':{'f':{'historical_formation':{'recurrent_configuration_basis':{}}},
                                  'g':{'historical_formation':{'symbolic_recognition_basis':{}}}},
               'evidence_paths':[{'event':'ev','situated_coactivation_analytic_only':{}}]}
        view={**actor,'qualified_recurrent_work_care_refs':[]}
        performed={'actor':'a','status':'PERFORMED','participated':True,'ref':'ex'}
        observed={'actor':'a','status':'OBSERVED','own_action':None,'ref':'ex'}
        world={'marker':'world'}
        with patch('um_sorok_organism.historical_formation.world_qualified_formation_view',return_value=view) as qualify, \
             patch('um_sorok_organism.slow_recurrence.situated_recurrence_context',return_value=[{'actual':'context'}]) as recur, \
             patch('um_sorok_organism.slow_recurrence.recurrent_formation_sources',return_value=[{'id':'f'}]) as form, \
             patch('um_sorok_organism.slow_recurrence.possible_symbolic_recognitions',return_value=[{'id':'r'}]) as recognize, \
             patch('um_sorok_organism.slow_recurrence.possible_symbolic_participations',return_value=[{'id':'p'}]) as participate:
            result=world_qualified_recurrent_offers(world,actor,performed,'ev')
            self.assertEqual(result,([{'actual':'context'}],[{'id':'f'}],[],[{'id':'p'}]))
            qualify.assert_called_once_with(world,actor)
            recur.assert_called_once_with(view,performed,'ev')
            form.assert_called_once_with(view,'ev','ex',hypotheses=[{'actual':'context'}])
            participate.assert_called_once_with(view,performed,'ev')
            recognize.assert_not_called()
            self.assertEqual(world_qualified_recurrent_offers(world,actor,observed,'ev'),([],[],[{'id':'r'}],[]))
            recognize.assert_called_once_with(view,observed,'ev')
            self.assertEqual(qualify.call_count,2)
            self.assertEqual(world_qualified_recurrent_offers(world,actor,{'actor':'other'},'ev'),([],[],[],[]))
            self.assertEqual(qualify.call_count,2)
            self.assertNotIn('qualified_recurrent_work_care_refs',actor)

if __name__=='__main__':unittest.main()
