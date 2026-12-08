"""H53 actual committed pending care opportunity, not forced fulfillment."""
import tempfile,unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.continuity_clock import next_discontinuity,pending_opportunity_consumed

def service():
    def callback(task,p):
        if task=='actor_attempt':return {'task':task,'action':'WAIT'}
        if task=='development':return {'task':task,'candidates':[]}
        if task=='expression':return {'task':task,'surface':'Ordinary life.'}
        raise RuntimeError(task)
    return ValidatingSemanticService(CallbackLLMProvider(callback))

class PendingContinuation(unittest.TestCase):
    def test_actual_pending_opportunity_survives_cold_time(self):
        with tempfile.TemporaryDirectory() as d:
            db=str(Path(d)/'w')
            r=ConstitutiveRuntime(db,semantic=service())
            try:
                r.ledger.initialize(blank_world(),[adult('a','A'),adult('b','B')])
                # Explicitly authored fixture pledge; subsequent acts independent.
                x=r.step('a',requested_action='PLEDGE_CARE',target='b')
                self.assertEqual(x['status'],'PERFORMED')
                w=r.ledger.world()[1];source=w['scheduled_obligations'][0]
                due=source['due_clock'];ref=source['id']
                first=r.continue_mixed_history(due,ordinary_span=30,detail_beats=1)
                self.assertEqual(first['actual_modeled_clock'],due)
                before=r.ledger.world()[1]
                boundary=next_discontinuity(before,r.ledger.actors(),1)
                self.assertEqual((boundary['kind'],boundary['source_ref']),('OBLIGATION_DUE',ref))
                result=r.continue_mixed_history(due+1,ordinary_span=30,detail_beats=1)
                self.assertEqual(result['status'],'MODELED_HISTORY_CUT_REACHED')
                w=r.ledger.world()[1];row=w['scheduled_obligations'][0]
                self.assertEqual(row['status'],'PENDING')
                self.assertEqual(len(row['opportunity_history']),1)
                self.assertEqual(row['opportunity_history'][0]['attempted_operation'],'WAIT')
                tail=r.ledger.latest_event()
                actual={'actor':'a','attempted_operation':'WAIT','high_resolution_actor_event':tail['id']}
                self.assertTrue(pending_opportunity_consumed(w,boundary,actual,tail))
                for field,value in [('id','forged'),('actor_id','b'),('clock',due)]:
                    bad=deepcopy(tail);bad[field]=value
                    self.assertFalse(pending_opportunity_consumed(w,boundary,actual,bad))
                bad=deepcopy(w);bad['scheduled_obligations'][0]['opportunity_history'].append(deepcopy(row['opportunity_history'][0]))
                self.assertFalse(pending_opportunity_consumed(bad,boundary,actual,tail))
                prefix=r.ledger.events();self.assertTrue(r.verify()['valid'])
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=service())
            try:
                self.assertEqual(r.ledger.events(),prefix)
                x=r.continue_mixed_history(due+12,ordinary_span=30,detail_beats=1)
                self.assertEqual(x['status'],'MODELED_HISTORY_CUT_REACHED')
                row=r.ledger.world()[1]['scheduled_obligations'][0]
                self.assertEqual(row['status'],'PENDING')
                self.assertEqual([q['clock'] for q in row['opportunity_history']],[due+1,due+9])
                self.assertEqual([q['attempted_operation'] for q in row['opportunity_history']],['WAIT','WAIT'])
                self.assertEqual(r.ledger.events()[:len(prefix)],prefix)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
