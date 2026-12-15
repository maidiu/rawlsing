"""Native continuing-life court for compound exercised formations.

Two separately acquired and exercised adult organizations (household care
and workshop production) become exact world-qualified constituents of one
further organization during an already selected project operation. Its
subsequent exercise produces an independently settled product inspected by
another actor, and its receipt becomes a constituent of a further
formation. Declines and omitted ancestral exercises are lawful.
"""
import tempfile
import unittest
from pathlib import Path
from copy import deepcopy

from modern_generation_port_r28 import (exercised_power_candidate,
    exercised_power_meaning_check)
from um_sorok_organism.types import adult, newborn, blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.historical_formation import (
    historical_form_standing, exercised_formation_source_rows,
    qualified_exercised_occurrence, world_qualified_formation_view)
from um_sorok_organism.constitution import materialize


class CompoundGerminalLife(unittest.TestCase):
    def arm(self, db, mode):
        ctl = {'phase': 'care_genesis', 'offers': [], 'desc_offers': []}
        kind = 'EXERCISED_FORM_CONTINUATION'
        parents = ('care_power', 'work_power')
        compound = 'compound'
        descendant = 'renewed-rest-after-making'

        def policy(task, p):
            a = p.get('actor', {}).get('id')
            phase = ctl['phase']
            if task == 'expression':
                return {'task': task, 'surface': None}
            if task == 'actor_attempt':
                if a == 'other' and phase == 'other':
                    rows = [q for q in p['practical_options']
                            if q['operation'] == 'INSPECT'
                            and q['world_request'].get('material_object_ref') == ctl['product']
                            and q.get('project_id') is None]
                    self.assertEqual(len(rows), 1, rows)
                    return {'task': task, 'practical_option_id': rows[0]['option_id']}
                if a != 'worker':
                    return {'task': task, 'action': 'WAIT'}
                op, pid = {
                    'care_genesis': ('CARE', 'morning'),
                    'care_use': ('CARE', 'morning'),
                    'work_genesis': ('MAKE_OBJECT', 'work'),
                    'work_use': ('MAKE_OBJECT', 'work'),
                    'receive': ('MAKE_OBJECT', 'work'),
                    'later': ('MAKE_OBJECT', 'new_work'),
                    'worker_rest': ('REST', None),
                }.get(phase, ('WAIT', None))
                if phase == 'later' and not any(
                        'FORM_LINK:' + compound in q.get('recruitment_basis', [])
                        for o in p['options'] for q in o.get('project_courses', [])
                        if q['project_id'] == pid):
                    return {'task': task, 'action': 'WAIT'}
                rows = [q for q in p['practical_options']
                        if q['operation'] == op and q.get('project_id') == pid]
                self.assertEqual(len(rows), 1, (phase, rows))
                return {'task': task, 'practical_option_id': rows[0]['option_id']}
            if task != 'development':
                raise AssertionError(task)
            ex = p['experience']
            cs = []
            if a == 'worker' and phase == 'care_genesis':
                cues = [q['id'] for q in ex['perceived_cues']
                        if q['kind'] == 'performed_care' or q.get('source_actor') == 'nadia']
                cs = [{
                    'kind': 'ADD_FORM',
                    'form': {'id': parents[0], 'kind': 'RELATIONAL_INVESTMENT',
                             'content': 'Leaving a moment for another person to use what has become possible.',
                             'cues': ['nadia'], 'enables': ['CARE'],
                             'scope': {'locations': ['home'], 'counterpart': 'nadia'}},
                    'formation_basis': {'experience_ref': ex['ref'], 'cue_refs': cues,
                                        'prior_episode_refs': [], 'source_form_refs': []},
                    'activity_refs': ['morning']}]
            if a == 'worker' and phase == 'work_genesis':
                signs = [q for q in ex['perceived_cues']
                         if q['kind'] == 'performed_make_object'
                         and q.get('source_actor') == 'worker']
                self.assertTrue(signs)
                sign = signs[-1]
                cue = 'material_object' if 'material_object' in sign.get('tags', []) else sign['kind']
                cs = [{
                    'kind': 'ADD_FORM',
                    'form': {'id': parents[1], 'kind': 'PRACTICE',
                             'content': 'Returning to a material result as a means of further activity.',
                             'cues': [cue], 'enables': ['MAKE_OBJECT'],
                             'scope': {'locations': ['workshop']}},
                    'formation_basis': {'experience_ref': ex['ref'], 'cue_refs': [sign['id']],
                                        'prior_episode_refs': [], 'source_form_refs': []},
                    'activity_refs': ['work']}]
            if a == 'worker' and phase == 'receive':
                rows = p.get('historically_exercised_formation_sources', [])
                offered = {fid: [q for q in rows if q.get('source_form_ref') == fid]
                           for fid in parents}
                ctl['offers'] = deepcopy(offered)
                if mode in ('decline', 'ordinary') or not all(offered.values()):
                    return {'task': task, 'candidates': []}
                arow, = offered[parents[0]]
                brow, = offered[parents[1]]
                self.assertNotEqual(arow['prior_episode_ref'], brow['prior_episode_ref'])
                self.assertTrue(arow.get('actual_use_ref'))
                self.assertTrue(brow.get('actual_use_ref'))
                self.assertTrue(arow.get('actual_receiving_occurrence_ref'))
                signs = [q for q in ex['perceived_cues']
                         if q['kind'] == 'performed_make_object'
                         and q.get('source_actor') == 'worker']
                self.assertTrue(signs)
                sign = signs[-1]
                cue = 'material_object' if 'material_object' in sign.get('tags', []) else sign['kind']
                v = {
                    'form': {'id': compound, 'kind': 'TENSION',
                             'content': 'Make something genuinely usable for another person through my own material practice.',
                             'cues': [cue], 'enables': ['MAKE_OBJECT'],
                             'scope': {'locations': ['workshop']},
                             'tendencies': [{'action': 'MAKE_OBJECT', 'polarity': 'APPROACH'},
                                            {'action': 'MAKE_OBJECT', 'polarity': 'WITHHOLD'}]},
                    'receiving_signs': [{'id': sign['id']}],
                    'additional_ingredient_matches': [
                        {'source_form_ref': parents[1], 'actual_use_ref': brow['actual_use_ref']}],
                    'source_relation': 'DERIVED_FROM',
                    'new_undertaking': {
                        'id': 'new_work', 'object': 'further usable things',
                        'motive': 'Leave another person usable material',
                        'means': ['MAKE_OBJECT'], 'priority': .9},
                }
                exercised_power_meaning_check(kind, v)
                c = exercised_power_candidate(kind, arow, v, p)
                self.assertIsNotNone(c)
                cs = [c]
            if a == 'worker' and phase == 'worker_rest':
                rows = [q for q in p.get('historically_exercised_formation_sources', [])
                        if q.get('source_form_ref') == compound]
                ctl['desc_offers'] = deepcopy(rows)
                if mode != 'compound' or len(rows) != 1:
                    return {'task': task, 'candidates': []}
                q = rows[0]
                self.assertTrue(q.get('actual_use_ref'))
                self.assertTrue(q.get('actual_use_occurrence_ref'))
                sign, = [c for c in ex['perceived_cues']
                         if c['kind'] == 'performed_rest' and c.get('source_actor') == 'worker']
                v = {
                    'form': {'id': descendant, 'kind': 'TENSION',
                             'content': 'Making for another leaves a rest that is still oriented to what was made.',
                             'cues': ['performed_rest'], 'enables': ['REST'],
                             'scope': {'locations': ['workshop']},
                             'tendencies': [{'action': 'REST', 'polarity': 'APPROACH'},
                                            {'action': 'REST', 'polarity': 'WITHHOLD'}]},
                    'receiving_signs': [{'id': sign['id']}],
                    'additional_ingredient_matches': [],
                }
                exercised_power_meaning_check(kind, v)
                c = exercised_power_candidate(kind, q, v, p)
                self.assertIsNotNone(c)
                cs = [c]
            if a == 'other' and phase == 'other':
                signs = [q for q in ex['perceived_cues']
                         if q['kind'] == 'performed_inspect' and q.get('source_actor') == 'other']
                if signs:
                    sign = signs[-1]
                    cs = [{
                        'kind': 'ADD_FORM',
                        'form': {'id': 'other-inspected-product-meaning', 'kind': 'TENSION',
                                 'content': 'A made object can be examined for what it affords and what it withholds.',
                                 'cues': ['performed_inspect'], 'enables': [],
                                 'scope': {'locations': ['workshop']},
                                 'tendencies': [{'action': 'INSPECT', 'polarity': 'APPROACH'},
                                                {'action': 'INSPECT', 'polarity': 'WITHHOLD'}]},
                        'formation_basis': {'experience_ref': ex['ref'], 'cue_refs': [sign['id']],
                                            'prior_episode_refs': [], 'source_form_refs': []}}]
            return {'task': task, 'candidates': cs}

        svc = ValidatingSemanticService(CallbackLLMProvider(policy))

        def open_rt():
            return ConstitutiveRuntime(str(db), semantic=svc)

        r = open_rt()

        def actor():
            return r.ledger.actor('worker')[1]

        def other():
            return r.ledger.actor('other')[1]

        def w():
            return r.ledger.world()[1]

        try:
            world = blank_world()
            world['sites']['workshop']['stock'] = 20
            world['sites']['workshop']['material_use_grants'] = ['worker']
            worker = adult('worker', 'Worker')
            worker['body']['rest'] = .99
            worker['projects'] = [
                {'id': 'morning', 'object': 'ordinary care', 'means': ['CARE'],
                 'addressed_party_ref': 'nadia', 'status': 'active'},
                {'id': 'work', 'object': 'ordinary workshop production',
                 'means': ['MAKE_OBJECT'], 'status': 'active'}]
            child = newborn('nadia', 'Nadia')
            child['body']['comfort'] = .2
            r.ledger.initialize(world, [worker, child, adult('other', 'Other', 'workshop')])
            self.assertEqual(r.step('worker')['status'], 'PERFORMED')
            self.assertIn(parents[0], actor()['forms'])
            ctl['phase'] = 'care_use'
            if mode == 'no_care_election':
                r.step('worker', requested_action='CARE', target='nadia')
            else:
                self.assertEqual(r.step('worker')['status'], 'PERFORMED')
            self.assertEqual(bool(exercised_formation_source_rows(
                actor(), actor()['forms'][parents[0]], 'home', w()['clock'] + 1)),
                mode != 'no_care_election')
            ctl['phase'] = 'quiet'
            self.assertEqual(r.step('worker', requested_action='MOVE', object_ref='workshop')['status'], 'PERFORMED')
            r.step('worker', requested_action='REST')
            r.step('worker', requested_action='REST')
            ctl['phase'] = 'work_genesis'
            self.assertEqual(r.step('worker')['status'], 'PERFORMED')
            self.assertIn(parents[1], actor()['forms'])
            ctl['phase'] = 'work_use'
            if mode == 'no_work_election':
                r.step('worker', requested_action='MAKE_OBJECT')
            else:
                self.assertEqual(r.step('worker')['status'], 'PERFORMED')
            self.assertEqual(bool(exercised_formation_source_rows(
                actor(), actor()['forms'][parents[1]], 'workshop', w()['clock'] + 1)),
                mode != 'no_work_election')
            ctl['phase'] = 'receive'
            before = w()['sites']['workshop']['stock']
            self.assertEqual(r.step('worker')['status'], 'PERFORMED')
            self.assertEqual(w()['sites']['workshop']['stock'], before - 2)
            expect = mode == 'compound'
            self.assertEqual(compound in actor()['forms'], expect)
            self.assertEqual(bool(ctl['offers'][parents[0]]), mode != 'no_care_election')
            self.assertEqual(bool(ctl['offers'][parents[1]]), mode != 'no_work_election')
            if expect:
                a = actor(); f = a['forms'][compound]; basis = f['historical_formation']
                self.assertTrue(historical_form_standing(
                    world_qualified_formation_view(w(), a), f))
                self.assertEqual(basis['exact_exercised_form_use_refs'], {
                    parents[0]: ctl['offers'][parents[0]][0]['actual_use_ref'],
                    parents[1]: ctl['offers'][parents[1]][0]['actual_use_ref']})
                self.assertEqual(basis['source_form_refs'], [parents[0], parents[1]])
                self.assertEqual(f['tendencies'], [
                    {'action': 'MAKE_OBJECT', 'polarity': 'APPROACH'},
                    {'action': 'MAKE_OBJECT', 'polarity': 'WITHHOLD'}])
                self.assertIn('new_work', {p['id'] for p in a['projects']})
                uses = basis['exercised_formation_uses']
                self.assertEqual([(q['source_form_ref'], q['operation']) for q in uses],
                                 [(parents[0], 'CARE'), (parents[1], 'MAKE_OBJECT')])
                for u in uses:
                    cut = deepcopy(w())
                    actual = qualified_exercised_occurrence(w(), a, u)
                    self.assertIsNotNone(actual)
                    cut['public_history'] = [q for q in cut['public_history']
                                             if q.get('primary_occurrence_cue_ref') != actual['own_sign_ref']]
                    self.assertLess(len(cut['public_history']), len(w()['public_history']))
                    view = world_qualified_formation_view(cut, a)
                    self.assertFalse(historical_form_standing(view, f))
                    for fid in parents:
                        self.assertTrue(historical_form_standing(view, a['forms'][fid]))
                    self.assertTrue(historical_form_standing(a, f))
            snap = (w(), r.ledger.actors(), r.ledger.events())
            r.close(); r = open_rt()
            self.assertEqual((w(), r.ledger.actors(), r.ledger.events()), snap)
            ctl['phase'] = 'later'
            before = w()['sites']['workshop']['stock']; old = set(w()['material_objects'])
            q = r.step('worker')
            self.assertEqual(q['attempt'], 'MAKE_OBJECT' if expect else 'WAIT')
            self.assertEqual(w()['sites']['workshop']['stock'], before - 2 * int(expect))
            if expect:
                ctl['product'], = set(w()['material_objects']) - old
                ctl['phase'] = 'other'
                q = r.step('other')
                self.assertEqual((q['attempt'], q['status']), ('INSPECT', 'PERFORMED'))
                a = actor(); o = other()
                self.assertNotIn(compound, o['forms'])
                self.assertIn('other-inspected-product-meaning', o['forms'])
                self.assertEqual(o['forms']['other-inspected-product-meaning']
                                 ['historical_formation']['source_form_refs'], [])
                ctl['phase'] = 'worker_rest'
                q = r.step('worker')
                self.assertEqual((q['attempt'], q['status']), ('REST', 'PERFORMED'))
                a = actor(); w_now = w()
                self.assertIn(descendant, a['forms'])
                self.assertEqual(len(ctl['desc_offers']), 1)
                d = a['forms'][descendant]; dbasis = d['historical_formation']
                self.assertEqual(dbasis['exact_exercised_form_use_refs'],
                                 {compound: ctl['desc_offers'][0]['actual_use_ref']})
                self.assertTrue(historical_form_standing(
                    world_qualified_formation_view(w_now, a), d))
                compound_use, = dbasis['exercised_formation_uses']
                actual = qualified_exercised_occurrence(w_now, a, compound_use)
                self.assertIsNotNone(actual)
                cut = deepcopy(w_now)
                cut['public_history'] = [q for q in cut['public_history']
                                         if q.get('primary_occurrence_cue_ref') != actual['own_sign_ref']]
                view = world_qualified_formation_view(cut, a)
                self.assertFalse(historical_form_standing(view, d))
                self.assertTrue(historical_form_standing(view, a['forms'][compound]))
                self.assertTrue(historical_form_standing(a, d))
            else:
                self.assertEqual(ctl['desc_offers'], [])
                self.assertNotIn(descendant, actor()['forms'])
            self.assertTrue(r.verify()['valid'])
        finally:
            r.close()

    def test_compound_life_and_lawful_alternatives(self):
        for mode in ('compound', 'decline', 'ordinary', 'no_care_election', 'no_work_election'):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as d:
                self.arm(Path(d) / 'life.db', mode)


