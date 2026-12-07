"""Detached M1 consumer, not an owner-adopted patch."""
import tempfile,unittest
from pathlib import Path
from test_h39_m2_dependent_mobility import mobility_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
class Selector(unittest.TestCase):
    def test_actual_selected_care_travel_and_recipient_not_coauthor(self):
        for select in (True,False):
            with self.subTest(select=select),tempfile.TemporaryDirectory() as d:
                packets=[]
                def cb(task,p):
                    if task=='actor_attempt':
                        options=[x for x in p['practical_options'] if x['operation']=='CARRY_CHILD'];packets.append(options)
                        if select and options:return {'task':task,'practical_option_id':options[0]['option_id']}
                        return {'task':task,'action':'WAIT'}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    if task=='development':return {'task':task,'candidates':[]}
                    raise AssertionError(task)
                r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
                try:
                    w,people=mobility_world();people[2]['location']='workshop';people[2]['projects'][1]['means'].append('CARRY_CHILD');r.ledger.initialize(w,people)
                    r.step('mother',requested_action='REST');r.step('mother',requested_action='MOVE',object_ref='home')
                    x=r.step('mother');self.assertTrue(packets[-1]);self.assertEqual(x['attempt'],'CARRY_CHILD' if select else 'WAIT')
                    self.assertEqual(r.ledger.world()[1]['positions']['nadia'],'workshop' if select else 'home')
                    self.assertFalse(any(e['actor']=='nadia' and e['action']=='CARRY_CHILD' for e in r.ledger.world()[1]['public_history']))
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
if __name__=='__main__':unittest.main()
