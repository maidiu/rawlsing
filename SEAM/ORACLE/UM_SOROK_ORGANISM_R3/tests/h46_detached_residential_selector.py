from pathlib import Path
import tempfile,unittest
from test_h46_m2_residential_continuity import housing_world
from test_h40_m2_household_reproduction import act
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.residential_tenure import residence_entry_allowed
class Selector(unittest.TestCase):
    def test_actual_choice_vs_nonselection_and_unfunded_world(self):
        for choose,fund in ((True,True),(False,True),(True,False)):
            with self.subTest(choose=choose,fund=fund),tempfile.TemporaryDirectory() as d:
                seen=[]
                def model(task,p):
                    if task=='actor_attempt':
                        q=[x for x in p['practical_options'] if x['operation']=='TAKE_RESIDENCE'];seen.append(q)
                        if q and choose:return {'task':task,'practical_option_id':q[0]['option_id']}
                        return {'task':task,'action':'WAIT'}
                    if task=='development':return {'task':task,'candidates':[]}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    raise AssertionError(task)
                r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,people=housing_world();people[0]['projects'].append({'id':'housing','object':'secure household residence','means':['TAKE_RESIDENCE'],'residential_tenure_ref':'home-tenure','status':'active'})
                    r.ledger.initialize(w,people)
                    if fund:self.assertEqual(act(r,'mother','CONTRIBUTE_HOUSEHOLD_CASH')['status'],'PERFORMED')
                    with self.assertRaisesRegex(ValueError,'RESIDENCE_COURSE_CANNOT_BE_EXTERNALLY_REBOUND') if choose else __import__('contextlib').nullcontext():
                        if choose:r.plan('father',object_ref='other')
                    x=r.step('father');self.assertTrue(seen[-1]);self.assertEqual(x['attempt'],'TAKE_RESIDENCE' if choose else 'WAIT');self.assertEqual(x['status'],'PERFORMED' if fund or not choose else 'BLOCKED')
                    self.assertEqual(residence_entry_allowed(r.ledger.world()[1],'visitor','home'),choose and fund);self.assertTrue(r.verify()['valid'])
                finally:r.close()
if __name__=='__main__':unittest.main()
