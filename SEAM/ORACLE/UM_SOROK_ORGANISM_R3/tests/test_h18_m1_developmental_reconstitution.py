"""Continuing R66 child: an acquired means can become means of further acquisition.

The common routine/reflective machinery serves child and adult. Controlled
sourcefree semantic callbacks, requested movements and signals, and an
explicit fictional nutrition premise; no live LLM or empirical health claim.
"""
import shutil
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.historical_routine_reorganization import method_standing
from um_sorok_organism.material_conjunction import admit_authored_structural_history
import test_early_ordinary_practice_r66 as early
import test_h19_m2_nourished_continuation as h19


class DevelopmentalReconstitution(unittest.TestCase):
    def test_child_acquired_method_becomes_means_of_further_acquisition(self):
        self.child_course()

    def test_child_reuses_acquired_meaning_without_reproducing_explanation(self):
        self.child_course(retained_meaning=True)

    def child_course(self, continuation=None, retained_meaning=False):
        h = h19.NourishedContinuation()
        ctl = {'phase': 'quiet', 'op': 'REST', 'feed': True, 'admit': True,
               'offers': [], 'revision_methods': []}

        def policy(task, p):
            aid = p.get('actor', {}).get('id')
            if task == 'expression':
                return {'task': task, 'surface': 'Ordinary life.'}
            if task == 'actor_attempt':
                if aid == 'mother' and p.get('requesting_actor') == 'nadia':
                    return {'task': task, 'action': 'FEED' if ctl['feed'] else 'REFUSE'}
                op = ctl['op'] if aid == 'nadia' else ('WORK' if aid == 'father' else 'WAIT')
                rows = [x for x in p.get('practical_options', []) if x.get('operation') == op
                        and x.get('project_id') and not x.get('invited_actor_refs')]
                return ({'task': task, 'practical_option_id': rows[0]['option_id']} if rows
                        else {'task': task, 'action': op})
            if task != 'development':
                raise AssertionError(task)
            cs = []
            if aid != 'nadia':
                return {'task': task, 'candidates': cs}
            phase = ctl['phase']
            if phase == 'establish':
                for q in p.get('historically_possible_recurrent_routines', []):
                    if q['basis']['operation'] in ('REST', 'SING'):
                        cs.append({'kind': 'ACQUIRE_RECURRENT_ROUTINE', 'basis': q['basis'],
                                   'window_days': 90, 'hours_per_active_day': 2.,
                                   'provisional_exposure_fraction': 1.})
                        break
            if phase in ('pause', 'resume', 'resize', 'later'):
                target = 'REST' if phase == 'resize' else 'SING'
                mode = {'pause': 'PAUSE', 'resume': 'RESUME', 'resize': 'RESIZE', 'later': 'RESIZE'}[phase]
                rows = [x for x in p.get('historically_possible_routine_revisions', [])
                        if x['basis']['operation'] == target and mode in x['allowed_modes']]
                self.assertEqual(len(rows), 1)
                q = rows[0]
                methods = q.get('historically_available_regulatory_methods', [])
                ctl['revision_methods'].append(deepcopy(methods))
                c = {'kind': 'REVISE_RECURRENT_ROUTINE', 'basis': q['basis'], 'mode': mode,
                     'interpretive_hypothesis': 'Change the relation between rest and singing.'}
                if phase in ('resize', 'later'):
                    if not methods:
                        return {'task': task, 'candidates': []}
                    self.assertEqual(len(methods), 1)
                    c.update(dose={'hours_per_active_day': 1., 'provisional_exposure_fraction': 1.},
                             regulatory_method_ref=methods[0]['method_ref'])
                    if retained_meaning:c.pop('interpretive_hypothesis')
                cs.append(c)
            if phase in ('first', 'successor'):
                candidates = [q for q in p.get('historically_possible_regulatory_methods', [])
                              if bool(q['prior_method_ref']) == (phase == 'successor')]
                ctl['offers'].append(deepcopy(candidates))
                if candidates and ctl['admit']:
                    self.assertEqual(len(candidates), 1)
                    q = candidates[0]
                    cs.append({'kind': 'ACQUIRE_REFLECTIVE_REGULATION',
                               'routine_reorganization_basis_ref': q['basis_ref'],
                               'historical_source_ref': q['historical_source_ref'],
                               'perceived_cue_ref': q['perceived_cue_ref'],
                               'future_operation': 'REST' if phase == 'first' else 'SING',
                               'recruitment_polarity': 'APPROACH',
                               'method_meaning': ('Make room for singing.' if phase == 'first' else
                                                  'Returning to singing can help me find a different way to continue.')})
            return {'task': task, 'candidates': cs}

        def runtime(db):
            return ConstitutiveRuntime(str(db), semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))

        def state(rt):
            return rt.ledger.actor('nadia')[1]

        def forms(rt):
            return [f for f in state(rt)['forms'].values() if f.get('routine_reorganization_basis')]

        def routine(rt, op):
            rows = [r for p in state(rt)['projects'] for r in p.get('recurrent_routines', [])
                    if r['operation'] == op]
            self.assertEqual(len(rows), 1)
            return rows[0]

        def select(rt, op, phase='quiet'):
            ctl.update(op=op, phase=phase)
            result = rt.step('nadia')
            self.assertEqual((result['attempt'], result['status']), (op, 'PERFORMED'))
            ctl['phase'] = 'quiet'
            return result

        def move(rt, place):
            self.assertEqual(rt.step('nadia', requested_action='MOVE', object_ref=place)['status'], 'PERFORMED')

        def feed(rt, yes):
            ctl['feed'] = yes
            before = rt.ledger.world()[1]['sites']['home']['food']
            for _ in range(3):
                result = rt.step('nadia', requested_action='SIGNAL', target='mother')
                self.assertEqual(result['coactor'], 'FEED' if yes else 'REFUSE')
            self.assertEqual(rt.ledger.world()[1]['sites']['home']['food'], before-(3 if yes else 0))

        def period(rt, care=False):
            rows = [{**p, 'routine_window_application': 'SITUATED_CONDITIONAL_ROUTINE'}
                    for p in acquired_routine_processes(rt.ledger.world()[1]) if p['actor'] == 'nadia']
            if care:
                rows = h.food_care(rt, 1) + rows
            return rt.background(1, rows)['period']

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); baseline = root/'baseline.db'
            # Actual birth, social vocal genesis, independent transfer and own
            # private recovery history; no authored child projects or skills.
            early.EarlyOrdinaryPractice().productive_ordinary_arm(baseline, True, transfer=True,
                                                            affect=True, private=True, antecedent=True)
            rt = runtime(baseline)
            try:
                initial = state(rt)
                self.assertLess(initial['body']['nutrition'], .05)
                projects = {p['id'] for p in initial['projects']}
                self.assertEqual(len(projects), 2)
                # Fictional setting premise, admitted via existing world owner.
                spec = h.policy_spec(minimum=.25)
                spec['practice_nutrition_support']['workshop'] = spec['practice_nutrition_support'].pop('home')
                v,w = rt.ledger.world()
                rt.ledger.seal_source(spec['source_ref'], 'FICTIONAL_WORLD_CONDITIONING', spec, expected_world=v)
                v,w = rt.ledger.world()
                admit_authored_structural_history(w, set(rt.ledger.actors()), spec)
                rt.ledger.commit(w['id'], v, w, {}, {}, 'SOURCEFREE_AUTHORED_SITE_CONDITION', None,
                                 {'source_ref': spec['source_ref'], 'not_actor_experience': True})
                move(rt, 'home')
                self.assertEqual(rt.step('mother', requested_action='EAT')['status'], 'PERFORMED')
                self.assertEqual(rt.step('father', requested_action='REST')['status'], 'PERFORMED')
                wage = rt.ledger.world()[1]['accounts']['father']
                self.assertEqual(rt.step('father')['attempt'], 'WORK')
                self.assertGreater(rt.ledger.world()[1]['accounts']['father'], wage)
                feed(rt, True); move(rt, 'workshop')
                for _ in range(3):
                    select(rt, 'REST', 'establish'); select(rt, 'SING', 'establish')
                select(rt, 'REST', 'pause'); recovery = period(rt)
                self.assertTrue(recovery['rest_recovery_refs'])
                select(rt, 'REST', 'first')
                first, = forms(rt)
                self.assertEqual(first['routine_reorganization_basis']['possible_operations'], ['REST'])
                self.assertTrue(method_standing(state(rt), first))
                select(rt, 'REST', 'resume')
                select(rt, 'REST', 'resize')
                rev = routine(rt, 'REST')['revisions'][-1]
                self.assertEqual(rev['regulatory_method_ref'], first['id'])
                if retained_meaning:self.assertEqual(rev['interpretive_hypothesis'],first['content']);self.assertIn('retained_regulatory_meaning',rev)
                self.assertTrue(rt.verify()['valid'])
            finally:
                rt.close()
            for mode in ('supported', 'unsupported', 'abstain'):
                with self.subTest(mode=mode):
                    db = root/(mode+'.db'); shutil.copyfile(baseline, db)
                    rt = runtime(db); ctl['admit'] = mode != 'abstain'
                    try:
                        # Identical acquired history; independent care may
                        # materially support or fail to support the next course.
                        move(rt, 'home'); feed(rt, mode != 'unsupported')
                        care = period(rt, care=True)
                        self.assertTrue(care['care_period_refs'])
                        self.assertTrue(care['material_feeding_period_refs'])
                        move(rt, 'workshop')
                        realized = period(rt)
                        dose, = realized['supported_practice_doses']
                        supported = mode != 'unsupported'
                        self.assertEqual(dose['supported_hours'], 2. if supported else 0.)
                        self.assertEqual(bool(dose.get('actual_practice_exposure_ref')), supported)
                        receipt = routine(rt, 'SING')['modeled_course_receipts'][-1]
                        self.assertEqual(receipt['own_modeled_hours'], 2.)
                        self.assertTrue(receipt['own_aggregate_effect_refs'])
                        # Nominal load must not pass for actual practice.
                        select(rt, 'SING', 'successor')
                        self.assertEqual(bool(ctl['offers'][-1]), supported)
                        formed = mode == 'supported'
                        self.assertEqual(len(forms(rt)), 2 if formed else 1)
                        if formed:
                            successor = next(f for f in forms(rt) if f['id'] != first['id'])
                            b = successor['routine_reorganization_basis']
                            self.assertEqual(b['prior_method_ref'], first['id'])
                            self.assertEqual(b['revision_ref'], rev['id'])
                            self.assertEqual(b['period_ref'], realized['id'])
                            self.assertEqual(b['possible_operations'], ['REST', 'SING'])
                            self.assertTrue(method_standing(state(rt), successor))
                            # Remove only the child's independently realized
                            # aggregate practice record, not the nominal load.
                            broken = deepcopy(state(rt))
                            broken['practice_exposures'] = [e for e in broken['practice_exposures']
                                                           if e['id'] != dose['actual_practice_exposure_ref']]
                            self.assertFalse(method_standing(broken, successor))
                        snapshot = (rt.ledger.world()[1], rt.ledger.actors())
                        rt.close(); rt = runtime(db)
                        self.assertEqual((rt.ledger.world()[1], rt.ledger.actors()), snapshot)
                        select(rt, 'SING', 'later')
                        self.assertEqual(bool(ctl['revision_methods'][-1]), formed)
                        if formed:
                            self.assertEqual(routine(rt, 'SING')['revisions'][-1]['regulatory_method_ref'], successor['id'])
                            if retained_meaning:self.assertEqual(routine(rt, 'SING')['revisions'][-1]['interpretive_hypothesis'],successor['content'])
                            self.assertTrue(method_standing(state(rt), successor))
                            self.assertTrue(method_standing(state(rt), first))
                        final = period(rt)
                        self.assertEqual(final['actor_time_claims']['nadia'], 2. if formed else 3.)
                        self.assertEqual(final['supported_practice_doses'][0]['supported_hours'],
                                         1. if formed else 2. if supported else 0.)
                        self.assertEqual({p['id'] for p in state(rt)['projects']}, projects)
                        self.assertTrue(rt.verify()['valid'])
                        print('H18 child', mode, 'nutrition', state(rt)['body']['nutrition'],
                              'rest', state(rt)['body']['rest'], 'methods', len(forms(rt)),
                              'initial_supported_hours', dose['supported_hours'],
                              'later_claim', final['actor_time_claims']['nadia'],
                              'later_supported_hours', final['supported_practice_doses'][0]['supported_hours'], flush=True)
                    finally:
                        rt.close()
                    if continuation is not None and mode == 'supported':
                        continuation(db)


if __name__ == '__main__':
    unittest.main()
