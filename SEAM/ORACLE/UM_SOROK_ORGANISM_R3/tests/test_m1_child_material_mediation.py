"""Controlled native child life through R28 lowering; not live-model evidence."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from modern_generation_port_r28 import (current_historical_form_exercises,
    receipt_construct_candidate, symbolic_participation_candidate)
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult, newborn
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.historical_formation import historical_form_standing, world_qualified_formation_view
from um_sorok_organism.slow_recurrence import world_material_symbolic_participation_standing
from test_h129_native_ordinary_material_sense import habitat


class ChildMaterialMediation(unittest.TestCase):
    def arm(self, mode):
        stage = {'name': 'root'}
        seen = {}
        root, mediator, descendant = 'child-surface-interest', 'child-received-rhythm', 'child-rest-significance'

        def callback(task, p):
            aid, name = p.get('actor', {}).get('id'), stage['name']
            if task == 'expression':
                return {'task': task, 'surface': 'An ordinary moment.'}
            if task == 'actor_attempt':
                if aid == 'a':
                    return {'task': task, 'action': 'SING' if name == 'mediate' else 'WAIT'}
                if name in ('root', 'exercise'):
                    options = [q for q in p['practical_options'] if q.get('operation') == 'ORIENT'
                               and q.get('grounds_status') == 'ACTOR_ACCESSIBLE_AMBIENT_ORIENTATION'
                               and q.get('modality') == 'visual']
                    option, = options
                    choice = {'task': task, 'practical_option_id': option['option_id']}
                    if name == 'exercise':
                        (actual, use), = current_historical_form_exercises(p, aid, options, root)
                        self.assertEqual(actual, option)
                        if mode != 'omit':
                            choice['historical_form_exercise_ref'] = use['id']
                    return choice
                if name == 'probe':
                    selected = any(o['action'] == 'REST' and descendant in o.get('basis', [])
                                   for o in p['options'])
                    seen['recruited'] = selected
                    return {'task': task, 'action': 'REST' if selected else 'WAIT'}
                return {'task': task, 'action': 'REST'}
            if task != 'development' or aid != 'child':
                return {'task': task, 'candidates': []}
            if name == 'root':
                rule = {'receipt_construct': 'MATERIAL_ORIENTATION_FORM', 'match': {},
                        'augment': {'form': {'id': root, 'content': 'The surface draws renewed exploration.',
                                             'cues': ['performed_orient'], 'access': 'tacit'},
                                    'polarity': 'APPROACH'}}
            elif name == 'mediate':
                rule = {'receipt_construct': 'RECEIVED_ORDINARY_MEDIATION_FORM',
                        'match': {'source_form_ref': root, 'sign_kind': 'performed_sing', 'source_actor': 'a'},
                        'augment': {'form': {'id': mediator, 'content': 'Heard rhythm can solicit exploration.',
                                             'cues': ['performed_sing'], 'access': 'tacit'},
                                    'relation': 'RECRUITS'}}
            elif name == 'receive':
                offers = [q for q in p.get('historically_possible_symbolic_participations', [])
                          if q.get('target_ref') == root and q.get('mediator_ref') == mediator]
                seen['offers'] = deepcopy(offers)
                if mode == 'omit':
                    self.assertFalse(offers)
                else:
                    offer, = offers
                    self.assertEqual((offer['source_operation'], offer['receiving_operation']), ('ORIENT', 'REST'))
                    if mode == 'admit':
                        c = symbolic_participation_candidate(offer, {
                            'form': {'id': descendant, 'content': 'Rest carries significance of the explored rhythm.',
                                     'access': 'tacit'}, 'polarities': ['APPROACH', 'WITHHOLD']}, p)
                        self.assertIsNotNone(c)
                        return {'task': task, 'candidates': [c]}
                return {'task': task, 'candidates': []}
            else:
                return {'task': task, 'candidates': []}
            c = receipt_construct_candidate(rule, p)
            self.assertIsNotNone(c)
            return {'task': task, 'candidates': [c]}

        service = ValidatingSemanticService(CallbackLLMProvider(callback))
        with TemporaryDirectory() as directory:
            db = Path(directory) / 'life'
            r = ConstitutiveRuntime(str(db), semantic=service)
            try:
                mother = adult('a', 'A')
                mother['forms']['ordinary-song'] = {
                    'id': 'ordinary-song', 'actor': 'a', 'kind': 'PRACTICE',
                    'content': 'Fictional incumbent singing practice', 'enables': ['SING'],
                    'origin': ['sourcefree-fictional-adult-fixture'], 'cues': [],
                    'always_recruitable': True, 'scope': {'locations': ['home']},
                    'access': 'tacit', 'lifecycle': 'ACTIVE', 'strength': .5}
                r.ledger.initialize(habitat(), [mother, newborn('child', 'Nadia')])
                r.register_sourcefree_recursive_encounter_paths({
                    'grade': 'SOURCEFREE_TEST_ONLY', 'source_ref': 'child-material-mediation-court',
                    'paths': [{'observer': x, 'source_actor': y, 'location': 'home',
                               'from_clock': 0, 'through_clock': 12, 'hearing': True,
                               'sound_path': 'audible', 'visual': True, 'light': 'lit',
                               'sightline': 'unobstructed', 'facing': 'source'}
                              for x, y in [('child', 'a'), ('a', 'child')]]})
                self.assertEqual(r.step('child')['status'], 'PERFORMED')
                self.assertIn(root, r.ledger.actor('child')[1]['forms'])
                for name, actor in [('mediate', 'a'), ('exercise', 'child'), ('receive', 'child')]:
                    stage['name'] = name
                    self.assertEqual(r.step(actor)['status'], 'PERFORMED', name)
                a, w = r.ledger.actor('child')[1], r.ledger.world()[1]
                self.assertIn(mediator, a['forms'])
                self.assertEqual(a['body']['language'], 0.)
                self.assertGreater(a['body']['nutrition'], 0.)
                self.assertFalse(a['projects'])
                self.assertEqual(descendant in a['forms'], mode == 'admit')
                if mode == 'admit':
                    f = a['forms'][descendant]
                    offer, = seen['offers']
                    self.assertTrue(world_material_symbolic_participation_standing(w, a, offer))
                    self.assertTrue(historical_form_standing(world_qualified_formation_view(w, a), f))
                    origin, source = offer['ordinary_lived_target_origin'], offer['historical_mediation_source']
                    for sign in (origin['own_sign_ref'], source['received_sign_ref'], *offer['current_sign_refs']):
                        cut = deepcopy(w)
                        cut['public_history'] = [p for p in cut['public_history']
                                                 if p.get('primary_occurrence_cue_ref') != sign]
                        self.assertLess(len(cut['public_history']), len(w['public_history']))
                        self.assertFalse(world_material_symbolic_participation_standing(cut, a, offer))
                self.assertTrue(r.verify()['valid'])
                snap = (w, r.ledger.actors())
            finally:
                r.close()
            r = ConstitutiveRuntime(str(db), semantic=service)
            try:
                self.assertEqual((r.ledger.world()[1], r.ledger.actors()), snap)
                stage['name'] = 'probe'
                r.step('child')
                self.assertEqual(seen['recruited'], mode == 'admit')
                self.assertTrue(r.verify()['valid'])
            finally:
                r.close()

    def test_admit_decline_and_omit(self):
        for mode in ('admit', 'decline', 'omit'):
            with self.subTest(mode=mode):
                self.arm(mode)
