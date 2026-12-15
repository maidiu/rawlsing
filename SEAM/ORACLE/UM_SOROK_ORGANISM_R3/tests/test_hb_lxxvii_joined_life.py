"""Actual runtime steps, controlled semantic callback; no authored history rows.

Pending native execution at the joined C/HB candidate. The callback selects
legal options and constructs fallible meanings; it is not autonomous semantics.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult, blank_world, canonical
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.historical_formation import (
    historical_form_standing, project_free_formation_source_rows)


FIRST = 'The earlier quiet felt like a pause in the demands of the day.'
SECOND = 'The later quiet was also a possible way of attending to the day.'
PRIVATE = 'The two experiences of quiet need not have the same meaning.'
RELATION = 'Quiet can stand differently in relation to the rest of my life.'
LATER = 'Quiet and attending need not be separate ways of living.'


class JoinedComparisonLife(unittest.TestCase):
    def arm(self, db, mode):
        state = {'stage': 'origin', 'pair': [], 'integration': [], 'elections': []}
        formed = mode in ('support', 'inhibit')
        descendant = formed or mode == 'private_only'

        def memory(content):
            return {'kind': 'MEMORY', 'content': content, 'cue_terms': ['rest']}

        def formation(e, fid, op, content, **basis):
            sign = next(c for c in e['perceived_cues']
                        if c['kind'] == 'performed_' + op.lower() and c.get('source_actor') == 'a')
            return {'kind': 'ADD_FORM', 'form': {'id': fid, 'kind': 'PRACTICE',
                    'content': content, 'cues': [sign['kind']], 'enables': [op],
                    'scope': {'locations': [e['location']]}, 'access': 'tacit'},
                    'formation_basis': {'experience_ref': e['ref'], 'cue_refs': [sign['id']],
                                        'prior_episode_refs': [], 'source_form_refs': [], **basis}}

        def policy(task, p):
            stage = state['stage']
            if task == 'expression':
                if p.get('expression_phase')=='PRIVATE_SELF_LANGUAGE_AFTER_SETTLEMENT':
                    self.assertEqual(p['actor_accessible']['selected_remembered_contents'],[FIRST,SECOND])
                    return {'task':task,'private_self_language':PRIVATE}
                for secret in (FIRST, SECOND, PRIVATE, RELATION, LATER):
                    self.assertNotIn(secret, canonical(p))
                return {'task': task, 'surface': 'Ordinary life.'}
            if task == 'actor_attempt':
                if stage == 'origin':
                    return {'task': task, 'action': 'REST'}
                if stage in ('first', 'second', 'later_use'):
                    fid, op = ('attend', 'ORIENT') if stage == 'later_use' else ('pause', 'REST')
                    choices = [(o, row) for o in p['practical_options']
                               for row in o.get('historical_form_exercise_choices', [])
                               if row['source_form_ref'] == fid and o['operation'] == op]
                    self.assertEqual(len(choices), 1)
                    o, row = choices[0]
                    state['elections'].append(deepcopy(row))
                    result = {'task': task, 'practical_option_id': o['option_id']}
                    if not (mode == 'omit_second' and stage == 'second'):
                        result['historical_form_exercise_ref'] = row['id']
                    return result
                if stage == 'compare':
                    def plain(content):
                        rows = [q for q in p['private_comparison_options']
                                if q['remembered_content_hypothesis'] == content and q.get('affect_ref') is None
                                and not any(k in q for k in ('relation_object', 'lived_affect_object',
                                    'affective_motif_object', 'operative_self_object', 'material_investment_object'))]
                        self.assertEqual(len(rows), 1)
                        return rows[0]['rehearsal_id']
                    return {'task': task, 'action': 'WAIT', 'private_rehearsal_id': plain(FIRST),
                            'private_rehearsal_companion_id': plain(SECOND),
                            'private_rehearsal_realization': 'ACTOR_LIMITED_SELF_LANGUAGE'}
                if stage == 'receive':
                    return {'task': task, 'action': 'ORIENT'}
                return {'task': task, 'action': 'WAIT'}
            self.assertEqual(task, 'development')
            e = p['experience']; cs = []
            if stage == 'origin':
                cs = [formation(e, 'pause', 'REST', 'Settling into quiet.')]
            elif stage in ('first', 'second'):
                cs = [memory(FIRST if stage == 'first' else SECOND)]
            elif stage == 'compare':
                rec = p['actual_private_rehearsal_analyst_only']; self.assertTrue(rec)
                rows = [q for q in p.get('historically_possible_compared_formed_exercises', [])
                        if q['source_form_ref'] == 'pause']
                state['pair'] = deepcopy(rows)
                self.assertEqual(len(rows), int(mode != 'omit_second'))
                if formed or mode == 'forge':
                    q = rows[0]
                    cs = [{'kind': 'ADD_FORM', 'form': {'id': 'reconstituted', 'kind': 'MEDIATOR',
                           'content': RELATION, 'cues': ['performed_rest'], 'enables': [],
                           'scope': {'locations': [e['location']]}, 'access': 'tacit'},
                           'formation_basis': {'experience_ref': e['ref'], 'cue_refs': [],
                               'prior_episode_refs': q['prior_episode_refs'], 'source_form_refs': ['pause'],
                               'private_comparison_ref': q['comparison_ref'],
                               'compared_formed_exercise_ref': q['basis_ref'] if mode != 'forge' else 'unissued'},
                           'source_links': [{'source_form_ref': 'pause', 'direction': 'FROM_NEW_FORM',
                                             'relation': 'INHIBITS' if mode == 'inhibit' else 'SUPPORTS'}]}]
            elif stage == 'receive':
                rows = p.get('historically_exercised_private_integration_sources', [])
                self.assertEqual(len(rows), 1)
                q = rows[0]; state['integration'] = deepcopy(rows)
                earlier = q.get('prior_comparison_reconstitution_forms', [])
                self.assertEqual([row['source_form_ref'] for row in earlier],
                                 ['reconstituted'] if formed else [])
                if descendant:
                    cs = [formation(e, 'attend', 'ORIENT', LATER,
                           prior_episode_refs=[q['comparison_episode_ref']],
                           source_form_refs=['reconstituted'] if formed else [],
                           exercised_private_integration_source_ref=q['id'])]
            return {'task': task, 'candidates': cs}

        sem = ValidatingSemanticService(CallbackLLMProvider(policy))
        def reopen(): return ConstitutiveRuntime(str(db), semantic=sem)
        def snap(r): return r.ledger.world(), r.ledger.actors(), r.ledger.events()
        def step(r, stage, action):
            state['stage'] = stage
            out = r.step('a')
            self.assertEqual((out['attempt'], out['status']), (action, 'PERFORMED'))
        r = reopen()
        try:
            a = adult('a', 'A'); a['body'].update(rest=.99, nutrition=.95)
            r.ledger.initialize(blank_world(), [a])
            for stage in ('origin', 'first', 'second'): step(r, stage, 'REST')
            a = r.ledger.actor('a')[1]
            self.assertTrue(historical_form_standing(a, a['forms']['pause']))
            uses = project_free_formation_source_rows(a, a['forms']['pause'], 'home', r.ledger.world()[1]['clock']+1)
            self.assertEqual(len(uses), 1 if mode == 'omit_second' else 2)
            self.assertEqual(len({u['event_ref'] for u in uses}), len(uses))
            self.assertFalse(a['projects'])
        finally:
            r.close()
        r = reopen()
        try:
            if mode == 'forge':
                before = snap(r); state['stage'] = 'compare'
                with self.assertRaisesRegex(ValueError, 'UNISSUED_COMPARED_FORM_EXERCISES'):
                    r.step('a')
                self.assertEqual(snap(r), before)
                return
            step(r, 'compare', 'WAIT')
            a = r.ledger.actor('a')[1]
            self.assertEqual('reconstituted' in a['forms'], formed)
            if formed:
                f = a['forms']['reconstituted']; self.assertTrue(historical_form_standing(a, f))
                b = f['historical_formation']; pair = b['reconstitutive_target_witnesses'][0]
                self.assertEqual(pair['id'], state['pair'][0]['basis_ref'])
                self.assertEqual({u['event_ref'] for u in pair['uses']}, {u['event_ref'] for u in uses})
                self.assertEqual(b['reconstitutive_source_links'][0]['relation'],
                                 'INHIBITS' if mode == 'inhibit' else 'SUPPORTS')
                self.assertFalse(f['enables'])
                for use in pair['uses']:
                    cut = deepcopy(a)
                    path = next(p for p in cut['evidence_paths'] if p['event'] == use['event_ref'])
                    path['pre_world_operative_policy_witness_analytic_only'].pop('historical_form_exercise')
                    self.assertFalse(historical_form_standing(cut, cut['forms']['reconstituted']))
                    self.assertTrue(historical_form_standing(cut, cut['forms']['pause']))
            self.assertTrue(r.verify()['valid'])
        finally:
            r.close()
        r = reopen()
        try:
            step(r, 'receive', 'ORIENT')
            a = r.ledger.actor('a')[1]; self.assertEqual('attend' in a['forms'], descendant)
            if descendant:
                f = a['forms']['attend']; self.assertTrue(historical_form_standing(a, f))
                cut = deepcopy(a); cut['forms'].pop('pause')
                self.assertEqual(historical_form_standing(cut, cut['forms']['attend']), not formed)
                self.assertEqual(f['historical_formation']['source_form_refs'], ['reconstituted'] if formed else [])
            self.assertFalse(a['projects']); self.assertTrue(r.verify()['valid'])
        finally:
            r.close()
        if not descendant: return
        r = reopen()
        try:
            step(r, 'later_use', 'ORIENT')
            a = r.ledger.actor('a')[1]
            rows = project_free_formation_source_rows(a, a['forms']['attend'], 'home', r.ledger.world()[1]['clock']+1)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]['semantic_substance_at_choice']['content'], LATER)
            self.assertTrue(historical_form_standing(a, a['forms']['attend']))
            self.assertTrue(r.verify()['valid'])
        finally:
            r.close()

    def test_actual_comparison_to_later_independent_activity(self):
        for mode in ('support', 'inhibit', 'private_only', 'abstain', 'omit_second', 'forge'):
            with self.subTest(mode=mode), TemporaryDirectory() as d:
                self.arm(Path(d)/'life', mode)


if __name__ == '__main__': unittest.main()
