"""Exact ordinary vocal ancestry; controlled world settlement, no fabricated life."""
from copy import deepcopy
from unittest.mock import patch
import unittest
from test_ha_xcix_preproject_world_projection import fixture
from um_sorok_organism.social_vocal_development import (
    _ordinary_turn_source, _vocal_practice_view, open_vocal_turn_standing)


def two_sources():
    a=fixture()
    first=a['practice_exposures'][0]
    first.update(grade='SOURCEFREE_CONDITIONED_AGGREGATE_PRACTICE',
                 end_clock=2,modeled_practice_hours=3)
    later={**first,'id':'later','end_clock':4}
    a['practice_exposures'].append(later)
    turn={'actor':'nadia','clock':3,'ordinary_location':'home',
          'ordinary_preproject_vocal_basis_ref':'period',
          'originating_own_vocal_event_ref':'event',
          'source_route':'ORDINARY_ACTOR_ADDRESSED_RESPONSIVE_LIFE'}
    return a,turn


class OrdinaryVocalSource(unittest.TestCase):
    def test_exact_historical_source_survives_later_practice(self):
        a,t=two_sources();before=deepcopy(a)
        self.assertEqual(_ordinary_turn_source(a,t)['id'],'period')
        self.assertTrue(open_vocal_turn_standing(a,t))
        with patch('um_sorok_organism.mediated_efficacy.settled_aggregate_practice_witness',return_value={'period_ref':'p'}):
            v=_vocal_practice_view(a,{})
            self.assertTrue(open_vocal_turn_standing(v,t))
            self.assertTrue(open_vocal_turn_standing(v,{**t,'clock':5}))
        self.assertEqual(a,before)

    def test_later_valid_dose_cannot_replace_lost_earlier_source(self):
        a,t=two_sources();before=deepcopy(a)
        with patch('um_sorok_organism.mediated_efficacy.settled_aggregate_practice_witness',side_effect=lambda w,x,r: {'period_ref':'p'} if r=='later' else None):
            v=_vocal_practice_view(a,{})
            self.assertIn('later',[q['id'] for q in v['practice_exposures']])
            self.assertFalse(open_vocal_turn_standing(v,t))
            self.assertFalse(open_vocal_turn_standing(v,{**t,'clock':5}))
            self.assertTrue(open_vocal_turn_standing(v,{**t,'clock':5,'ordinary_preproject_vocal_basis_ref':'later'}))
        self.assertEqual(a,before)
        self.assertTrue(open_vocal_turn_standing(a,t))

    def test_local_cuts_and_legacy_route(self):
        a,t=two_sources()
        for k,v in [('actor','other'),('clock',2),('ordinary_location','away'),
                    ('originating_own_vocal_event_ref','forged'),('ordinary_preproject_vocal_basis_ref','missing'),
                    ('source_route','UNQUALIFIED')]:
            self.assertFalse(open_vocal_turn_standing(a,{**t,k:v}),k)
        q=deepcopy(a);q['practice_exposures'].append(deepcopy(q['practice_exposures'][0]))
        self.assertFalse(open_vocal_turn_standing(q,t))
        self.assertTrue(open_vocal_turn_standing(a,{'prior_public_object_speech_ref':'old'}))


if __name__=='__main__':unittest.main()
