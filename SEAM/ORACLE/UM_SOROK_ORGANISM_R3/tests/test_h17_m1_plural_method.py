"""A-F04: a changed actual coactivity course can become means of reorganization.
Authored older-child fixture; not a witness of actual ontogenetic entrance.
"""
import tempfile
import unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult, newborn, blank_world
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.historical_routine_reorganization import method_standing
from um_sorok_organism.ordinary_life import resolve_plural_practice_application
from um_sorok_organism.development import InvalidDevelopment


class PluralMethod(unittest.TestCase):
    def arm(self, db, admit):
        ctl = {'group': ['a', 'b'], 'phase': 'sing', 'offers': []}

        def model(task, p):
            aid = p.get('actor', {}).get('id')
            if task == 'expression':
                return {'task': task, 'surface': 'An ordinary day.'}
            if task == 'actor_attempt':
                if aid == 'nadia' and not p.get('requesting_actor'):
                    if ctl['phase'] in ('pause', 'resize', 'forge'):
                        rows = [o for o in p['practical_options'] if o.get('project_id') == 'rest' and o['operation'] == 'REST']
                    else:
                        rows = [o for o in p.get('ensemble_options', []) if o['invited_actor_refs'] == ctl['group'] and o.get('project_id') == 'song-nadia']
                    self.assertEqual(len(rows), 1)
                    return {'task': task, 'practical_option_id': rows[0]['option_id']}
                if p.get('requesting_actor') == 'nadia':
                    rows = [o for o in p['practical_options'] if o.get('project_id') == 'song-'+aid and o['operation'] == 'SING']
                    self.assertEqual(len(rows), 1)
                    return {'task': task, 'practical_option_id': rows[0]['option_id']}
                return {'task': task, 'action': 'WAIT'}
            if task == 'development':
                if aid == 'nadia' and ctl['phase'] == 'form':
                    offers = p.get('historically_possible_regulatory_methods', [])
                    ctl['offers'].append(deepcopy(offers))
                    if admit and offers:
                        q = offers[0]
                        return {'task': task, 'candidates': [{'kind': 'ACQUIRE_REFLECTIVE_REGULATION', 'routine_reorganization_basis_ref': q['basis_ref'], 'historical_source_ref': q['historical_source_ref'], 'perceived_cue_ref': q['perceived_cue_ref'], 'future_operation': 'SING', 'recruitment_polarity': 'APPROACH', 'method_meaning': 'Keep a different shared course while pausing the earlier one.'}]}
                    return {'task': task, 'candidates': []}
                if aid == 'nadia' and ctl['phase'] in ('pause', 'resize', 'forge'):
                    phase = ctl['phase']; target = ctl['old'] if phase == 'pause' else ctl['new']
                    q = next(x for x in p['historically_possible_routine_revisions'] if x['basis']['routine_ref'] == target)
                    methods = q.get('historically_available_regulatory_methods', [])
                    c = {'kind': 'REVISE_RECURRENT_ROUTINE', 'basis': q['basis'], 'mode': 'PAUSE' if phase == 'pause' else 'RESIZE', 'interpretive_hypothesis': 'Make room for the other course.'}
                    if phase != 'pause':
                        self.assertEqual(bool(methods), admit)
                        if not admit:
                            return {'task': task, 'candidates': []}
                        c.update(dose={'hours_per_active_day': 1., 'provisional_exposure_fraction': 1.}, regulatory_method_ref='forged' if phase == 'forge' else methods[0]['method_ref'])
                    return {'task': task, 'candidates': [c]}
                for q in p.get('historically_possible_recurrent_routines', []):
                    if q['basis'].get('coactivity_group'):
                        return {'task': task, 'candidates': [{'kind': 'ACQUIRE_RECURRENT_ROUTINE', 'basis': q['basis'], 'window_days': 90, 'hours_per_active_day': 2., 'provisional_exposure_fraction': 1.}]}
                return {'task': task, 'candidates': []}
            raise AssertionError(task)

        def openrt():
            return ConstitutiveRuntime(str(db), semantic=ValidatingSemanticService(CallbackLLMProvider(model)))

        rt = openrt()
        def world(): return rt.ledger.world()[1]
        def actor(): return rt.ledger.actor('nadia')[1]
        def rows(): return [{**p, 'routine_window_application': 'SITUATED_CONDITIONAL_ROUTINE'} for p in acquired_routine_processes(world())]
        def period(): return rt.background(1, rows())['period']
        def move(a, site): self.assertEqual(rt.step(a, requested_action='MOVE', object_ref=site)['status'], 'PERFORMED')
        def sing(n):
            for _ in range(n):
                r = rt.step('nadia')
                self.assertEqual((r['attempt'], r['status']), ('SING', 'PERFORMED'), r)
        try:
            n = newborn('nadia', 'Nadia'); n['age_days'] = 1000
            n['body'].update(motor=.78, sensor=.85, language=.7, rest=.99)
            n['projects'] = [{'id': 'song-nadia', 'object': 'sing together', 'means': ['SING'], 'status': 'active'}, {'id': 'rest', 'object': 'recovery', 'means': ['REST'], 'status': 'active'}]
            others = [adult(a, a, location='home' if a in 'ab' else 'workshop') for a in 'abc']
            for a in others:
                a['body']['rest'] = .99
                a['projects'] = [{'id': 'song-'+a['id'], 'object': 'sing together', 'means': ['SING'], 'status': 'active'}]
            rt.ledger.initialize(blank_world(), [n, *others])
            sing(3); old = rows(); self.assertEqual(len(old), 3)
            old_ids = {x['source_ref'] for x in old}; ctl['old'] = next(x['source_ref'] for x in old if x['actor'] == 'nadia')
            first = period(); self.assertEqual(len(first['supported_practice_doses']), 3)
            move('b', 'workshop'); move('c', 'home'); ctl['group'] = ['a', 'c']
            self.assertEqual(period()['supported_practice_doses'], [])
            sing(2); self.assertEqual({x['source_ref'] for x in rows()}, old_ids)
            sing(1); new = [x for x in rows() if x['source_ref'] not in old_ids]
            self.assertEqual(len(new), 3); ctl['new'] = next(x['source_ref'] for x in new if x['actor'] == 'nadia')
            self.assertEqual(len(period()['supported_practice_doses']), 3)
            move('b', 'home'); self.assertEqual(len(period()['supported_practice_doses']), 6)
            ctl['phase'] = 'pause'; self.assertEqual(rt.step('nadia')['attempt'], 'REST'); ctl['phase'] = 'sing'
            later = period(); self.assertEqual({x['source_ref'] for x in later['supported_practice_doses']}, {x['source_ref'] for x in new})
            self.assertEqual(resolve_plural_practice_application(world(), first['id'], ctl['old'])['roster'], ['a', 'b', 'nadia'])
            move('b', 'workshop'); ctl['phase'] = 'form'; sing(1); ctl['phase'] = 'sing'
            self.assertEqual(len(ctl['offers'][-1]), 1)
            forms = [f for f in actor()['forms'].values() if f.get('routine_reorganization_basis')]
            self.assertEqual(len(forms), int(admit))
            if admit:
                f = forms[0]; b = f['routine_reorganization_basis']
                self.assertEqual((b['revised_routine_ref'], b['lived_routine_ref'], b['period_ref']), (ctl['old'], ctl['new'], later['id']))
                self.assertTrue(method_standing(actor(), f))
                broken = deepcopy(actor()); path = next(p for p in broken['evidence_paths'] if p['event'] == b['current_event_ref'])
                path['routine_exercise_analytic_only']['coactivity_group'] = ['a', 'b', 'nadia']
                self.assertFalse(method_standing(broken, f))
            snapshot = (world(), rt.ledger.actors()); rt.close(); rt = openrt()
            self.assertEqual((world(), rt.ledger.actors()), snapshot)
            if admit:
                ctl['phase'] = 'forge'; before = (world(), rt.ledger.actors(), rt.verify()['events'])
                with self.assertRaises(InvalidDevelopment): rt.step('nadia')
                self.assertEqual((world(), rt.ledger.actors(), rt.verify()['events']), before)
            ctl['phase'] = 'resize'; self.assertEqual(rt.step('nadia')['attempt'], 'REST'); ctl['phase'] = 'sing'
            final = period()
            self.assertEqual(final['actor_time_claims']['nadia'], 1. if admit else 2.)
            self.assertTrue(rt.verify()['valid'])
            if admit: self.assertTrue(method_standing(actor(), forms[0]))
        finally:
            rt.close()

    def test_distinct_course_reconstitutes_and_recruits_method(self):
        with tempfile.TemporaryDirectory() as d:
            self.arm(Path(d)/'admit.db', True)
            self.arm(Path(d)/'abstain.db', False)
