"""Controlled carrier boundary, no fabricated native-life accreditation."""
import unittest
from copy import deepcopy
from modern_generation_port_r28 import current_historical_form_exercises, symbolic_participation_candidate
from um_sorok_organism.types import stable_id
from test_m1_material_orientation_exercise import MaterialOrientationExercise as _Fixture


class MaterialCarrier(unittest.TestCase):
    def packet(self):
        f = _Fixture()
        f.setUp()
        choice = f.nominate()
        p = {'actor': f.actor, 'accessible': {'actor': f.aid, 'world_clock': f.clock, 'location': 'home'},
             'situated': f.situated, 'options': f.options, 'practical_options': [f.alt]}
        return f, p, choice

    def test_exact_material_choice(self):
        f, p, choice = self.packet()
        self.assertEqual(current_historical_form_exercises(p, f.aid, [f.alt], f.fid), [(f.alt, choice)])
        for cut in ('foreign', 'cue', 'nested', 'duplicate', 'stale'):
            bad = deepcopy(p)
            if cut == 'foreign':
                bad['requesting_actor'] = 'other'
            elif cut == 'cue':
                bad['situated']['accessible_cues'] = []
            elif cut == 'nested':
                bad['options'][0]['practical_alternatives'] = []
            elif cut == 'duplicate':
                bad['practical_options'].append(deepcopy(f.alt))
            else:
                bad['accessible']['world_clock'] += 1
            self.assertEqual(current_historical_form_exercises(bad, f.aid, [f.alt], f.fid), [], cut)

    def participation(self):
        aid = 'nadia'
        q = {'actor': aid, 'event_ref': 'rest-event', 'experience_ref': 'rest-experience', 'clock': 9,
             'location': 'home', 'receiving_operation': 'REST', 'current_sign_refs': ['own-rest'],
             'source_episode_ref': 'explore-episode', 'target_ref': 'explore', 'mediator_ref': 'rhythm',
             'not_transferred_skill_assent_or_sole_cause': True}
        q['id'] = stable_id('symbolic_participation_source', q)
        p = {'actor': {'id': aid}, 'actor_forms': {k: {'id': k, 'actor': aid} for k in ('explore', 'rhythm')},
             'experience': {'actor': aid, 'ref': q['experience_ref'], 'clock': 9, 'location': 'home',
                            'own_action': 'REST', 'status': 'PERFORMED', 'participated': True,
                            'own_practical_selection': {'status': 'ACTOR_POLICY_PRACTICAL_ATTEMPT'},
                            'perceived_cues': [{'id': 'own-rest', 'source_actor': aid, 'kind': 'performed_rest'}]},
             'evidence_path': {'event': q['event_ref'], 'experience_ref': q['experience_ref'],
                               'received_cue_refs': ['own-rest']},
             'historically_possible_symbolic_participations': [q]}
        v = {'form': {'id': 'further', 'content': 'Rest has a different significance.', 'access': 'tacit'},
             'polarities': ['APPROACH', 'WITHHOLD']}
        return q, p, v

    def test_lowered_meaning_conserves_native_source_and_opposition(self):
        q, p, v = self.participation()
        c = symbolic_participation_candidate(q, v, p)
        self.assertIsNotNone(c)
        self.assertEqual(c['form']['enables'], ['REST'])
        self.assertEqual(c['form']['tendencies'], [{'action': 'REST', 'polarity': x} for x in v['polarities']])
        self.assertEqual(c['formation_basis']['prior_episode_refs'], ['explore-episode'])
        self.assertEqual(c['formation_basis']['source_form_refs'], ['rhythm', 'explore'])
        self.assertEqual(c['formation_basis']['symbolic_participation_basis_ref'], q['id'])

    def test_no_stale_or_unreceived_offer(self):
        q, p, v = self.participation()
        for cut in ('offer', 'own-sign', 'selection', 'source', 'duplicate', 'episode'):
            bad = deepcopy(p)
            if cut == 'offer':
                bad['historically_possible_symbolic_participations'] = []
            elif cut == 'own-sign':
                bad['experience']['perceived_cues'][0]['source_actor'] = 'other'
            elif cut == 'selection':
                bad['experience']['own_practical_selection']['status'] = 'RESEARCH_REQUESTED'
            elif cut == 'source':
                bad['actor_forms']['rhythm']['actor'] = 'other'
            elif cut == 'duplicate':
                bad['historically_possible_symbolic_participations'].append(deepcopy(q))
            else:
                bad['experience']['ref'] = 'different'
            self.assertIsNone(symbolic_participation_candidate(q, v, bad), cut)
        forged = deepcopy(q)
        forged['source_episode_ref'] = 'invented'
        self.assertIsNone(symbolic_participation_candidate(forged, v, p))
        self.assertIsNone(symbolic_participation_candidate(q, {**v, 'cue_terms': ['invented']}, p))
