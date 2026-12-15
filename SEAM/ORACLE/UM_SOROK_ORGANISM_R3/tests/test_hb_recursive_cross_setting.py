"""A recursive symbolic power as an ingredient across actual settings.

Requires proposed test_hb_recursive_efficacy.py (same LXXX baseline).
No scope transfer, new engine, or assumed autonomous meaning construction.
"""
from copy import deepcopy
import unittest
import test_m1_ruh_repeated_mediation as baseline
from test_hb_recursive_efficacy import EfficacyContinuation
from um_sorok_organism.historical_formation import (
    historical_form_standing, project_free_formation_source_rows,
)
from um_sorok_organism.development import InvalidDevelopment


class CrossSettingContinuation(EfficacyContinuation):
    def __init__(self, case, cross_mode):
        super().__init__(case, 'omit' if cross_mode == 'omit' else 'elect')
        self.cross_mode = cross_mode
        self.cross_result = None
        self.source_use = None

    def propose(self, task, p, phase):
        if self.stage not in ('relocate', 'local_receive', 'local_probe'):
            return super().propose(task, p, phase)
        if task == 'actor_attempt':
            if self.stage == 'relocate':
                return {'task': task, 'action': 'WAIT'}
            if self.stage == 'local_receive':
                return {'task': task, 'action': 'ORIENT'}
            choices = [(o, q) for o in p['practical_options']
                       for q in o.get('historical_form_exercise_choices', [])
                       if o['operation'] == 'ORIENT'
                       and q['source_form_ref'] == 'workshop-attention']
            if not choices:
                return {'task': task, 'action': 'WAIT'}
            self.case.assertEqual(len(choices), 1)
            o, q = choices[0]
            return {'task': task, 'practical_option_id': o['option_id'],
                    'historical_form_exercise_ref': q['id']}
        if task != 'development':
            return None
        if self.stage != 'local_receive':
            return {'task': task, 'candidates': []}
        e = p['experience']
        offers = [q for q in p.get('historically_exercised_formation_sources', [])
                  if q['source_form_ref'] == 'symbolic-rest-two'
                  and q.get('actual_use_kind') == 'EXPLICIT_PROJECT_FREE_FORM_EXERCISE'
                  and q.get('source_location') == 'home'
                  and q.get('receiving_location') == 'workshop']
        self.case.assertEqual(len(offers), int(self.cross_mode != 'omit'))
        if not offers or self.cross_mode == 'decline':
            return {'task': task, 'candidates': []}
        q = offers[0]
        self.case.assertEqual(q['exercised_operation'], 'REST')
        self.case.assertTrue(q['requires_independently_exercised_receiving_means'])
        self.case.assertEqual(q['historical_ingredient']['semantic_substance_at_exercise']['content'],
                              'Rest belongs within ordinary sustenance.')
        sign = next(c for c in e['perceived_cues'] if c['kind'] == 'performed_orient'
                    and c.get('source_actor') == 'a')
        use = q['historical_ingredient']['exercise_use_ref']
        self.source_use = use
        candidate = {'kind': 'ADD_FORM',
                     'form': {'id': 'workshop-attention', 'kind': 'TENSION',
                              'content': 'There can be room to attend even in the workshop.',
                              'cues': [sign['kind']], 'enables': ['ORIENT'],
                              'scope': {'locations': ['workshop']},
                              'tendencies': [{'action': 'ORIENT', 'polarity': 'APPROACH'}]},
                     'formation_basis': {'experience_ref': e['ref'], 'cue_refs': [sign['id']],
                                         'prior_episode_refs': [q['prior_episode_ref']],
                                         'source_form_refs': ['symbolic-rest-two'],
                                         'exercised_form_source_refs': ['symbolic-rest-two'],
                                         'exercised_formation_use_refs': [use],
                                         'retain_current_receipt_witness': True}}
        if self.cross_mode == 'forge_means':
            candidate['form']['enables'].append('REST')
        return {'task': task, 'candidates': [candidate]}

    def run(self, r, phase):
        super().run(r, phase)
        self.stage = 'relocate'
        # The already-owned actual relocation is externally requested;
        # it is not evidence of actor-local authorship of the move.
        self.case.assertEqual(r.step('a', requested_action='MOVE',
                                     object_ref='workshop')['status'], 'PERFORMED')
        a = r.ledger.actor('a')[1]
        self.case.assertTrue(historical_form_standing(a, a['forms']['symbolic-rest-two']))
        self.case.assertNotIn('symbolic-rest-two', {x['id'] for x in r.situated('a')['recruited']})
        self.stage = 'local_receive'
        if self.cross_mode == 'forge_means':
            before = (r.ledger.world(), r.ledger.actors(), r.ledger.events())
            with self.case.assertRaises(InvalidDevelopment):
                r.step('a')
            self.case.assertEqual(before, (r.ledger.world(), r.ledger.actors(), r.ledger.events()))
            self.cross_result = 'refused'
            return
        q = r.step('a')
        self.case.assertEqual((q['attempt'], q['status']), ('ORIENT', 'PERFORMED'))
        a = r.ledger.actor('a')[1]
        admitted = self.cross_mode == 'admit'
        self.case.assertEqual('workshop-attention' in a['forms'], admitted)
        if admitted:
            f = a['forms']['workshop-attention'];b = f['historical_formation']
            self.case.assertTrue(historical_form_standing(a, f))
            use, = b['exercised_formation_uses']
            self.case.assertEqual((use['id'], use['location'], use['operation']),
                                  (self.source_use, 'home', 'REST'))
            rec = b['cross_setting_exercised_formation_receipt']
            self.case.assertEqual((rec['location'], rec['operation']), ('workshop', 'ORIENT'))
            self.case.assertEqual(f['enables'], ['ORIENT'])
            self.case.assertEqual(f['scope'], {'locations': ['workshop']})
            cut = deepcopy(a)
            next(p for p in cut['evidence_paths'] if p['event'] == use['event_ref']).pop(
                'pre_world_operative_policy_witness_analytic_only')
            self.case.assertFalse(historical_form_standing(cut, cut['forms'][f['id']]))
            self.case.assertTrue(historical_form_standing(cut, cut['forms']['symbolic-rest-two']))
            self.case.assertTrue(historical_form_standing(a, f))
        self.stage = 'local_probe'
        q = r.step('a')
        self.case.assertEqual((q['attempt'], q['status']),
                              ('ORIENT' if admitted else 'WAIT', 'PERFORMED'))
        a = r.ledger.actor('a')[1];clock = r.ledger.world()[1]['clock']
        if admitted:
            rows = project_free_formation_source_rows(a, a['forms']['workshop-attention'], 'workshop', clock+1)
            self.case.assertEqual(len(rows), 1)
        self.case.assertTrue(r.verify()['valid'])
        self.cross_result = 'admitted' if admitted else 'not_formed'


class RecursiveCrossSetting(unittest.TestCase):
    def test_old_power_is_local_history_not_portable_means(self):
        for mode in ('admit', 'decline', 'omit', 'forge_means'):
            with self.subTest(mode=mode):
                c = CrossSettingContinuation(self, mode)
                baseline.RepeatedConfiguration().arm('APPROACH', 'admit',
                    symbolic_mode='admit', participation_mode='admit', continuation=c)
                self.assertEqual(c.cross_result, {'admit': 'admitted', 'forge_means': 'refused'}.get(mode, 'not_formed'))


if __name__ == '__main__':
    unittest.main()
