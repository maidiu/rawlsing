"""Existing acquired personal meaning can be selected or left unexercised."""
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
    _received_singing_memory_alternatives,_present_received_singing_history)
from um_sorok_organism.constitution import actor_access


class CulturalMeaningRecurrence(unittest.TestCase):
    def test_same_received_act_and_current_opportunity_distinct_meaning_and_choice(self):
        for memory,exercise in ((False,False),(True,False),(True,True)):
            with self.subTest(memory=memory,exercise=exercise),TemporaryDirectory() as d:
                packet=[]
                def choose(task,p):
                    if task=='development' and p['actor']['id']=='b' and memory:
                        # The existing model offer is actor-local, not a
                        # memory manufactured from an analyst's world roster.
                        offers=p.get('historically_possible_received_event_memories',[])
                        if p.get('experience',{}).get('clock')==5 and offers:
                            ref=offers[0]['received_event_memory_ref']
                            return {'task':task,'candidates':[{'kind':'MEMORY','received_event_memory_ref':ref,
                                'content':'That unexpectedly lively singing stayed with me.',
                                'cue_terms':['sing']}]}
                    if task=='actor_attempt' and p['actor']['id']=='b':
                        options=[q for q in p.get('practical_options',[]) if q.get('received_singing_memory_choice')]
                        packet.append(deepcopy(options))
                        if options and exercise:return {'task':task,'practical_option_id':options[0]['option_id']}
                    return model(task,p)
                r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(choose)))
                try:
                    r.ledger.initialize(irregular(),[adult(a,a.upper()) for a in ('a','b','c')])
                    self.assertEqual(r.step('b',requested_action='INSPECT',object_ref='song-poster')['status'],'PERFORMED')
                    def advance(t):
                        self.assertEqual(r.continue_mixed_history(t,ordinary_span=100,detail_beats=1,
                            period_processes=[])['status'],'MODELED_HISTORY_CUT_REACHED')
                    advance(4)
                    self.assertEqual(r.step('a',requested_action='SING',object_ref=drop_in_ref('evening',4))['status'],'PERFORMED')
                    advance(20);w=r.ledger.world()[1];b=r.ledger.actor('b')[1]
                    contexts=_present_received_singing_history(w,b,actor_access(b,w),
                        w['ordinary_occasion_charters']['evening'],drop_in_ref('evening',18))
                    self.assertEqual(len(contexts),1)
                    base={'option_id':'synthetic-read-only-base','world_request':{'operation':'SING','addressed_party_ref':None,'material_object_ref':drop_in_ref('evening',18)}}
                    variants=_received_singing_memory_alternatives(b,base,contexts,20)
                    self.assertEqual(bool(variants),memory)
                    if memory:
                        self.assertEqual(variants[0]['world_request'],base['world_request'])
                        for mode in ('inaccessible','forged_content','foreign_source'):
                            bad=deepcopy(b);m=next(m for m in bad['memories'] if m['id']==variants[0]['received_singing_memory_choice']['memory_ref'])
                            if mode=='inaccessible':m['status']='INACCESSIBLE'
                            elif mode=='forged_content':m['content']='An unrelated new story.'
                            else:m['received_event_memory']['source_actor']='c'
                            self.assertFalse(_received_singing_memory_alternatives(bad,base,contexts,20))
                    result=r.step('b');self.assertEqual(result['attempt'],'SING' if exercise else 'WAIT')
                    self.assertEqual(result['status'],'PERFORMED')
                    self.assertEqual(bool(packet[-1]),memory)
                    b=r.ledger.actor('b')[1];w=r.ledger.world()[1]
                    selected=[q['selected_received_singing_course_analytic_only'] for q in b['evidence_paths']
                        if q.get('selected_received_singing_course_analytic_only',{}).get('received_singing_memory_choice')]
                    self.assertEqual(bool(selected),exercise)
                    if exercise:
                        self.assertEqual(selected[-1]['received_singing_memory_choice'],packet[-1][0]['received_singing_memory_choice'])
                        self.assertEqual(set(history(w)[-1][drop_in_ref('evening',18)]),{'b'})
                    else:self.assertNotIn(drop_in_ref('evening',18),history(w)[-1])
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()


if __name__=='__main__':unittest.main()
