"""H25: exercised higher-order affect contributes to a distinct new purpose.

Actual sourcefree course adapted with credit from MINE-B BG07 material probe
(7449425944). Authored initial adult projects, controlled callbacks, one
requested comparison CARE and a prospective fictional recipient condition.
No empirical affect law, causal interpretation or live model qualification.
"""
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from um_sorok_organism.types import adult, newborn, blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.expectation_afterlife import exercised_affect_source_rows
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.constitution import materialize, compose, actor_access
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.material_conjunction import admit_authored_structural_history


class FurtherPurposeFromAffect(unittest.TestCase):
    def arm(self, db, mode, continuation=None, continuation_policy=None):
        ctl = {'stage': 'first', 'origins': {}}
        higher_formed = mode not in ('no_affect', 'independent_no_affect')
        has_source = higher_formed and mode not in ('injected', 'unexercised')
        independent = mode in ('independent', 'independent_no_affect')
        formed = mode in ('formed', 'denied') or independent

        def policy(task, p):
            stage = ctl['stage']; aid = p.get('actor', {}).get('id')
            if stage == 'reciprocal' and continuation_policy is not None:
                return continuation_policy(task,p)
            if task == 'expression':
                return {'task': task, 'surface': 'Ordinary life.'}
            if task == 'actor_attempt':
                if aid != 'worker':
                    return {'task': task, 'action': 'WAIT'}
                if stage == 'first':
                    return {'task': task, 'action': 'CARE', 'project_ids': ['duty', 'recovery']}
                if stage in ('exercise', 'continuing_care'):
                    rows = [q for q in p['practical_options'] if q.get('project_id') == 'recovery' and q['operation'] == 'CARE']
                    self.assertEqual(len(rows), 1)
                    return {'task': task, 'practical_option_id': rows[0]['option_id']}
                if stage == 'receive':
                    return {'task': task, 'action': 'REST'}
                if stage == 'new_later':
                    rows = [q for q in p['practical_options'] if q.get('project_id') == 'sustain_recovery' and q['operation'] == 'REST']
                    return {'task': task, 'practical_option_id': rows[0]['option_id']} if rows else {'task': task, 'action': 'WAIT'}
                if stage == 'feeding':
                    rows = [q for q in p['practical_options'] if q.get('project_id') == 'duty' and q['operation'] == 'FEED']
                    return {'task': task, 'practical_option_id': rows[0]['option_id']} if rows else {'task': task, 'action': 'WAIT'}
                return {'task': task, 'action': 'WAIT'}
            self.assertEqual(task, 'development')
            if aid != 'worker':
                return {'task': task, 'candidates': []}
            if stage == 'appraise':
                proposals = [{'kind': 'APPRAISE_EXPECTED_DIFFERENCE', 'expectation_ref': q['expectation_ref'],
                              'perceived_cue_ref': q['source_perceived_cue_ref'],
                              'appraisal': 'ACTOR_INTERPRETS_DISAPPOINTED' if q['expectation_ref'] == ctl['origins']['duty'] else 'ACTOR_INTERPRETS_SUPPORTED'}
                             for q in p['historically_possible_delayed_appraisals'] if q['expectation_ref'] in ctl['origins'].values()]
                self.assertEqual(len(proposals), 2)
                return {'task': task, 'candidates': proposals}
            if stage in ('first_affect', 'higher'):
                offers = p['historically_possible_activity_affects']
                if stage == 'first_affect':
                    q, = [q for q in offers if q['project_ref'] == 'duty' and q['object_affect_ref'] is None]
                    ori = 'APPROACH'; sense = 'Care alone leaves the nourishment of the child unresolved.'
                else:
                    q, = [q for q in offers if q['project_ref'] == 'recovery' and q['object_affect_ref'] == ctl['parent']]
                    if not higher_formed:
                        return {'task': task, 'candidates': []}
                    ori = 'WITHHOLD'; sense = 'The closeness I seek can conflict with getting the child fed right now.'
                return {'task': task, 'candidates': [{'kind': 'ACQUIRE_ACTIVITY_AFFECT', 'basis': q, 'affect_name': 'differentiated unease', 'personal_sense': sense, 'course_orientation': ori}]}
            if stage == 'receive':
                offers = p.get('historically_exercised_affect_sources', [])
                ctl['receive_offers'] = deepcopy(offers)
                self.assertEqual(bool(offers), has_source)
                if not formed and mode != 'forge':
                    return {'task': task, 'candidates': []}
                ex = p['experience']
                sign, = [q for q in ex['perceived_cues'] if q.get('kind') == 'performed_rest' and q.get('source_actor') == 'worker']
                basis = {'experience_ref': ex['ref'], 'cue_refs': [sign['id']],
                         'prior_episode_refs': [], 'source_form_refs': []}
                if not independent:
                    basis['prior_episode_refs'] = [offers[0]['episode_ref']]
                    basis['exercised_affect_source_ref'] = 'invented' if mode == 'forge' else offers[0]['id']
                return {'task': task, 'candidates': [{'kind': 'ADD_FORM', 'formation_basis': basis,
                        'form': {'id': 'sustain-recovery', 'kind': 'MEDIATOR',
                                 'content': 'Allow myself a separate interval of recovery when closeness and feeding pull differently.' if not independent else 'Rest can have its own place in my day.',
                                 'cues': ['rest'], 'enables': ['REST'], 'scope': {'locations': ['home']}},
                        'new_undertaking': {'id': 'sustain_recovery', 'object': 'Maintain a distinct restorative interval',
                                            'motive': 'Care and nourishment need not absorb every interval of my life.', 'means': ['REST'], 'priority': .9}}]}
            return {'task': task, 'candidates': []}

        service = ValidatingSemanticService(CallbackLLMProvider(policy))
        def runtime(): return ConstitutiveRuntime(str(db), semantic=service)
        rt = runtime()
        def actor(): return rt.ledger.actor('worker')[1]
        try:
            a = adult('worker', 'Mara')
            a['projects'] = [
                {'id': 'duty', 'object': 'keep child nourished', 'addressed_party_ref': 'child', 'means': ['CARE', 'FEED'], 'status': 'active',
                 'expected_difference': {'feature': 'availability', 'direction': 'PRESERVE', 'sign_tags': ['wait']}},
                {'id': 'recovery', 'object': 'sustain closeness with child', 'addressed_party_ref': 'child', 'means': ['CARE'], 'status': 'active',
                 'expected_difference': {'feature': 'room for myself', 'direction': 'MORE', 'sign_tags': ['wait']}}]
            w = blank_world(); w['sites']['home']['food'] = 1
            rt.ledger.initialize(w, [a, newborn('child', 'Child'), adult('other', 'Other')])
            self.assertEqual(rt.step('worker')['status'], 'PERFORMED')
            ctl['stage'] = 'quiet'
            self.assertEqual(rt.step('worker', requested_action='CARE', target='child')['status'], 'PERFORMED')
            ctl['origins'] = {e['project_id']: e['id'] for e in actor()['expectations']}
            self.assertEqual(set(ctl['origins']), {'duty', 'recovery'})
            origins = actor()['expectations']
            self.assertEqual(origins[0]['origin_event'], origins[1]['origin_event'])
            rt.step('worker'); ctl['stage'] = 'appraise'; rt.step('worker')
            ctl['stage'] = 'first_affect'; rt.step('worker')
            parent = next(e['affective_organizations'][0] for e in actor()['expectations'] if e['project_id'] == 'duty')
            ctl['parent'] = parent['id']; ctl['stage'] = 'quiet'; rt.step('worker')
            ctl['stage'] = 'higher'; rt.step('worker')
            affects = [f for e in actor()['expectations'] for f in e.get('affective_organizations', [])]
            self.assertEqual(len(affects), 1 + int(higher_formed)); self.assertEqual(affects[0], parent)
            ctl['stage'] = 'exercise'
            if mode == 'unexercised':
                ctl['stage'] = 'quiet'; self.assertEqual(rt.step('worker')['attempt'], 'WAIT')
            else:
                exercise = rt.step('worker', requested_action='CARE', target='child') if mode == 'injected' else rt.step('worker')
                self.assertEqual((exercise['attempt'], exercise['status']), ('CARE', 'PERFORMED'))
            self.assertEqual(bool(exercised_affect_source_rows(actor(), 'home', rt.ledger.world()[1]['clock']+1)), has_source)
            ctl['stage'] = 'receive'
            before = (rt.ledger.world(), rt.ledger.actors(), rt.verify()['events'])
            if mode == 'forge':
                with self.assertRaisesRegex(InvalidDevelopment, 'H01_FORMATION_UNQUALIFIED_EXERCISED_AFFECT_SOURCE'):
                    rt.step('worker')
                self.assertEqual(before, (rt.ledger.world(), rt.ledger.actors(), rt.verify()['events']))
                self.assertTrue(rt.verify()['valid']); return
            result = rt.step('worker'); self.assertEqual((result['attempt'], result['status']), ('REST', 'PERFORMED'))
            state = actor(); self.assertEqual('sustain-recovery' in state['forms'], formed)
            self.assertEqual([f for e in state['expectations'] for f in e.get('affective_organizations', [])], affects)
            if mode in ('formed', 'abstain', 'denied', 'independent'):
                now = (rt.ledger.world()[1], state['body'], rt.ledger.actor('child')[1])
                if self.matched is None: self.matched = now
                else: self.assertEqual(now, self.matched)
            if formed:
                f = state['forms']['sustain-recovery']; self.assertTrue(historical_form_standing(state, f))
                basis = f['historical_formation']
                if not independent:
                    u = basis['exercised_affect_use']; self.assertEqual(u, ctl['receive_offers'][0])
                    higher = next(y for y in affects if y['id'] == u['affect_ref'])
                    for event in (basis['event'], u['event_ref'], higher['basis']['appraisal_event_ref'], higher['origin_event_ref'], parent['origin_event_ref'], parent['basis']['origin_event_ref']):
                        sever = deepcopy(state); sever['evidence_paths'] = [x for x in sever['evidence_paths'] if x['event'] != event]
                        self.assertFalse(historical_form_standing(sever, f))
                        w = rt.ledger.world()[1]; read = compose(materialize(sever, w), actor_access(sever, w))
                        self.assertNotIn('sustain-recovery', {q['id'] for q in read.recruited})
                    broken = deepcopy(state); broken['forms']['sustain-recovery']['historical_formation'].pop('exercised_affect_use')
                    self.assertFalse(historical_form_standing(broken, broken['forms']['sustain-recovery']))
                else:
                    self.assertNotIn('exercised_affect_use', basis)
                    sever = deepcopy(state); sever['evidence_paths'] = [x for x in sever['evidence_paths'] if not x.get('selected_exercised_affect_candidates_analytic_only')]
                    self.assertTrue(historical_form_standing(sever, f))
            snapshot = (rt.ledger.world(), rt.ledger.actors()); rt.close(); rt = runtime()
            self.assertEqual(snapshot, (rt.ledger.world(), rt.ledger.actors()))
            ctl['stage'] = 'new_later'; later = rt.step('worker')
            self.assertEqual((later['attempt'], later['status']), ('REST' if formed else 'WAIT', 'PERFORMED'))
            rest_after = actor()['body']['rest']
            self.assertEqual({q['id'] for q in actor()['projects']}, {'duty', 'recovery'} | ({'sustain_recovery'} if formed else set()))
            # Prospective, independently authored particular-recipient rule.
            # No claim that the worker acquires this right from psychological history.
            if mode != 'unexercised':
                v, w = rt.ledger.world(); clock = w['clock']; ref = 'fiction:worker-child-feed'
                opening = clock+20 if mode == 'denied' else clock
                positions = ([{'id': ref+':closed', 'actor': 'worker', 'field': ref, 'value': 'closed', 'source_ref': ref,
                               'effective_from': clock, 'effective_until': opening-1}] if opening > clock else [])
                positions.append({'id': ref+':open', 'actor': 'worker', 'field': ref, 'value': 'open', 'source_ref': ref,
                                  'effective_from': opening, 'effective_until': None})
                spec = {'grade': 'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY', 'source_ref': ref, 'positions': positions,
                        'rules': [{'id': ref, 'operation': 'FEED', 'location': 'home', 'source_ref': ref, 'target_recipient_ref': 'child',
                                   'effective_from': clock, 'effective_until': None,
                                   'all_of': [{'kind': 'RECORDED_POSITION', 'field': ref, 'equals': 'open'}]}]}
                rt.ledger.seal_source(ref, 'FICTIONAL_WORLD_CONDITIONING', spec, expected_world=v)
                v, w = rt.ledger.world(); admit_authored_structural_history(w, set(rt.ledger.actors()), spec)
                rt.ledger.commit(w['id'], v, w, {}, {}, 'SOURCEFREE_AUTHORED_RECIPIENT_CONDITION', None, {'not_actor_experience': True, 'source_ref': ref})
                ctl['stage'] = 'continuing_care'
                for _ in range(5):
                    self.assertEqual((rt.step('worker')['status']), 'PERFORMED')
                before_rest = actor()['body']['rest']; ctl['stage'] = 'feeding'
                child_before = rt.ledger.actor('child')[1]['body']['nutrition']
                feed = rt.step('worker')
                self.assertEqual((feed['attempt'], feed['status']), ('FEED', 'BLOCKED' if mode == 'denied' else 'PERFORMED') if formed else ('WAIT', 'PERFORMED'))
                fed = formed and mode != 'denied'
                self.assertEqual(rt.ledger.world()[1]['sites']['home']['food'], 0 if fed else 1)
                child_after = rt.ledger.actor('child')[1]['body']['nutrition']
                self.assertGreater(child_after, child_before) if fed else self.assertLessEqual(child_after, child_before)
                print('H25 affect', mode, 'formed', formed, 'later', later['attempt'], 'rest', rest_after,
                      'pre_feed_rest', before_rest, 'feeding', feed['attempt'], feed['status'], 'food', 0 if fed else 1,
                      'child_nutrition', child_before, child_after, flush=True)
            if continuation is not None:
                ctl['stage']='reciprocal'
                continuation(rt, runtime)
            self.assertTrue(rt.verify()['valid'])
        finally:
            rt.close()

    def test_arms(self):
        self.matched = None
        with tempfile.TemporaryDirectory() as d:
            for i, mode in enumerate(('formed', 'abstain', 'injected', 'no_affect', 'unexercised', 'independent', 'independent_no_affect', 'denied', 'forge')):
                with self.subTest(mode=mode): self.arm(Path(d)/f'{i}.db', mode)


if __name__ == '__main__': unittest.main()
