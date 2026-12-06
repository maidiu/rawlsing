"""Joined H04 material reproduction and H05 triadic psychological reconstitution.

Explicit fictional household/enterprise fixture, no survey or live-model claim.
"""
import tempfile
import unittest
from pathlib import Path
from um_sorok_organism.types import adult,newborn,blank_world,copy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.labor_dependency import ARREARS_POLICY
from um_sorok_organism.parents import construct_parent
import test_h04_m1_adult_backfill as adult_fixture

class DistributedReproduction(unittest.TestCase):
    def arm(self,path,extra_food,form,history='WORK'):
        constructor=adult_fixture.AdultBackfill().provider('formed',[])
        phase={'feed':'initial_food','formed':False}
        def policy(task,p):
            if task=='adult_constructor':return constructor.proposal(task,p)
            if task=='expression':return {'task':task,'surface':'An ordinary day.'}
            if task=='actor_attempt':
                aid=p['actor']['id']
                if aid=='father':
                    historical=[o for o in p['practical_options'] if o.get('project_id')=='undertaking']
                    if historical:return {'task':task,'practical_option_id':historical[0]['option_id']}
                pid=phase['feed'] if aid=='mother' else 'initial_food' if aid=='father' else None
                opts=[o for o in p['practical_options'] if o.get('project_id')==pid and
                      o.get('operation')=='FEED' and o['world_request'].get('addressed_party_ref')=='nadia']
                return {'task':task,'practical_option_id':opts[0]['option_id']} if opts else {'task':task,'action':'WAIT'}
            if task=='development':
                if p['actor']['id']!='mother' or phase['formed']:return {'task':task,'candidates':[]}
                offers=[o for o in p.get('historically_possible_witnessed_third_party_relations',[]) if o['source_actor_ref']=='father' and o['target_actor_ref']=='nadia' and o['witnessed_act']=='FEED']
                if not offers:return {'task':task,'candidates':[]}
                phase['formed']=True;phase['feed']='shared_provisioning'
                if not form:return {'task':task,'candidates':[]}
                o=offers[0];ex=p['experience'];ref=o['operative_model_ref']
                model={'kind':'CHANGE_OTHER_MODEL','other_ref':'father','about_relation_with_ref':'nadia',
                       'witnessed_cue_ref':o['witnessed_cue_ref'],'operative_model_ref':ref,
                       'hypothesis':'His feeding is another contribution, not something I do alone.'}
                basis={'experience_ref':ex['ref'],'cue_refs':[c['id'] for c in ex['perceived_cues'] if c['id']==o['witnessed_cue_ref'] or c.get('source_actor') in ('father','nadia')],
                       'prior_episode_refs':[e['id'] for e in p['recent_personally_lived_genesis_witnesses_analyst_only'] if e['actor_felt_attempt']=='FEED'],
                       'source_form_refs':[]}
                candidate={'kind':'ADD_FORM','witnessed_relation_model_ref':ref,'formation_basis':basis,
                           'form':{'id':'shared_feeding','kind':'RELATIONAL_INVESTMENT','content':'Our separately obtained food can sustain her ordinary day.','cues':['father'],'enables':['FEED'],'scope':{'counterpart':'nadia','locations':['home']},'tendencies':[{'action':'FEED','polarity':'APPROACH'}]},
                           'new_undertaking':{'id':'shared_provisioning','object':'continuing provision for Nadia','motive':'participating in a shared but separately borne household activity','means':['FEED'],'addressed_party_ref':'nadia'}}
                return {'task':task,'candidates':[model,candidate]}
            raise AssertionError(task)
        svc=ValidatingSemanticService(CallbackLLMProvider(policy));rt=ConstitutiveRuntime(str(path),semantic=svc)
        try:
            w=blank_world();w['sites']['workshop'].update(food=12,food_price=.25);w['sites']['home']['food']=0.
            w['accounts'].update(workshop_steward=0.,buyer=2.,mother=0.,father=0.)
            mother=adult('mother','Mother','workshop');packet=adult_fixture.source(history)
            father=construct_parent('father','Father',packet,svc);father['location']='workshop'
            buyer=adult('buyer','Buyer','workshop');n=newborn('nadia','Nadia');n['body']['nutrition']=.1
            mother['projects']=[{'id':'work','object':'livelihood','means':['WORK'],'status':'active'}]
            # Explicit care fixture is separate from father's bounded work-history entrance.
            for a in (mother,father):
                a['projects'].append({'id':'initial_food','object':'first feeding','means':['FEED'],'addressed_party_ref':'nadia','status':'active','contextual_only':True,'cue_terms':['first_feeding']})
            rt.ledger.initialize(w,[mother,father,buyer,n],source_seals=[('fictional_source:father','CONDITIONING_NOT_REAL_PERSON',packet)]);opening=sum(rt.ledger.world()[1]['accounts'].values())
            reg=rt.register_sourcefree_work_regime({'grade':'EXPLICIT_SOURCEFREE_INSTITUTIONAL_SCENARIO','source_ref':'h05:work','site':'workshop','controller':'workshop_steward','eligible_workers':['mother','father'],'delegates':['buyer'],'arrears_repayment_policy':ARREARS_POLICY})
            for who in ('mother','father'):
                self.assertEqual(rt.step(who,requested_action='INSPECT',object_ref=reg['terms_notice_ref'])['status'],'PERFORMED')
                self.assertEqual(rt.step(who,requested_action='ACCEPT_WORK_TERMS')['status'],'PERFORMED')
            start=rt.ledger.world()[1]['clock']
            src=rt.register_historical_routine_source({'kind':'QUALIFIED_WAGE_LABOR','actor':'mother','location':'workshop','start_clock':start,'end_clock':start+4,'max_hours_per_active_day':8,'description':'bounded ordinary labor'})['source_ref']
            rt.background(4,[{'kind':'QUALIFIED_WAGE_LABOR','actor':'mother','location':'workshop','source_ref':src,'hours_per_active_day':8.,'provisional_exposure_fraction':1.}])
            rt.cue(kind='morning',tags=['morning_arrangement'],location='workshop',lasting_ticks=0)
            own=rt.step('father');self.assertEqual((own['attempt'],own['status']),(history,'PERFORMED'))
            if history!='WORK':
                self.assertEqual([x['amount'] for x in rt.ledger.world()[1]['wage_arrears']],[1.])
                self.assertEqual(rt.ledger.world()[1]['accounts']['father'],0.)
                self.assertTrue(rt.verify()['valid']);return
            debts=copy(rt.ledger.world()[1]['wage_arrears']);self.assertEqual(sorted(x['amount'] for x in debts),[.25,1.])
            for who in ('mother','father'):
                rt.step(who,requested_action='WITHDRAW_FROM_WAGE_WORK')
                self.assertEqual(rt.step(who,requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
            prior={who:rt.ledger.actor(who)[1] for who in ('mother','father')}
            # Separate purchaser's actual trade settles the institution's existing debts.
            for _ in range(5):self.assertEqual(rt.step('buyer',requested_action='BUY_FOOD')['status'],'PERFORMED')
            w=rt.ledger.world()[1];self.assertEqual((w['accounts']['mother'],w['accounts']['father']),(1.,.25));self.assertEqual(w['wage_arrears'],debts)
            self.assertEqual({who:rt.ledger.actor(who)[1] for who in prior},prior)
            for who in prior:
                self.assertEqual(rt.step(who,requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
            for _ in range(2 if extra_food else 1):self.assertEqual(rt.step('mother',requested_action='BUY_FOOD')['status'],'PERFORMED')
            self.assertEqual(rt.step('father',requested_action='BUY_FOOD')['status'],'PERFORMED')
            for who in ('mother','father'):
                self.assertEqual(rt.step(who,requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                rt.step(who,requested_action='REST')
            rt.cue(kind='occasion',tags=['first_feeding']);self.assertEqual(rt.step('mother')['status'],'PERFORMED')
            rt.cue(kind='occasion',tags=['first_feeding']);self.assertEqual(rt.step('father')['status'],'PERFORMED')
            self.assertTrue(phase['formed']);self.assertEqual('shared_feeding' in rt.snapshot('mother')['forms'],form)
            rt.step('nadia',requested_action='WAIT')
            rt.close();rt=ConstitutiveRuntime(str(path),semantic=svc)
            self.assertEqual('shared_feeding' in {f['id'] for f in rt.situated('mother')['recruited']},form)
            before=rt.snapshot('nadia')['body']['nutrition'];result=rt.step('mother');after=rt.snapshot('nadia')['body']['nutrition']
            self.assertEqual(result['attempt'],'FEED' if form else 'WAIT')
            self.assertEqual(result['status'],'PERFORMED' if form and extra_food or not form else 'BLOCKED')
            self.assertEqual(after>before,form and extra_food)
            w=rt.ledger.world()[1];self.assertEqual(w['wage_arrears'],debts);self.assertEqual(sum(w['accounts'].values()),opening)
            self.assertEqual(len(w['material_feeding_events']),3 if form and extra_food else 2)
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()

    def test_same_synthetic_instrument_different_history_no_father_debt(self):
        with tempfile.TemporaryDirectory() as d:self.arm(Path(d)/'life.db',True,True,history='PRACTICE')

    def test_joined_wage_to_food_to_independent_relational_formation(self):
        for extra,form in ((True,True),(False,True),(True,False)):
            with self.subTest(extra_food=extra,formation=form),tempfile.TemporaryDirectory() as d:self.arm(Path(d)/'life.db',extra,form)

if __name__=='__main__':unittest.main()