class ProjectBoundExactBoundary(unittest.TestCase):
    def setUp(self):
        self.kind = 'EXERCISED_FORM_CONTINUATION'
        self.a = {'source_form_ref': 'care', 'prior_episode_ref': 'e-care',
                  'exercised_operation': 'CARE',
                  'optional_historical_ingredient_not_current_permission_or_self_account': True,
                  'actual_use_ref': 'u-care', 'actual_use_occurrence_ref': 'occ-care',
                  'actual_receiving_occurrence_ref': 'rec-now',
                  'source_location': 'home', 'receiving_location': 'workshop',
                  'requires_independently_exercised_receiving_means': True}
        self.b = {'source_form_ref': 'work', 'prior_episode_ref': 'e-work',
                  'exercised_operation': 'MAKE_OBJECT',
                  'optional_historical_ingredient_not_current_permission_or_self_account': True,
                  'actual_use_ref': 'u-work', 'actual_use_occurrence_ref': 'occ-work',
                  'actual_receiving_occurrence_ref': 'rec-now'}
        self.p = {
            'actor': {'id': 'a'}, 'evidence_path': {'event': 'ev-now'},
            'experience': {'actor': 'a', 'status': 'PERFORMED', 'participated': True,
                           'ref': 'ex-now', 'clock': 9, 'location': 'workshop',
                           'own_action': 'MAKE_OBJECT',
                           'own_practical_selection': {'status': 'ACTOR_POLICY_PRACTICAL_ATTEMPT',
                                                       'selected_project_refs': ['work']},
                           'perceived_cues': [{'id': 'sign', 'kind': 'performed_make_object',
                                               'source_actor': 'a'}]},
            'historically_exercised_formation_sources': [self.a, self.b],
            'actor_forms': {'care': {'id': 'care', 'actor': 'a'},
                            'work': {'id': 'work', 'actor': 'a'}},
        }
        self.v = {
            'form': {'id': 'compound', 'kind': 'TENSION',
                     'content': 'A care-informed production of usable things.',
                     'cues': ['performed_make_object'], 'enables': ['MAKE_OBJECT'],
                     'scope': {'locations': ['workshop']},
                     'tendencies': [{'action': 'MAKE_OBJECT', 'polarity': 'APPROACH'},
                                    {'action': 'MAKE_OBJECT', 'polarity': 'WITHHOLD'}]},
            'receiving_signs': [{'id': 'sign'}],
            'additional_ingredient_matches': [
                {'source_form_ref': 'work', 'actual_use_ref': 'u-work'}],
            'new_undertaking': {'id': 'new_work', 'object': 'usable things',
                                'motive': 'Leave material for another',
                                'means': ['MAKE_OBJECT'], 'priority': .9},
        }

    def test_project_bound_legacy_plural_may_form_undertaking(self):
        exercised_power_meaning_check(self.kind, self.v)
        c = exercised_power_candidate(self.kind, self.a, self.v, self.p)
        self.assertIsNotNone(c)
        basis = c['formation_basis']
        self.assertEqual(basis['exact_exercised_form_use_refs'],
                         {'care': 'u-care', 'work': 'u-work'})
        self.assertEqual(c['new_undertaking']['id'], 'new_work')

    def test_project_free_exact_composition_still_refuses_new_undertaking(self):
        p = deepcopy(self.p)
        p['experience']['own_practical_selection']['selected_project_refs'] = []
        exercised_power_meaning_check(self.kind, self.v)
        self.assertIsNone(exercised_power_candidate(self.kind, self.a, self.v, p))

    def test_new_undertaking_cannot_import_an_unperformed_operation(self):
        v = deepcopy(self.v)
        v['form']['enables'] = ['CARE']
        v['form']['tendencies'] = []
        v['new_undertaking']['means'] = ['CARE']
        exercised_power_meaning_check(self.kind, v)
        self.assertIsNone(exercised_power_candidate(self.kind, self.a, v, self.p))


if __name__ == '__main__':
    unittest.main()
