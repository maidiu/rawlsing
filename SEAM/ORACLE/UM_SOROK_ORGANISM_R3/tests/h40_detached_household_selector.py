import tempfile,unittest
from pathlib import Path
from test_h40_m2_household_reproduction import household_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
class Selector(unittest.TestCase):
    def test_actual_actor_selected_or_not_selected_contribution(self):
        for select in (True,False):
            with self.subTest(select=select),tempfile.TemporaryDirectory() as d:
                seen=[]
                def model(task,p):
                    if task=='actor_attempt':
                        q=[x for x in p['practical_options'] if x['operation']=='CONTRIBUTE_HOUSEHOLD_CASH'];seen.append(q)
                        if q and select:return {'task':task,'practical_option_id':q[0]['option_id']}
                        return {'task':task,'action':'WAIT'}
                    if task=='development':return {'task':task,'candidates':[]}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    raise AssertionError(task)
                r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,people=household_world();people[2]['projects'].append({'id':'household-provision','object':'support household','means':['CONTRIBUTE_HOUSEHOLD_CASH'],'household_ref':'household','status':'active'})
                    r.ledger.initialize(w,people);x=r.step('mother');self.assertTrue(seen[-1]);self.assertEqual(x['attempt'],'CONTRIBUTE_HOUSEHOLD_CASH' if select else 'WAIT')
                    self.assertEqual(r.ledger.world()[1]['accounts']['household-purse'],.25 if select else 0.)
                    self.assertEqual(r.ledger.world()[1]['accounts']['mother'],.75 if select else 1.)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
if __name__=='__main__':unittest.main()
