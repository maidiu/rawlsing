import tempfile,unittest
from pathlib import Path
from test_h42_m2_dependent_care import fixture,do
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.dependent_care import active_grant
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
class Selector(unittest.TestCase):
    def test_independent_offer_and_response(self):
        for response in ('ACCEPT_DEPENDENT_CARE','DECLINE_DEPENDENT_CARE','WAIT'):
            with self.subTest(response=response),tempfile.TemporaryDirectory() as d:
                seen=[];state={'op':'OFFER_DEPENDENT_CARE'}
                def model(task,p):
                    if task=='actor_attempt':
                        q=[x for x in p['practical_options'] if x['operation']==state['op']];seen.append(q)
                        if q and state['op']!='WAIT':return {'task':task,'practical_option_id':q[0]['option_id']}
                        return {'task':task,'action':'WAIT'}
                    if task=='development':return {'task':task,'candidates':[]}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    raise AssertionError(task)
                r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,people=fixture()
                    for i,partner,means in [(2,'neighbor',['OFFER_DEPENDENT_CARE']),(1,'mother',['ACCEPT_DEPENDENT_CARE','DECLINE_DEPENDENT_CARE'])]:
                        people[i]['projects'].append({'id':'arrangement','object':'situated childcare','means':means,'status':'active','dependent_care_program_ref':'nursery','dependent_care_child_ref':'nadia','dependent_care_partner_ref':partner})
                    r.ledger.initialize(w,people);do(r,'mother','CARRY_CHILD','nadia','workshop')
                    x=r.step('mother');self.assertEqual(x['attempt'],'OFFER_DEPENDENT_CARE');self.assertEqual(x['status'],'PERFORMED');self.assertTrue(seen[-1])
                    state['op']=response;x=r.step('neighbor');self.assertEqual(x['attempt'],response)
                    self.assertEqual(active_grant(r.ledger.world()[1],'neighbor','nadia') is not None,response=='ACCEPT_DEPENDENT_CARE')
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
if __name__=='__main__':unittest.main()
