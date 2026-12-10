"""H115/H120 detached owner join: apply both birth and ledger-beat patches."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import newborn
from um_sorok_organism.historical_parent_bridge import BIRTH_BODY_MODEL_POLICY, birth_from_gestational_course
from um_sorok_organism.storage import Conflict
from um_sorok_organism.semantics import (
    CallbackLLMProvider,ValidatingSemanticService,HeuristicSemanticProvider)
from tests.test_existing_family_continuity_r62 import packet,pathway

class BirthBridge(unittest.TestCase):
    def arm(self,mode):
        fallback=HeuristicSemanticProvider()
        def model(task,p):
            if task=='family_pathway_selection':return {'task':task,'pathway_id':'retained'}
            if task=='actor_attempt':return {'task':task,'action':'WAIT'}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='development':return {'task':task,'candidates':[]}
            return fallback.propose(task,p)
        svc=ValidatingSemanticService(CallbackLLMProvider(model))
        with TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=svc)
            try:
                r.initialize_antecedent_adult('mother','Mother',packet('mother'),
                    other_adults=[('father','Father',packet('father'))])
                p=pathway();p['birth_clock']=9
                if mode!='none':
                    p['gestational_birth_model']={'policy':BIRTH_BODY_MODEL_POLICY,'source_ref':'authored-fictional-reserve',
                        'reference_maternal_nutrition':.95,'sensitivity':.5,'maximum_reduction':.2}
                if mode=='malformed':
                    p['gestational_birth_model']['maximum_reduction']=True
                    with self.assertRaisesRegex(ValueError,'FAMILY_INVALID_BIRTH_BODY_MODEL'):
                        r.register_family_pathways('mother',[p])
                    return
                sid=r.register_family_pathways('mother',[p])['source_seal_id']
                r.step('father',requested_action='CARE',target='mother')
                r.step('mother',requested_action='EAT' if mode=='nourished' else 'WAIT')
                r.select_family_intersection(sid)
                r.step('father',requested_action='CARE',target='mother')
                r.admit_family_conception()
                if mode=='gap':r.cue(kind='ordinary_contact',description='An objective sign only.')
                r.background(9-r.ledger.world()[1]['clock'])
                v,w=r.ledger.world();source,sha=r._family_source(sid)
                child,family=birth_from_gestational_course(w,source,sha,r.ledger.events())
                context=family['birth']['gestational_context']
                baseline=newborn('nadia','Nadia')
                self.assertEqual({k:v for k,v in child.items() if k!='body'},
                                 {k:v for k,v in baseline.items() if k!='body'})
                self.assertEqual({k:v for k,v in child['body'].items() if k!='nutrition'},
                                 {k:v for k,v in baseline['body'].items() if k!='nutrition'})
                if mode in ('none','gap'):
                    self.assertEqual(child,baseline)
                    self.assertEqual(context['model_status'],'NO_DECLARED_BODY_MODEL' if mode=='none' else 'WITHHELD_INCOMPLETE_MODELED_COVERAGE')
                else:self.assertEqual(context['model_status'],'APPLIED_DECLARED_SOURCEFREE_ENDPOINT_APPROXIMATION')
                forged=deepcopy(child);forged['body']['nutrition']=.01
                snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                with self.assertRaises(Conflict):
                    r._admit_family_actor(v,deepcopy(w),forged,deepcopy(family),'FAMILY_CHILD_BORN',sid,sha)
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap)
                r.realize_family_birth()
                self.assertEqual(r.ledger.actor('nadia')[1],child)
                self.assertEqual(r.ledger.world()[1]['family_genesis'],family)
                self.assertTrue(r.verify()['valid'])
                return child['body']['nutrition']
            finally:r.close()
    def test_actual_conditional_birth_and_unknown(self):
        lower=self.arm('lower');higher=self.arm('nourished')
        self.assertGreater(higher,lower)
        for mode in ('none','gap','malformed'):
            with self.subTest(mode=mode):self.arm(mode)
