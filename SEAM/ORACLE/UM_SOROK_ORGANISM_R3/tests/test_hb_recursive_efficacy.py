"""Independent continuation of HB LXXX, not a second life generator."""
from copy import deepcopy
import unittest
import test_m1_ruh_repeated_mediation as baseline
from test_hb_lxxx_recursive_symbolic_life import RecursiveContinuation
from um_sorok_organism.constitution import materialize, actor_access, compose
from um_sorok_organism.historical_formation import (
    historical_form_standing, project_free_formation_source_rows,
)


class EfficacyContinuation(RecursiveContinuation):
    def __init__(self, case, post_mode):
        super().__init__(case, 'admit')
        self.post_mode = post_mode
        self.result = None

    def propose(self, task, p, phase):
        if self.stage != 'new_power_use':
            return super().propose(task, p, phase)
        if task == 'actor_attempt':
            choices = [(o, q) for o in p['practical_options']
                       for q in o.get('historical_form_exercise_choices', [])
                       if o['operation'] == 'REST'
                       and q['source_form_ref'] == 'symbolic-rest-two']
            self.case.assertEqual(len(choices), 1)
            o, q = choices[0]
            if self.post_mode == 'decline':
                return {'task': task, 'action': 'WAIT'}
            result = {'task': task, 'practical_option_id': o['option_id']}
            if self.post_mode == 'elect':
                result['historical_form_exercise_ref'] = q['id']
            return result
        if task == 'development':
            return {'task': task, 'candidates': []}
        return None

    def run(self, r, phase):
        super().run(r, phase)
        a = r.ledger.actor('a')[1]
        w = r.ledger.world()[1]
        f = a['forms']['symbolic-rest-two']
        self.case.assertTrue(historical_form_standing(a, f))
        self.case.assertIn(f['id'], {x['id'] for x in compose(
            materialize(a, w), actor_access(a, w)).recruited})
        pre = (deepcopy(w), deepcopy(a['body']), deepcopy(f))
        self.stage = 'new_power_use'
        q = r.step('a')  # No requested_action and no external plan.
        self.case.assertEqual((q['attempt'], q['status']),
                              ('WAIT' if self.post_mode == 'decline' else 'REST',
                               'PERFORMED'))
        a = r.ledger.actor('a')[1]
        w = r.ledger.world()[1]
        path = a['evidence_paths'][-1]
        use = (path.get('pre_world_operative_policy_witness_analytic_only') or {}).get(
            'historical_form_exercise')
        self.case.assertEqual(bool(use), self.post_mode == 'elect')
        if use:
            self.case.assertEqual(use['source_form_ref'], f['id'])
        rows = project_free_formation_source_rows(a, a['forms'][f['id']], 'home', w['clock'] + 1)
        current = [u for u in rows if u['event_ref'] == path['event']]
        self.case.assertEqual(len(current), int(self.post_mode == 'elect'))
        if current:
            # Earlier genesis survives loss of this distinct later exercise.
            cut = deepcopy(a)
            cut['evidence_paths'][-1].pop('pre_world_operative_policy_witness_analytic_only')
            self.case.assertTrue(historical_form_standing(cut, cut['forms'][f['id']]))
            self.case.assertFalse(any(u['event_ref'] == path['event'] for u in
                project_free_formation_source_rows(cut, cut['forms'][f['id']],
                                                   'home', w['clock'] + 1)))
            self.case.assertTrue(historical_form_standing(a, a['forms'][f['id']]))
        self.case.assertTrue(r.verify()['valid'])
        self.result = {'pre': pre, 'post_body': deepcopy(a['body']),
                       'use': bool(current)}


class RecursiveEfficacy(unittest.TestCase):
    def test_second_generation_actual_distinct_use(self):
        results = {}
        for mode in ('elect', 'omit', 'decline'):
            with self.subTest(mode=mode):
                c = EfficacyContinuation(self, mode)
                baseline.RepeatedConfiguration().arm('APPROACH', 'admit',
                    symbolic_mode='admit', participation_mode='admit', continuation=c)
                self.assertIsNotNone(c.result)
                results[mode] = c.result
        self.assertEqual(results['elect']['pre'], results['omit']['pre'])
        self.assertEqual(results['elect']['pre'], results['decline']['pre'])
        self.assertEqual(results['elect']['post_body'], results['omit']['post_body'])
        self.assertGreater(results['elect']['post_body']['rest'],
                           results['decline']['post_body']['rest'])
        self.assertEqual([results[k]['use'] for k in ('elect', 'omit', 'decline')],
                         [True, False, False])


if __name__ == '__main__':
    unittest.main()
