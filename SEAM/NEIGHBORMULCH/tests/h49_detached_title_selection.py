from pathlib import Path
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.material_succession import OFFER,ACCEPT,DECLINE,title_state
from test_h49_m2_title_succession import fixture
from test_h43_m2_produced_cultural_life import produced,FORM
class NativeSelection(unittest.TestCase):
    def test_separately_selected_offer_accept_decline_and_wait(self):
        for op in (ACCEPT,DECLINE,'WAIT'):
            with self.subTest(op=op),tempfile.TemporaryDirectory() as d:
                selections={};seen={}
                def model(task,p):
                    if task=='actor_attempt':
                        who=p['actor']['id'];seen[who]=p['practical_options'];want=selections.get(who,'WAIT')
                        for q in p['practical_options']:
                            if q['operation']==want and q.get('world_request',{}).get('addressed_party_ref')==('neighbor' if who=='father' else 'father'):
                                return {'task':task,'practical_option_id':q['option_id']}
                        return {'task':task,'action':'WAIT'}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    if task=='development':return {'task':task,'candidates':[]}
                    raise AssertionError(task)
                r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,people=fixture();r.ledger.initialize(w,people);r.step('father',requested_action='MAKE_OBJECT',object_ref=FORM);ref=produced(r)
                    selections['father']=OFFER
                    with self.assertRaisesRegex(ValueError,'ARTIFACT_CUSTODY_CANNOT_BE_EXTERNALLY_REBOUND'):r.plan('father',object_ref='forged')
                    x=r.step('father');self.assertEqual(x['attempt'],OFFER);self.assertEqual(x['status'],'PERFORMED')
                    selections['neighbor']=op
                    # Unaddressed bystander cannot select the recipient's private agreement.
                    from um_sorok_organism.constitution import actor_access
                    w=r.ledger.world()[1];a=actor_access(r.ledger.actor('mother')[1],w)
                    self.assertFalse(any(c.get('kind')=='addressed_object_title_offer' or c.get('operation')==ACCEPT for c in a.cues))
                    x=r.step('neighbor');self.assertEqual(x['attempt'],op);self.assertEqual(x['status'],'PERFORMED')
                    available=[q for q in seen['neighbor'] if q['operation']==ACCEPT];self.assertEqual(len(available),1)
                    self.assertEqual(available[0]['offered_price'],.25)
                    w=r.ledger.world()[1];self.assertEqual(title_state(w,w['material_objects'][ref])['owner'],'neighbor' if op==ACCEPT else 'workshop_steward')
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
if __name__=='__main__':unittest.main()
