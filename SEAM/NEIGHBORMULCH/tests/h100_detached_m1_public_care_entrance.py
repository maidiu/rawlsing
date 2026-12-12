"""An actual guardian's own encounter can form a finite independent arrangement."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.care_institution_entrance import public_terms,care_entrance_options
from um_sorok_organism.constitution import actor_access
from um_sorok_organism.dependent_care import active_grant,history
from test_h42_m2_dependent_care import fixture,do

class PublicCareEntrance(unittest.TestCase):
    def test_own_notice_offer_and_independent_response_before_currents(self):
        stage='notice';packets={}
        def model(task,p):
            if task=='actor_attempt':
                a=p['actor']['id'];packets[a]=deepcopy(p)
                op='INSPECT' if stage=='notice' else 'OFFER_DEPENDENT_CARE' if a=='mother' else 'DECLINE_DEPENDENT_CARE' if mode=='decline' else 'ACCEPT_DEPENDENT_CARE'
                for q in p['practical_options']:
                    if q['operation']==op and q['project_id'] is None and q.get('grounds_status') in ('ACTOR_LOCAL_CARE_NOTICE_ENTRANCE','ACTOR_LOCAL_DEPENDENT_CARE_COURSE'):
                        return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        with tempfile.TemporaryDirectory() as d:
            for mode in ('accept','decline','no_read','withhold_offer','withhold_accept','expired'):
                stage='notice';r=ConstitutiveRuntime(str(Path(d)/mode),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,p=fixture();prog=w['dependent_care_programs']['nursery'];prog['duration']=20;notice='nursery-public';w['public_notices']=[{'id':notice,'location':'workshop','public':True,'origin_rule_ref':prog['id'],'public_text':'Neighbor offers childcare for twenty days, subject to agreement.','public_terms':public_terms(prog,['neighbor']),**({'effective_until':2} if mode=='expired' else {})}]
                    for a in p:
                        if (a['id']=='mother' and mode=='withhold_offer') or (a['id']=='neighbor' and mode=='withhold_accept'):
                            a['forms']['reserve']={'id':'reserve','kind':'TENSION','content':'A fictional hesitation.','cues':['care_entrance'],'enables':[],'scope':{'locations':['workshop']},'tendencies':[{'action':'OFFER_DEPENDENT_CARE' if a['id']=='mother' else 'ACCEPT_DEPENDENT_CARE','polarity':'WITHHOLD'}]}
                    r.ledger.initialize(w,p);self.assertEqual(do(r,'mother','CARRY_CHILD','nadia','workshop')['status'],'PERFORMED')
                    w=r.ledger.world()[1];m=r.ledger.actor('mother')[1];self.assertFalse(any(q['operation']=='OFFER_DEPENDENT_CARE' for q in care_entrance_options(w,m,actor_access(m,w))))
                    if mode!='no_read':
                        snap=r.ledger.world()
                        with self.assertRaisesRegex(ValueError,'CARE_NOTICE_CANNOT_BE_EXTERNALLY_REBOUND'):r.step('mother',object_ref='wrong')
                        self.assertEqual(snap,r.ledger.world());x=r.step('mother');self.assertEqual((x['attempt'],x['status']),('INSPECT','PERFORMED'))
                        self.assertFalse(any('care_provider:neighbor' in str(q) for q in packets['mother']['practical_options']))
                    if mode=='expired':do(r,'father','WAIT')
                    stage='offer';x=r.step('mother');w=r.ledger.world()[1]
                    if mode in ('no_read','withhold_offer','expired'):
                        self.assertEqual(x['attempt'],'WAIT');self.assertFalse(w.get('dependent_care_history'));continue
                    self.assertEqual((x['attempt'],x['status']),('OFFER_DEPENDENT_CARE','PERFORMED'));self.assertIsNone(active_grant(w,'neighbor','nadia'));offer=next(iter(history(w)[1].values()));self.assertEqual(offer['actual_attempt_authority'],'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE')
                    x=r.step('neighbor');w=r.ledger.world()[1]
                    self.assertEqual(x['attempt'],'WAIT' if mode=='withhold_accept' else 'DECLINE_DEPENDENT_CARE' if mode=='decline' else 'ACCEPT_DEPENDENT_CARE')
                    responses={q['operation'] for q in packets['neighbor']['practical_options'] if q.get('binding_status')=='RECEIVED_CARE_TERMS_NOT_ASSENT_OR_FUNDING'}
                    self.assertEqual(responses,{'DECLINE_DEPENDENT_CARE'} if mode=='withhold_accept' else {'ACCEPT_DEPENDENT_CARE','DECLINE_DEPENDENT_CARE'})
                    self.assertEqual(active_grant(w,'neighbor','nadia') is not None,mode=='accept')
                    self.assertFalse(any('dependent_care_program_ref' in project for a in r.ledger.actors().values() for project in a['projects']));self.assertTrue(r.verify()['valid'])
                finally:r.close()
