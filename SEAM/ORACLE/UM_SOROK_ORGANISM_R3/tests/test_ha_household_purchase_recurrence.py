"""HA XXI: past own purchase is a fallible future project-free possibility."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest
from tests.test_h40_m2_household_reproduction import household_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import actor_access,materialize,compose
from um_sorok_organism.psychodynamics import enact_currents
from um_sorok_organism.household_reproduction import (household_practical_alternatives,qualifies_own_purchase_selection,
    personally_lived_selected_purchase_attempts,personally_lived_household_purchase_reorganizations)

BUY='BUY_HOUSEHOLD_FOOD'
DELIVER='DELIVER_HOUSEHOLD_FOOD'
KIND='OWN_LIVED_HOUSEHOLD_MARKET_PURCHASE_RECURRENCE'

class HouseholdPurchaseRecurrence(unittest.TestCase):
    def test_same_personal_course_distinct_independent_purchasing_power(self):
        options=[]
        for funded in (False,True):
            with self.subTest(funded=funded),TemporaryDirectory() as d:
                state={'choose':None,'seen':[]}
                def cb(task,p):
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    if task=='development':
                        offers=p.get('historically_possible_household_purchase_reorganizations',[])
                        if p['actor']['id']=='mother' and offers:
                            state['formation_offers']=deepcopy(offers)
                            b=offers[0]['formation_basis']
                            return {'task':task,'candidates':[{'kind':'ADD_FORM',
                                'form':{'id':'changed-procurement-meaning','kind':'MEDIATOR',
                                    'content':'A familiar way of procuring things is not the only way.',
                                    'cues':['performed_buy_household_food'],'enables':[],
                                    'scope':{'locations':[offers[0]['current_lived_site']]},'access':'tacit'},
                                'formation_basis':b}]}
                        return {'task':task,'candidates':[]}
                    if task!='actor_attempt':raise AssertionError(task)
                    if p['actor']['id']!='mother':return {'task':task,'action':'WAIT'}
                    rows=[q for q in p['practical_options'] if q.get('grounds_status')==KIND]
                    state['seen']=deepcopy(rows)
                    if state['choose']==DELIVER:
                        rows=[q for q in p['practical_options'] if q.get('grounds_status')=='OWN_LIVED_HOUSEHOLD_PURCHASE_CONTINUATION']
                    if state['choose'] is not None and len(rows)==1:
                        return {'task':task,'practical_option_id':rows[0]['option_id']}
                    return {'task':task,'action':'WAIT'}
                db=Path(d)/'life';svc=ValidatingSemanticService(CallbackLLMProvider(cb))
                r=ConstitutiveRuntime(str(db),semantic=svc)
                def world():return r.ledger.world()[1]
                def actor():return r.ledger.actor('mother')[1]
                def step(who,op,obj=None):
                    return r.step(who,requested_action=op,object_ref=obj)
                def field(a=None):
                    a=actor() if a is None else a;w=world();e=actor_access(a,w)
                    return e,compose(materialize(a,w),e)
                def offered(a=None):
                    a=actor() if a is None else a;e,s=field(a)
                    return [q for o in s.candidate_actions if o['action']==BUY
                            for q in household_practical_alternatives(world(),a,e,o)
                            if q['grounds_status']==KIND]
                try:
                    w,people=household_world()
                    # Independent sourcefree initial cash, no wage-only claim.
                    w['accounts']['father']=.25
                    w['household_reproduction_charters']['household']['markets']=['workshop','hall']
                    w['sites']['hall'].update(food=1,food_price=.25,access='public')
                    w['accounts']['hall_board']=.25
                    for edge in w['ordinary_route_network']['edges']:edge['last_clock']=1000
                    for a in people:
                        if a['id']=='mother':a['projects']=[]
                    r.ledger.initialize(w,people)
                    self.assertFalse(offered())
                    for who,op,obj in [('father','WORK',None),('father','MOVE','home'),
                                       ('father','CONTRIBUTE_HOUSEHOLD_CASH','household'),
                                       ('mother','MOVE','workshop'),('mother',BUY,'household'),('mother','MOVE','home')]:
                        self.assertEqual(step(who,op,obj)['status'],'PERFORMED')
                    self.assertFalse(offered())
                    state['choose']=DELIVER;self.assertEqual(r.step('mother')['attempt'],DELIVER)
                    self.assertEqual(world()['accounts']['household-purse'],0.)
                    state['choose']=None
                    if funded:self.assertEqual(step('father','CONTRIBUTE_HOUSEHOLD_CASH','household')['status'],'PERFORMED')
                    else:self.assertEqual(step('father','WAIT')['status'],'PERFORMED')
                    self.assertEqual(step('mother','MOVE','workshop')['status'],'PERFORMED')
                    rows=offered();self.assertEqual(len(rows),1);row=rows[0];options.append(deepcopy(row))
                    self.assertFalse(actor()['projects'])
                    self.assertEqual(row['binding_status'],'PAST_OWN_PURCHASE_NOT_PRESENT_PURCHASING_POWER')
                    self.assertFalse({'cash','purse','price','stock','accounts','market_gate_readset'}&row.keys())
                    cut=deepcopy(actor());cut['evidence_paths']=[p for p in cut['evidence_paths'] if p.get('own_action')!=BUY]
                    self.assertFalse(offered(cut))
                    self.assertFalse(offered(r.ledger.actor('neighbor')[1]))
                    e,_=field()
                    self.assertTrue(qualifies_own_purchase_selection(world(),actor(),e,BUY,row,row['option_id'],[],None,None))
                    for field_name,value in [('own_purchase_refs',['foreign']),('own_past_market','hall'),('project_id','invented')]:
                        forged={**row,field_name:value}
                        self.assertFalse(qualifies_own_purchase_selection(world(),actor(),e,BUY,forged,row['option_id'],[],None,None))
                    # Test the incumbent inhibition seam with controlled
                    # synthetic current, not an acquired affect claim.
                    def withhold(c,access,active,candidates,**kw):
                        self.assertTrue(any(q['action']==BUY for q in candidates))
                        active={**active,'test-withhold':{'id':'test-withhold','tendencies':[
                            {'action':BUY,'polarity':'WITHHOLD','cue_terms':[]}]}}
                        return enact_currents(c,access,active,candidates,**kw)
                    with patch('um_sorok_organism.constitution.enact_currents',side_effect=withhold):
                        self.assertFalse(offered())
                    old=world()['sites']['workshop']['food'];self.assertEqual(r.step('mother')['attempt'],'WAIT')
                    self.assertEqual(world()['sites']['workshop']['food'],old)
                    state['choose']=BUY;before=world()['accounts']['household-purse']
                    x=r.step('mother')
                    self.assertEqual((x['attempt'],x['status']),(BUY,'PERFORMED' if funded else 'BLOCKED'))
                    w=world();self.assertEqual(w['sites']['workshop']['food'],old-int(funded))
                    self.assertEqual(w['accounts']['household-purse'],before-(.25 if funded else 0.))
                    a=actor();paths=[p for p in a['evidence_paths'] if p.get('selected_own_purchase_recurrence_analytic_only')]
                    self.assertEqual(len(paths),1)
                    self.assertEqual(paths[0]['selected_own_purchase_recurrence_analytic_only'],state['seen'][0])
                    self.assertEqual(len([q for q in w['household_support_history'] if q['kind']==BUY]),1+int(funded))
                    receipts=personally_lived_selected_purchase_attempts(w,a,'household')
                    self.assertEqual(len(receipts),1)
                    receipt=receipts[0]
                    self.assertEqual(receipt['own_status'],'PERFORMED' if funded else 'BLOCKED')
                    self.assertEqual(receipt['option_ref'],state['seen'][0]['option_id'])
                    self.assertFalse(personally_lived_household_purchase_reorganizations(w,a,'household'))
                    # Preserve the result of the actual attempt; the source
                    # of the possibility is not the acquisition of goods.
                    for cut_field in ('selected_own_purchase_recurrence_analytic_only','practical_option_ref'):
                        cut=deepcopy(a)
                        for path in cut['evidence_paths']:
                            if path['event']==receipt['event_ref']:path.pop(cut_field,None)
                        self.assertFalse(personally_lived_selected_purchase_attempts(w,cut,'household'))
                    cut=deepcopy(a)
                    cut['participation_history']=[q for q in cut['participation_history']
                                                    if q['id']!=receipt['participation_ref']]
                    self.assertFalse(personally_lived_selected_purchase_attempts(w,cut,'household'))
                    cut=deepcopy(a)
                    cut['lived_genesis_episodes']=[q for q in cut['lived_genesis_episodes']
                                                   if q['id']!=receipt['episode_ref']]
                    self.assertFalse(personally_lived_selected_purchase_attempts(w,cut,'household'))
                    self.assertFalse(a['projects']);self.assertTrue(r.verify()['valid'])
                    snapshot=(w,r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(str(db),semantic=svc)
                try:
                    self.assertEqual((world(),r.ledger.actors()),snapshot)
                    self.assertEqual(personally_lived_selected_purchase_attempts(world(),actor(),'household'),receipts)
                    self.assertTrue(r.verify()['valid'])
                    # Only actual renewed cargo, not the failed intention,
                    # makes the return delivery available at home.
                    self.assertEqual(step('mother','MOVE','home')['status'],'PERFORMED')
                    self.assertEqual(DELIVER in field()[0].affordances,funded)
                    state['choose']=DELIVER
                    x=r.step('mother')
                    self.assertEqual(x['attempt'],DELIVER if funded else 'WAIT')
                    if not funded:
                        # Separately funded and independently settled later
                        # procurement elsewhere. These fixture actions are
                        # injected; no authored alternative-market choice
                        # or newly acquired motivation is claimed.
                        self.assertEqual(step('father','CONTRIBUTE_HOUSEHOLD_CASH','household')['status'],'PERFORMED')
                        self.assertEqual(step('mother','REST')['status'],'PERFORMED')
                        self.assertEqual(step('mother','MOVE','hall')['status'],'PERFORMED')
                        self.assertFalse(offered()) # no own earlier hall purchase
                        self.assertEqual(step('mother',BUY,'household')['status'],'PERFORMED')
                        w=world();a=actor()
                        changed=personally_lived_household_purchase_reorganizations(w,a,'household')
                        self.assertEqual(len(changed),1)
                        self.assertEqual(changed[0]['earlier_blocked_attempt'],receipt)
                        self.assertEqual(changed[0]['later_own_purchase']['site'],'hall')
                        self.assertEqual(changed[0]['prior_episode_ref'],receipt['episode_ref'])
                        self.assertEqual(personally_lived_selected_purchase_attempts(w,a,'household'),receipts)
                        self.assertEqual(len(offered()),1)
                        from um_sorok_organism.historical_formation import historical_form_standing
                        self.assertEqual(len(state['formation_offers']),1)
                        f=a['forms']['changed-procurement-meaning']
                        self.assertTrue(historical_form_standing(a,f))
                        self.assertTrue(f['historical_formation']['retained_prior_episode_dependency'])
                        self.assertTrue(f['historical_formation']['retained_current_receipt_dependency'])
                        self.assertFalse(f['enables'])
                        cut=deepcopy(a)
                        cut['evidence_paths']=[q for q in cut['evidence_paths']
                                              if q['event']!=changed[0]['current_event_ref']]
                        self.assertFalse(historical_form_standing(cut,f))
                        cut=deepcopy(a)
                        cut['evidence_paths']=[q for q in cut['evidence_paths']
                                               if q['event']!=receipt['event_ref']]
                        self.assertFalse(personally_lived_household_purchase_reorganizations(w,cut,'household'))
                        self.assertEqual(len(offered(cut)),1) # lawful separate later purchase
                        self.assertFalse(historical_form_standing(cut,f))
                        self.assertFalse(a['projects'])
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
        self.assertEqual(options[0],options[1])

if __name__=='__main__':unittest.main()
