"""Particular received Others can become context of renewed ordinary initiative.

No inferred attraction or actual knowledge of the other's intention.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tests.test_h423_irregular_cultural_life import irregular
from tests.test_h122_open_ordinary_life import model
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import (drop_in_ref,history,
    _present_received_singing_history,read_personally_received_cultural_contacts)


class ReceivedOtherCulturalCourse(unittest.TestCase):
    def test_actual_hearing_changes_later_selection_not_presence_alone(self):
        outcomes=[]
        for hearing in (True,False):
            with self.subTest(hearing=hearing),TemporaryDirectory() as d:
                packets=[]
                def choose(task,p):
                    if task=='actor_attempt':
                        if p['actor']['id']=='b':
                            opts=[q for q in p.get('practical_options',[]) if q.get('operation')=='SING'
                                  and q.get('occasion_basis')=='OWN_INSPECTED_PUBLIC_TERMS']
                            packets.append(deepcopy(opts))
                            if opts and opts[0].get('personally_received_singing_contexts'):
                                return {'task':task,'practical_option_id':opts[0]['option_id']}
                    return model(task,p)
                db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(choose))
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    w=irregular();people=[adult(a,a.upper()) for a in ('a','b','c')]
                    r.ledger.initialize(w,people)
                    self.assertEqual(r.step('b',requested_action='INSPECT',object_ref='song-poster')['status'],'PERFORMED')
                    def advance(t):
                        result=r.continue_mixed_history(t,ordinary_span=100,detail_beats=1,period_processes=[])
                        self.assertEqual(result['status'],'MODELED_HISTORY_CUT_REACHED')
                    if not hearing:self.assertEqual(r.step('b',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
                    advance(4)
                    self.assertEqual(r.step('a',requested_action='SING',object_ref=drop_in_ref('evening',4))['status'],'PERFORMED')
                    received=read_personally_received_cultural_contacts(r.ledger,'b',4,5)['contacts']
                    self.assertEqual(bool(received),hearing)
                    if not hearing:self.assertEqual(r.step('b',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                    advance(20)
                    # Both have a current related opportunity and the particular
                    # Other present; only one actually received the earlier act.
                    if hearing:
                        from um_sorok_organism.constitution import actor_access
                        w=r.ledger.world()[1];actors=r.ledger.actors();b=actors['b']
                        access=actor_access(b,w)
                        p=w['ordinary_occasion_charters']['evening'];ref=drop_in_ref('evening',18)
                        self.assertTrue(_present_received_singing_history(w,b,access,p,ref))
                        for field in ('received_event_source_analytic_only','received_sensory_modalities_analytic_only','lived_affect_signs_analytic_only'):
                            severed=deepcopy(b)
                            for path in severed['evidence_paths']:
                                if received[0]['received_sign_ref'] in path.get('received_cue_refs',[]):path.pop(field,None)
                            self.assertFalse(_present_received_singing_history(w,severed,access,p,ref))
                        self.assertEqual(r.ledger.actor('b')[1],b)
                    x=r.step('b');self.assertEqual(x['attempt'],'SING' if hearing else 'WAIT')
                    self.assertEqual(x['status'],'PERFORMED')
                    self.assertTrue(packets[-1])
                    contexts=packets[-1][0].get('personally_received_singing_contexts',[])
                    self.assertEqual(bool(contexts),hearing)
                    w=r.ledger.world()[1];a=r.ledger.actor('b')[1]
                    if hearing:
                        self.assertEqual(contexts[0]['other_as_received'],'a')
                        self.assertEqual(contexts[0]['received_sign_ref'],received[0]['received_sign_ref'])
                        self.assertEqual(contexts[0]['own_experience_ref'],received[0]['own_experience_ref'])
                        self.assertEqual(len(contexts),1)
                        selected=[q['selected_received_singing_course_analytic_only'] for q in a['evidence_paths']
                                  if 'selected_received_singing_course_analytic_only' in q]
                        self.assertEqual(selected[-1]['personally_received_singing_contexts'],contexts)
                    self.assertEqual(set(history(w)[-1][drop_in_ref('evening',4)]),{'a'})
                    self.assertEqual(set(history(w)[-1].get(drop_in_ref('evening',18),{})),{'b'} if hearing else set())
                    self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
                    outcomes.append(x['attempt'])
                finally:r.close()
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap)
                finally:r.close()
        self.assertEqual(outcomes,['SING','WAIT'])


if __name__=='__main__':unittest.main()
