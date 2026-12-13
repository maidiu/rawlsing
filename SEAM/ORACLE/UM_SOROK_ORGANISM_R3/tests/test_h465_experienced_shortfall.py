"""A received material shortfall can reopen a different optional means."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.standing_earned import PLEDGE,REVIEW,SUPPLEMENT,REVIEW_SIGN
from um_sorok_organism.earned_household_cash import alternatives,history,GROUND
from um_sorok_organism.constitution import actor_access
from um_sorok_organism.modality_history import FIELD
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from test_h40_m2_household_reproduction import household_world

class ExperiencedShortfall(unittest.TestCase):
    def test_optional_response_requires_own_receipt_and_real_money(self):
        for arm in ('supplement','route_closed','stock_absent','wait','no_cash'):
            with self.subTest(arm=arm),TemporaryDirectory() as d:
                state={'op':None,'amount':None,'options':[]}
                def cb(task,p):
                    if task=='actor_attempt':
                        opts=[q for q in p['practical_options'] if q.get('grounds_status')==GROUND and q['operation']==state['op']]
                        state['options']=deepcopy(opts)
                        if state['amount'] is not None:opts=[q for q in opts if q['earned_cash_basis'].get('amount')==state['amount']]
                        return {'task':task,'practical_option_id':opts[0]['option_id']} if opts else {'task':task,'action':'WAIT'}
                    if task=='development':return {'task':task,'candidates':[]}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    raise AssertionError(task)
                r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
                try:
                    w,people=household_world()
                    w['accounts']['father']=0. if arm=='no_cash' else .75
                    w['accounts']['workshop_steward']=0.
                    # Existing food stock is an independent material condition.
                    # A cash supplement cannot manufacture a commodity.
                    if arm!='stock_absent':w['sites']['workshop']['food']=1.
                    # Distinct independently authored route history; no
                    # extension after seeing the actor's elected response.
                    if arm!='route_closed':
                        next(q for q in w['ordinary_route_network']['edges'] if q['id']=='home-workshop')['last_clock']=1000
                    c=w['household_reproduction_charters']['household']
                    c.update(earned_standing_worksite='workshop',standing_interval=4,standing_count=1,earned_cash_request_units=[.1,.25])
                    total=sum(w['accounts'].values());r.ledger.initialize(w,people)
                    reg=r.register_sourcefree_work_regime({'grade':'EXPLICIT_SOURCEFREE_INSTITUTIONAL_SCENARIO',
                        'source_ref':'received-shortfall','site':'workshop','controller':'workshop_steward',
                        'eligible_workers':['father'],'delegates':['father']})
                    def act(who,op,**kw):
                        self.assertEqual(r.step(who,requested_action=op,**kw)['status'],'PERFORMED')
                    def choose(op,amount=None,expected=None,status='PERFORMED'):
                        state.update(op=op,amount=amount);x=r.step('father')
                        self.assertEqual((x['attempt'],x['status']),(expected or op,status))
                    act('father','INSPECT',object_ref=reg['terms_notice_ref'])
                    act('father','ACCEPT_WORK_TERMS')
                    act('father','MOVE',object_ref='home')
                    choose(PLEDGE)
                    r.background(4,[])
                    w=r.ledger.world()[1];shortfall=deepcopy(w['household_support_history'][-1])
                    self.assertEqual(shortfall['cash_unfunded'],.25)
                    a=r.ledger.actor('father')[1]
                    self.assertFalse(alternatives(w,a,actor_access(a,w),SUPPLEMENT))
                    choose(REVIEW)
                    w=r.ledger.world()[1];a=r.ledger.actor('father')[1]
                    sign=next(q for q in actor_access(a,w).cues if q['kind']==REVIEW_SIGN)
                    available=alternatives(w,a,actor_access(a,w),SUPPLEMENT)
                    self.assertEqual({q['earned_cash_basis']['amount'] for q in available},{.1,.25})
                    self.assertFalse(alternatives(w,r.ledger.actor('mother')[1],actor_access(r.ledger.actor('mother')[1],w),SUPPLEMENT))
                    bad=deepcopy(a)
                    for p in bad['evidence_paths']:
                        if sign['id'] in p.get('received_cue_refs',[]):p.pop(FIELD,None)
                    self.assertFalse(alternatives(w,bad,actor_access(bad,w),SUPPLEMENT))
                    # Let the sign expire; the actor's actual review, not
                    # a recreated contemporary statement, remains qualified.
                    r.background(8,[])
                    w=r.ledger.world()[1];a=r.ledger.actor('father')[1]
                    self.assertFalse(any(q['kind']==REVIEW_SIGN for q in actor_access(a,w).cues))
                    self.assertTrue(alternatives(w,a,actor_access(a,w),SUPPLEMENT))
                    if arm in ('supplement','route_closed','stock_absent'):
                        choose(SUPPLEMENT,.1)
                        w=r.ledger.world()[1]
                        self.assertEqual(w['accounts']['household-purse'],.1)
                        self.assertEqual(w['household_support_history'][-1],shortfall)
                        choose(SUPPLEMENT,.15)
                        w=r.ledger.world()[1];a=r.ledger.actor('father')[1]
                        self.assertFalse(alternatives(w,a,actor_access(a,w),SUPPLEMENT))
                        self.assertEqual(w['accounts']['household-purse'],.25)
                        self.assertTrue(any(p.get('selected_shortfall_response_analytic_only') for p in a['evidence_paths']))
                        self.assertEqual(len([q for q in w['earned_household_cash_history'] if q['operation']==SUPPLEMENT]),2)
                        if arm=='route_closed':
                            self.assertEqual(r.step('mother',requested_action='CARRY_CHILD',target='nadia',object_ref='workshop')['status'],'BLOCKED')
                            self.assertEqual(r.ledger.world()[1]['accounts']['household-purse'],.25)
                        else:
                            act('mother','CARRY_CHILD',target='nadia',object_ref='workshop')
                            if arm=='stock_absent':
                                self.assertEqual(r.step('mother',requested_action='BUY_HOUSEHOLD_FOOD',object_ref='household')['status'],'BLOCKED')
                                self.assertEqual(r.ledger.world()[1]['accounts']['household-purse'],.25)
                            else:
                                act('mother','BUY_HOUSEHOLD_FOOD',object_ref='household')
                                act('mother','CARRY_CHILD',target='nadia',object_ref='home')
                                act('mother','DELIVER_HOUSEHOLD_FOOD',object_ref='household')
                                before=r.ledger.actor('nadia')[1]['body']['nutrition']
                                act('mother','FEED',target='nadia')
                                self.assertGreater(r.ledger.actor('nadia')[1]['body']['nutrition'],before)
                    elif arm=='wait':
                        choose(None,expected='WAIT')
                        self.assertEqual(r.ledger.world()[1]['accounts']['household-purse'],0.)
                    else:
                        choose(SUPPLEMENT,.25,status='BLOCKED')
                        self.assertEqual(r.ledger.world()[1]['accounts']['household-purse'],0.)
                    w=r.ledger.world()[1]
                    self.assertEqual(w['household_support_history'][1],shortfall)
                    self.assertAlmostEqual(sum(w['accounts'].values()),total)
                    self.assertTrue(r.verify()['valid']);history(w)
                finally:r.close()

if __name__=='__main__':unittest.main()
