from pathlib import Path
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from test_h47_m2_bodily_livelihood import exposed_household
class Selector(unittest.TestCase):
    def test_actual_named_support_selection_or_no_selection(self):
        for choose,stock in ((True,1),(False,1),(True,0)):
            with self.subTest(choose=choose,stock=stock),tempfile.TemporaryDirectory() as d:
                seen=[]
                def model(task,p):
                    if task=='actor_attempt':
                        q=[x for x in p['practical_options'] if x['operation']=='USE_BODILY_SUPPORT'];seen.append(q)
                        if choose and q:return {'task':task,'practical_option_id':q[0]['option_id']}
                        return {'task':task,'action':'WAIT'}
                    if task=='development':return {'task':task,'candidates':[]}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    raise AssertionError(task)
                r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,people=exposed_household(protection=0,recovery=stock)
                    people[0]['projects'].append({'id':'health','object':'maintain bodily capacity','means':['USE_BODILY_SUPPORT'],'bodily_support_ref':'recovery-resource','status':'active'})
                    r.ledger.initialize(w,people)
                    self.assertEqual(r.step('father',requested_action='WORK')['status'],'PERFORMED')
                    if choose:
                        with self.assertRaisesRegex(ValueError,'BODILY_SUPPORT_CANNOT_BE_EXTERNALLY_REBOUND'):r.plan('father',object_ref='false')
                    x=r.step('father');self.assertTrue(seen[-1]);self.assertEqual(x['attempt'],'USE_BODILY_SUPPORT' if choose else 'WAIT')
                    self.assertEqual(x['status'],'BLOCKED' if choose and not stock else 'PERFORMED')
                    self.assertEqual(r.ledger.actor('father')[1]['body']['illness'],0. if choose and stock else .5)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
if __name__=='__main__':unittest.main()
