"""Revisiting an actual commitment, not a learned psychological method by fiat."""
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
import test_h14_m2_contradictory_material_life as fixture
from um_sorok_organism.routine_sources import (effective_routine_dose,
    resolve_routine_revision_material_application)


class ReorganizedMaterialCourse(unittest.TestCase):
    def runtime(self, db, control):
        rt = fixture.ContradictoryMaterialLife().runtime(db, control)
        base = rt.semantic.provider.fn

        def model(task, packet):
            if task == 'development' and control.get('revision'):
                operation, mode, hours = control['revision']
                if packet['actor']['id'] == 'mother':
                    for offer in packet.get('historically_possible_routine_revisions', []):
                        if offer['basis']['operation'] != operation:
                            continue
                        if mode not in offer['allowed_modes']:
                            raise ValueError('TEST_FRESH_MODE_UNAVAILABLE')
                        candidate = {'kind': 'REVISE_RECURRENT_ROUTINE',
                                     'basis': offer['basis'], 'mode': mode,
                                     'interpretive_hypothesis': 'Reconsider the place of this activity in my current life.'}
                        if mode == 'RESIZE':
                            candidate['dose'] = {'hours_per_active_day': hours,
                                                 'provisional_exposure_fraction': 1.}
                        return {'task': task, 'candidates': [candidate]}
            return base(task, packet)

        rt.semantic.provider.fn = model
        return rt

    def row(self, rt, project):
        return next(p for p in rt.ledger.actor('mother')[1]['projects']
                    if p['id'] == project)['recurrent_routines'][0]

    def revise(self, rt, control, operation, mode, hours=None):
        control['revision'] = (operation, mode, hours)
        try:
            fixture.ContradictoryMaterialLife().select(rt, control, 'REST', 'recovery')
        finally:
            control.pop('revision', None)

    def applications(self, period):
        return {x['project_ref']: x for x in period.get('routine_revision_material_applications', [])}

    def period(self, rt, work, days=2):
        return rt.background(days, fixture.ContradictoryMaterialLife().processes(rt, work))['period']

    def prepare(self, rt, ctl):
        work = fixture.ContradictoryMaterialLife().establish(rt, ctl)
        self.period(rt, work, 10)
        self.revise(rt, ctl, 'PRACTICE', 'PAUSE')
        p = self.period(rt, work)
        self.assertEqual(p['actor_time_claims']['mother'], 16.)
        self.assertTrue(p['care_period_refs'])
        self.assertTrue(p['rest_recovery_refs'])
        self.assertFalse(p['supported_practice_doses'])
        old = self.row(rt, 'culture')['revisions'][-1]
        application = self.applications(p)['culture']
        self.assertEqual((application['revision_ref'], application['disposition'], application['own_modeled_hours']),
                         (old['id'], 'INACTIVE_BY_OWN_REVISION', 0.))
        self.assertEqual(application['allocation_ref'], p['qualified_material_time_allocation_ref'])
        self.assertEqual(self.row(rt, 'culture')['modeled_course_receipts'][-1]['revision_material_application_ref'], application['id'])
        return work, deepcopy(p), old['id']

    def test_reestablish_at_new_dose_after_actual_prior_pause_and_cold_resume(self):
        with tempfile.TemporaryDirectory() as d:
            db = Path(d)/'life'; ctl = {'op': 'WAIT', 'project': None}
            rt = self.runtime(db, ctl)
            try:
                work, past, pause = self.prepare(rt, ctl)
                snapshot = (rt.ledger.world()[1], rt.ledger.actors())
            finally:
                rt.close()
            rt = self.runtime(db, ctl)
            try:
                self.assertEqual((rt.ledger.world()[1], rt.ledger.actors()), snapshot)
                # A fresh particular decision about another commitment
                # precedes a fresh decision about the paused practice.
                self.revise(rt, ctl, 'REST', 'RESIZE', 2.)
                smaller = self.period(rt, work)
                self.assertEqual(smaller['actor_time_claims']['mother'], 14.)
                self.assertFalse(smaller['supported_practice_doses'])
                self.revise(rt, ctl, 'PRACTICE', 'RESIZE', 2.)
                row = self.row(rt, 'culture')
                rev = row['revisions'][-1]
                self.assertEqual(rev['basis']['prior_revision_ref'], pause)
                self.assertEqual(rev['basis']['prior_effective_dose']['state'], 'PAUSED')
                self.assertEqual(effective_routine_dose(row)['hours_per_active_day'], 2.)
                self.assertEqual(effective_routine_dose(row)['state'], 'ACTIVE')
                now = self.period(rt, work)
                self.assertEqual(now['actor_time_claims']['mother'], 16.)
                self.assertTrue(now['care_period_refs'])
                self.assertTrue(now['rest_recovery_refs'])
                self.assertEqual(now['supported_practice_doses'][0]['source_qualified_hours'], 4.)
                self.assertGreater(now['supported_practice_doses'][0]['supported_hours'], 0.)
                self.assertEqual(self.applications(now)['culture']['disposition'], 'REVISED_DOSE_SETTLED')
                self.assertEqual(self.applications(now)['culture']['revision_ref'], rev['id'])
                self.assertTrue(self.applications(now)['culture']['own_aggregate_effect_refs'])
                self.assertEqual(next(p for p in rt.ledger.world()[1]['historical_periods'] if p['id'] == past['id']), past)
                world, actors = rt.ledger.world()[1], rt.ledger.actors()
                past_application = self.applications(past)['culture']
                current_application = self.applications(now)['culture']
                for app in (past_application, current_application):
                    self.assertEqual(resolve_routine_revision_material_application(world, actors['mother'], app['id']), app)
                    with self.assertRaisesRegex(ValueError, 'LIVED_ROUTINE_APPLICATION_WRONG_ACTOR'):
                        resolve_routine_revision_material_application(world, actors['nadia'], app['id'])
                broken = deepcopy(world)
                broken['historical_periods'][-1]['routine_revision_material_applications'][0]['own_modeled_hours'] += 1
                with self.assertRaisesRegex(ValueError, 'LIVED_ROUTINE_APPLICATION_RECEIPT_DIVERGENCE'):
                    resolve_routine_revision_material_application(broken, actors['mother'], broken['historical_periods'][-1]['routine_revision_material_applications'][0]['id'])
                self.assertTrue(rt.verify()['valid'])
            finally:
                rt.close()

    def test_full_resume_conflicts_and_independent_absence_is_not_own_pause(self):
        with tempfile.TemporaryDirectory() as d:
            ctl = {'op': 'WAIT', 'project': None}; rt = self.runtime(Path(d)/'life', ctl)
            try:
                work, _, pause = self.prepare(rt, ctl)
                self.revise(rt, ctl, 'PRACTICE', 'RESUME')
                period = self.period(rt, work)
                app = self.applications(period)['culture']
                self.assertEqual(app['disposition'], 'WITHHELD_UNDER_INDEPENDENT_OR_OTHER_CONDITION')
                self.assertNotEqual(app['revision_ref'], pause)
                self.assertEqual(app['own_modeled_hours'], 0.)
                self.assertFalse(period['supported_practice_doses'])
                self.assertFalse(period['care_period_refs'])
                self.assertEqual(period['actor_time_claims']['mother'], 8.)
                self.revise(rt, ctl, 'PRACTICE', 'PAUSE')
                # Nadia remains at the original site; the mother relocates.
                self.assertEqual(rt.step('mother', requested_action='MOVE', object_ref='home')['status'], 'PERFORMED')
                rows = [{**p['process'], 'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'}
                        for p in rt.ledger.world()[1]['routine_source_registry'].values()
                        if p['id'] == self.row(rt, 'culture')['id']]
                away = rt.background(1, rows)['period']
                self.assertEqual(self.applications(away)['culture']['disposition'], 'WITHHELD_UNDER_INDEPENDENT_OR_OTHER_CONDITION')
                self.assertTrue(rt.verify()['valid'])
            finally:
                rt.close()

    def test_same_or_out_of_ceiling_resize_refused_atomically(self):
        with tempfile.TemporaryDirectory() as d:
            ctl = {'op': 'WAIT', 'project': None}; rt = self.runtime(Path(d)/'life', ctl)
            try:
                self.prepare(rt, ctl)
                for hours, error in [(4., 'LIVED_ROUTINE_REVISION_NO_CHANGE'), (5., 'LIVED_ROUTINE_REVISION_INVALID_DOSE')]:
                    before = deepcopy((rt.ledger.world(), rt.ledger.actors()))
                    with self.assertRaisesRegex(ValueError, error):
                        self.revise(rt, ctl, 'PRACTICE', 'RESIZE', hours)
                    self.assertEqual((rt.ledger.world(), rt.ledger.actors()), before)
                self.assertTrue(rt.verify()['valid'])
            finally:
                rt.close()


if __name__ == '__main__':
    unittest.main()
