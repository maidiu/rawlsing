"""Native continuation court proposed for HB scope/standing repair.

Original LXXX life is reused. Scope changes are actual development proposals
following own REST, never direct ledger edits. No new world or psychic owner.
"""
from copy import deepcopy
import unittest
import test_m1_ruh_repeated_mediation as baseline
from test_hb_lxxx_recursive_symbolic_life import RecursiveContinuation
from um_sorok_organism.constitution import materialize, actor_access, compose
from um_sorok_organism.historical_formation import historical_form_standing


class ScopeContinuation(RecursiveContinuation):
    def __init__(self, case, revise):
        super().__init__(case, 'admit')
        self.revise = revise
        self.scope_proposal = None
        self.results = []

    def propose(self, task, p, phase):
        if self.stage != 'scope_life':
            return super().propose(task, p, phase)
        if task == 'actor_attempt':
            return {'task': task, 'action': 'REST'}
        if task != 'development':
            return None
        e = p['experience']
        cs = []
        if self.scope_proposal is not None and e.get('status') == 'PERFORMED':
            scope = self.scope_proposal
            self.scope_proposal = None
            if self.revise:
                cs = [{'kind': 'CHANGE_RECRUITMENT_SCOPE', 'form_id': fid,
                       'new_scope': deepcopy(scope)}
                      for fid in ('articulation-two', 'symbolic-rest-two')]
        return {'task': task, 'candidates': cs}

    def inspect(self, r):
        a = r.ledger.actor('a')[1]; w = r.ledger.world()[1]
        acc = actor_access(a, w)
        ids = {x['id'] for x in compose(materialize(a, w), acc).recruited}
        for fid in ('articulation-two', 'symbolic-rest-two'):
            self.case.assertTrue(historical_form_standing(a, a['forms'][fid]), fid)
        return a, acc, ids

    def rest(self, r):
        q = r.step('a')
        self.case.assertEqual((q['attempt'], q['status']), ('REST', 'PERFORMED'))
        return self.inspect(r)

    def run(self, r, phase):
        super().run(r, phase)
        self.stage = 'scope_life'
        self.scope_proposal = {'locations': ['home'], 'counterpart': 'b'}
        a, acc, ids = self.rest(r)
        self.case.assertIsNone(self.scope_proposal)
        self.case.assertTrue(any(c.get('source_actor') == 'b' for c in acc.cues))
        self.case.assertIn('symbolic-rest-two', ids)
        for fid in ('articulation-two', 'symbolic-rest-two'):
            f = a['forms'][fid]
            self.case.assertEqual(f['scope'], {'locations': ['home'], 'counterpart': 'b'}
                                  if self.revise else {'locations': ['home']})
            if self.revise:
                self.case.assertEqual(f['prior_scopes'][-1]['scope'], {'locations': ['home']})
        # Requested Other movement establishes a world contrast, not inferred
        # motivation or actor-authored selection. Wash out stale received cues.
        self.case.assertEqual(r.step('b', requested_action='MOVE',
                                     object_ref='workshop')['status'], 'PERFORMED')
        for _ in range(8):
            r.step('a', requested_action='WAIT')
        a, acc, ids = self.rest(r)
        self.case.assertFalse(any(c.get('source_actor') == 'b' for c in acc.cues))
        self.case.assertEqual('symbolic-rest-two' in ids, not self.revise)
        self.results.append('symbolic-rest-two' in ids)
        self.case.assertEqual(r.step('b', requested_action='MOVE',
                                     object_ref='home')['status'], 'PERFORMED')
        a, acc, ids = self.rest(r)
        self.case.assertTrue(any(c.get('source_actor') == 'b' for c in acc.cues))
        self.case.assertIn('symbolic-rest-two', ids)
        self.results.append('symbolic-rest-two' in ids)
        # A generic scope proposal does not authorize cross-site use of the
        # original genesis. Another site's independent formation is separate.
        self.scope_proposal = {'locations': ['home', 'workshop']}
        self.rest(r)
        self.case.assertIsNone(self.scope_proposal)
        self.case.assertEqual(r.step('a', requested_action='MOVE',
                                     object_ref='workshop')['status'], 'PERFORMED')
        a, acc, ids = self.rest(r)
        self.case.assertEqual(acc.location, 'workshop')
        self.case.assertNotIn('symbolic-rest-two', ids)
        self.case.assertNotIn('articulation-two', ids)
        self.results.append('symbolic-rest-two' in ids)
        # History remains severable by its actual formative receipt, not by
        # scope changes. Retain earlier independent formed power on the cut.
        cut = deepcopy(a)
        f = cut['forms']['symbolic-rest-two']; b = f['historical_formation']['symbolic_participation_basis']
        next(p for p in cut['evidence_paths'] if p['event'] == b['source_event_ref']).pop(
            'pre_world_operative_policy_witness_analytic_only')
        self.case.assertFalse(historical_form_standing(cut, f))
        self.case.assertTrue(historical_form_standing(cut, cut['forms']['symbolic-meal']))
        self.case.assertTrue(r.verify()['valid'])


class ScopeLife(unittest.TestCase):
    def test_revision_is_not_source_erasure_or_site_transfer(self):
        for revise in (False, True):
            with self.subTest(revise=revise):
                c = ScopeContinuation(self, revise)
                baseline.RepeatedConfiguration().arm('APPROACH', 'admit',
                    symbolic_mode='admit', participation_mode='admit', continuation=c)
                self.assertEqual(c.results, [not revise, True, False])


if __name__ == '__main__':
    unittest.main()
