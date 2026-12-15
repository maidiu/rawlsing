"""A preexisting ordinary object is open to actual, bodily qualified later use."""
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import unittest
from tests.test_h137_originary_world import setting
from tests.test_h122_open_ordinary_life import model
from um_sorok_organism.originary_world import prepare_originary_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.material_objects import (OPEN_EXPLORATION_POLICY,ordinary_object_state,ordinary_object_options)
from um_sorok_organism.organism import eligible
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService

class OpenMaterialExploration(unittest.TestCase):
    def test_not_prenamed_not_prequalified_bodily_change_enables_use(self):
        s=setting();h=s['ordinary_objects']['tile']['ordinary_handling']
        h.update(participants=[],handling_policy=OPEN_EXPLORATION_POLICY)
        initial=prepare_originary_world('w1',s,list(s['adult_locations']))
        self.assertNotIn('nadia',str(initial['material_objects']))
        # Native physical-owner fixture, not an originary admission: H147
        # separately proves actual birth through the existing source seal.
        w=blank_world();w['sites']['garden']=deepcopy(initial['sites']['garden'])
        w['material_objects']=deepcopy(initial['material_objects'])
        people=[adult(a,a.title(),s['adult_locations'][a]) for a in s['adult_locations']]
        people.append(newborn('nadia','Nadia','garden'))
        with TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
            try:
                # The native owner validates actual initialized positions. The
                # H147 combined witness additionally exercises later birth.
                r.ledger.initialize(w,people)
                a=r.ledger.actor('nadia')[1]
                self.assertFalse(eligible(a['body'],'TURN_OBJECT')[0])
                before=r.ledger.world()[1]
                self.assertEqual(ordinary_object_options(before,before['material_objects']['tile'],'invented','garden'),[])
                for _ in range(4):
                    self.assertEqual(r.step('nadia',requested_action='PRACTICE')['status'],'PERFORMED')
                self.assertTrue(eligible(r.ledger.actor('nadia')[1]['body'],'TURN_OBJECT')[0])
                self.assertEqual(r.step('nadia',requested_action='TURN_OBJECT',object_ref='tile')['status'],'PERFORMED')
                w=r.ledger.world()[1];obj=w['material_objects']['tile']
                self.assertEqual(ordinary_object_state(w,obj)['face'],1)
                self.assertEqual(obj['ordinary_handling_history'][0]['participant'],'nadia')
                self.assertFalse(obj['ordinary_handling']['participants'])
                self.assertEqual(obj['owner'],'community')
                bad=deepcopy(w);bad['material_objects']['tile']['ordinary_handling']['participants']=['nadia']
                with self.assertRaises(ValueError):ordinary_object_state(bad,bad['material_objects']['tile'])
                self.assertTrue(r.verify()['valid'])
            finally:r.close()


class ActorSelectedContinuingExploration(unittest.TestCase):
    def test_no_formed_motive_required_for_repeated_bodily_and_material_activity(self):
        s=setting();s['ordinary_objects']['tile']['ordinary_handling'].update(
            participants=[],handling_policy=OPEN_EXPLORATION_POLICY)
        initial=prepare_originary_world('w1',s,list(s['adult_locations']))
        w=blank_world();w['sites']['garden']=deepcopy(initial['sites']['garden'])
        w['material_objects']=deepcopy(initial['material_objects'])
        people=[adult(a,a.title(),s['adult_locations'][a]) for a in s['adult_locations']]
        people.append(newborn('nadia','Nadia','garden'))
        state={'stage':'practice','offers':[]}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary activity.'}
            if task=='development':return {'task':task,'candidates':[]}
            if task!='actor_attempt':raise AssertionError(task)
            if p['actor']['id']!='nadia':return {'task':task,'action':'WAIT'}
            op='PRACTICE' if state['stage']=='practice' else 'TURN_OBJECT'
            rows=[q for q in p['practical_options'] if q['operation']==op and q.get('project_id') is None]
            if op=='TURN_OBJECT':rows=[q for q in rows if q['world_request'].get('material_object_ref')=='tile']
            else:rows=[q for q in rows if not q['world_request'].get('material_object_ref')]
            self.assertEqual(len(rows),1)
            state['offers'].append(deepcopy(p['options']))
            return {'task':task,'practical_option_id':rows[0]['option_id']}
        semantic=ValidatingSemanticService(CallbackLLMProvider(policy))
        with TemporaryDirectory() as d:
            db=Path(d)/'life';r=ConstitutiveRuntime(str(db),semantic=semantic)
            try:
                r.ledger.initialize(w,people)
                from um_sorok_organism.mediated_efficacy import prior_unpurposed_bodily_exploration
                from um_sorok_organism.constitution import materialize,actor_access,compose
                self.assertFalse(eligible(r.ledger.actor('nadia')[1]['body'],'TURN_OBJECT')[0])
                for _ in range(4):
                    self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                a=r.ledger.actor('nadia')[1];w=r.ledger.world()[1]
                self.assertFalse(a['forms']);self.assertFalse(a['projects']);self.assertFalse(a['possible_ends'])
                self.assertTrue(eligible(a['body'],'TURN_OBJECT')[0])
                for packet in state['offers'][1:]:
                    q=next(o for o in packet if o['action']=='PRACTICE')
                    self.assertIn(q['opportunity'],('HISTORICALLY_EXERCISED_POSSIBILITY','RENEWED_EXPLORATION_NOT_ACQUIRED_PURPOSE'))
                    self.assertIn('ACTUALLY_EXERCISED_PREPROJECT_BODY',q['basis'])
                    self.assertTrue(q['prior_exploration_receipt']['not_a_motive_or_new_means_or_world_permission'])
                self.assertTrue(prior_unpurposed_bodily_exploration(a,'garden',w['clock']))
                cut=deepcopy(a);cut['evidence_paths']=[]
                self.assertFalse(prior_unpurposed_bodily_exploration(cut,'garden',w['clock']))
                options=compose(materialize(cut,w),actor_access(cut,w)).candidate_actions
                # Removing the elected path withdraws only its particular warrant.
                # An independent exercised repertoire can still remain.
                self.assertFalse(any(q.get('prior_exploration_receipt') for q in options if q['action']=='PRACTICE'))
                self.assertFalse(any('ACTUALLY_EXERCISED_PREPROJECT_BODY' in q.get('basis',[]) for q in options if q['action']=='PRACTICE'))
                cut=deepcopy(a);cut['body']['rest']=.01
                options=compose(materialize(cut,w),actor_access(cut,w)).candidate_actions
                self.assertFalse(any(q['action']=='PRACTICE' for q in options))
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=semantic)
            try:
                state['stage']='material'
                self.assertEqual(r.step('nadia')['status'],'PERFORMED')
                w=r.ledger.world()[1];obj=w['material_objects']['tile']
                self.assertEqual(ordinary_object_state(w,obj)['face'],1)
                self.assertEqual(obj['ordinary_handling_history'][0]['participant'],'nadia')
                a=r.ledger.actor('nadia')[1]
                self.assertFalse(a['projects']);self.assertFalse(a['forms'])
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
