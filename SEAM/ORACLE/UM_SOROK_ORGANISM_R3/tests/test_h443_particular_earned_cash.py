"""H443: actual paid means, independent request/offer/response and conserved cash."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.earned_household_cash import (
    RESERVE,REQUEST,OFFER,ACCEPT,DECLINE,RELEASE,GROUND,history,PREFIX)
from tests.test_h40_m2_household_reproduction import household_world


class ParticularEarnedCash(unittest.TestCase):
    def test_independent_request_offer_acceptance_or_decline_and_release(self):
        for accept in (True,False):
            with self.subTest(accept=accept),TemporaryDirectory() as d:
                state={'op':None}
                def cb(task,p):
                    if task=='actor_attempt':
                        opts=[q for q in p['practical_options'] if q.get('grounds_status')==GROUND
                              and q['operation']==state['op']]
                        return {'task':task,'practical_option_id':opts[0]['option_id']} if opts else {'task':task,'action':'WAIT'}
                    if task=='development':return {'task':task,'candidates':[]}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    raise AssertionError(task)
                svc=ValidatingSemanticService(CallbackLLMProvider(cb))
                db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    w,people=household_world()
                    w['institutions']['workshop_steward']['wage']=.5
                    total=sum(w['accounts'].values())
                    r.ledger.initialize(w,people)
                    def choose(who,op,expected=None):
                        state['op']=op;x=r.step(who)
                        self.assertEqual((x['attempt'],x['status']),(expected or op,'PERFORMED'))
                    choose('father',RESERVE,'WAIT') # no actual paid source
                    self.assertEqual(r.step('father',requested_action='WORK')['status'],'PERFORMED')
                    choose('father',RESERVE)
                    w=r.ledger.world()[1];lots,_,_,_,_=history(w)
                    self.assertEqual(len(lots),1);lid=next(iter(lots));escrow=lots[lid]['row']['escrow']
                    self.assertEqual((w['accounts']['father'],w['accounts'][escrow]),(0.,.5))
                    choose('father',RESERVE,'WAIT') # same source cannot mint twice
                    self.assertEqual(r.step('father',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                    self.assertEqual(r.step('father',requested_action='CONTRIBUTE_HOUSEHOLD_CASH',object_ref='household')['status'],'BLOCKED')
                    choose('mother',REQUEST)
                    w=r.ledger.world()[1];self.assertEqual(w['accounts']['household-purse'],0.)
                    choose('mother',ACCEPT,'WAIT') # request alone is not an offer
                    choose('father',OFFER)
                    w=r.ledger.world()[1];self.assertEqual(w['accounts'][escrow],.5)
                    choose('mother',ACCEPT if accept else DECLINE)
                    w=r.ledger.world()[1];self.assertEqual(w['accounts']['household-purse'],.25 if accept else 0.)
                    self.assertEqual(w['accounts'][escrow],.25 if accept else .5)
                    choose('mother',ACCEPT,'WAIT')
                    choose('father',RELEASE)
                    w=r.ledger.world()[1]
                    self.assertEqual(w['accounts'][escrow],0.)
                    self.assertEqual(w['accounts']['father'],.25 if accept else .5)
                    self.assertAlmostEqual(sum(w['accounts'].values()),total)
                    for defect in ('balance','source','row'):
                        bad=deepcopy(w)
                        if defect=='balance':bad['accounts'][escrow]=.25
                        elif defect=='source':
                            idx=lots[lid]['row']['wage_source']['claim_index'];bad['material_claims'][idx-1]['wage']=0.
                        else:bad['earned_household_cash_history'][0]['amount']=.75
                        with self.assertRaises(ValueError):history(bad)
                    self.assertTrue(r.verify()['valid']);snap=(w,r.ledger.actors())
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap);history(snap[0]);self.assertTrue(r.verify()['valid'])
                finally:r.close()

    def test_paid_travel_competes_with_unreserved_means_and_transfer_reaches_child(self):
        from um_sorok_organism.earned_household_cash import qualified_sign,SIGN,PAY
        from um_sorok_organism.constitution import actor_access
        from um_sorok_organism.ordinary_mobility import route_fare_plan,route_available
        from tests.test_h421_paid_ordinary_mobility import price_route
        with TemporaryDirectory() as d:
            state={'op':None,'packets':[]}
            def cb(task,p):
                if task=='actor_attempt':
                    opts=[q for q in p['practical_options'] if q.get('grounds_status')==GROUND
                          and q['operation']==state['op']]
                    state['packets'].append(deepcopy(opts))
                    return {'task':task,'practical_option_id':opts[0]['option_id']} if opts else {'task':task,'action':'WAIT'}
                if task=='development':return {'task':task,'candidates':[]}
                if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                raise AssertionError(task)
            svc=ValidatingSemanticService(CallbackLLMProvider(cb))
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=svc)
            try:
                w,people=household_world()
                w['institutions']['workshop_steward']['wage']=.5
                w['institutions']['transport_board']={'kind':'DECLARED_TRANSPORT_SERVICE'}
                w['accounts']['transport_board']=0.
                price_route(w,w['ordinary_route_network']['edges'][1],.25)
                # The paid return route also applies to the mother's later
                # carried-child journey. She has her own independent cash.
                total=sum(w['accounts'].values())
                r.ledger.initialize(w,people)
                def actual(who,op,**kw):
                    x=r.step(who,requested_action=op,**kw)
                    self.assertEqual(x['status'],'PERFORMED')
                def choose(who,op):
                    state['op']=op;x=r.step(who)
                    self.assertEqual((x['attempt'],x['status']),(op,'PERFORMED'))
                actual('father','WORK')
                w=r.ledger.world()[1];father=r.ledger.actor('father')[1]
                pay=next(q for q in actor_access(father,w).cues if q['kind']==PAY)
                self.assertTrue(qualified_sign(w,father,pay,'workshop'))
                self.assertFalse(qualified_sign(w,father,{**pay,'id':'forged'},'workshop'))
                self.assertFalse(qualified_sign(w,r.ledger.actor('mother')[1],pay,'workshop'))
                choose('father',RESERVE)
                w=r.ledger.world()[1];lot=next(iter(history(w)[0].values()));escrow=lot['row']['escrow']
                self.assertEqual(w['accounts'][escrow],.5)
                self.assertIsNone(route_fare_plan(w,'father',route_available(w,'workshop','home','ACTOR')[1]))
                self.assertEqual(r.step('father',requested_action='MOVE',object_ref='home')['status'],'BLOCKED')
                w=r.ledger.world()[1];self.assertEqual(w['accounts'][escrow],.5)
                self.assertEqual(w['accounts']['transport_board'],0.)
                actual('father','REST')
                actual('father','WORK')
                actual('father','MOVE',object_ref='home')
                w=r.ledger.world()[1]
                self.assertEqual((w['accounts']['father'],w['accounts'][escrow],w['accounts']['transport_board']),(.25,.5,.25))
                choose('mother',REQUEST)
                w=r.ledger.world()[1];father=r.ledger.actor('father')[1]
                request=next(q for q in actor_access(father,w).cues if q['kind']==SIGN and q['operation']==REQUEST)
                self.assertTrue(qualified_sign(w,father,request,'home'))
                self.assertFalse(qualified_sign(w,father,{**request,'id':'forged'},'home'))
                self.assertFalse(qualified_sign(w,r.ledger.actor('mother')[1],request,'home'))
                choose('father',OFFER)
                w=r.ledger.world()[1];self.assertEqual(w['accounts']['household-purse'],0.)
                choose('mother',ACCEPT)
                w=r.ledger.world()[1];self.assertEqual((w['accounts'][escrow],w['accounts']['household-purse']),(.25,.25))
                actual('mother','CARRY_CHILD',target='nadia',object_ref='workshop')
                actual('mother','BUY_HOUSEHOLD_FOOD',object_ref='household')
                actual('mother','CARRY_CHILD',target='nadia',object_ref='home')
                actual('mother','DELIVER_HOUSEHOLD_FOOD',object_ref='household')
                before=r.ledger.actor('nadia')[1]['body']['nutrition']
                actual('mother','FEED',target='nadia')
                w=r.ledger.world()[1]
                self.assertGreater(r.ledger.actor('nadia')[1]['body']['nutrition'],before)
                self.assertEqual(w['accounts'][escrow],.25)
                self.assertEqual(w['accounts']['household-purse'],0.)
                self.assertEqual(w['accounts']['transport_board'],.5)
                self.assertAlmostEqual(sum(w['accounts'].values()),total)
                choose('father',RELEASE)
                w=r.ledger.world()[1];self.assertEqual(w['accounts'][escrow],0.)
                self.assertEqual(w['accounts']['father'],.5)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()

    def test_received_terms_can_survive_cue_expiry_but_not_objective_expiry(self):
        from um_sorok_organism.earned_household_cash import alternatives,received_terms,SIGN
        from um_sorok_organism.constitution import actor_access
        for arm in ('remembered','severed','expired'):
            with self.subTest(arm=arm),TemporaryDirectory() as d:
                state={'op':None,'options':[]}
                def cb(task,p):
                    if task=='actor_attempt':
                        opts=[q for q in p['practical_options'] if q.get('grounds_status')==GROUND
                              and q['operation']==state['op']]
                        state['options']=deepcopy(opts)
                        return {'task':task,'practical_option_id':opts[0]['option_id']} if opts else {'task':task,'action':'WAIT'}
                    if task=='development':return {'task':task,'candidates':[]}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    raise AssertionError(task)
                svc=ValidatingSemanticService(CallbackLLMProvider(cb))
                r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=svc)
                try:
                    w,people=household_world()
                    w['institutions']['workshop_steward']['wage']=.5
                    r.ledger.initialize(w,people)
                    def choose(who,op,expected=None):
                        state['op']=op;x=r.step(who)
                        self.assertEqual((x['attempt'],x['status']),(expected or op,'PERFORMED'))
                    self.assertEqual(r.step('father',requested_action='WORK')['status'],'PERFORMED')
                    choose('father',RESERVE)
                    self.assertEqual(r.step('father',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                    choose('mother',REQUEST)
                    choose('father',OFFER)
                    w=r.ledger.world()[1];lots,requests,offers,_,_=history(w)
                    offer=next(iter(offers.values()));escrow=next(iter(lots.values()))['row']['escrow']
                    a=r.ledger.actor('mother')[1];witness=received_terms(w,a,offer)
                    self.assertTrue(witness)
                    end=offer['expires_at']+1 if arm=='expired' else offer['clock']+8
                    r.background(end-w['clock'],[])
                    w=r.ledger.world()[1];a=r.ledger.actor('mother')[1];e=actor_access(a,w)
                    self.assertFalse(any(q['kind']==SIGN for q in e.cues))
                    self.assertEqual(received_terms(w,a,offer),witness)
                    if arm=='severed':
                        # Counterfactual read, never rewrite the committed history.
                        bad=deepcopy(a)
                        for p in bad['evidence_paths']:
                            if witness['terms_sign_ref'] in p.get('received_cue_refs',[]):
                                p.pop('received_sensory_modalities_analytic_only',None)
                        self.assertIsNone(received_terms(w,bad,offer))
                        self.assertFalse(alternatives(w,bad,e,ACCEPT))
                    elif arm=='expired':
                        self.assertFalse(alternatives(w,a,e,ACCEPT))
                        choose('mother',ACCEPT,'WAIT')
                        w=r.ledger.world()[1]
                        self.assertEqual(w['accounts'][escrow],.5)
                        self.assertEqual(w['accounts']['household-purse'],0.)
                        self.assertIsNone(next(iter(history(w)[0].values()))['offer'])
                        choose('mother',REQUEST);choose('father',OFFER)
                        choose('mother',ACCEPT)
                    else:
                        choose('mother',ACCEPT)
                        self.assertEqual(state['options'][0]['earned_cash_basis']['own_experience_ref'],witness['own_experience_ref'])
                    w=r.ledger.world()[1]
                    self.assertEqual(w['accounts']['household-purse'],0. if arm=='severed' else .25)
                    self.assertEqual(w['accounts'][escrow],.5 if arm=='severed' else .25)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()

    def test_partial_counteroffer_is_selected_not_automatically_assigned(self):
        for arm in ('accept','decline'):
            with self.subTest(arm=arm),TemporaryDirectory() as d:
                state={'op':None,'amount':None,'offered':[]}
                def cb(task,p):
                    if task=='actor_attempt':
                        opts=[q for q in p['practical_options'] if q.get('grounds_status')==GROUND
                              and q['operation']==state['op']]
                        state['offered']=deepcopy(opts)
                        if state['amount'] is not None:
                            opts=[q for q in opts if q['earned_cash_basis']['amount']==state['amount']]
                        return {'task':task,'practical_option_id':opts[0]['option_id']} if opts else {'task':task,'action':'WAIT'}
                    if task=='development':return {'task':task,'candidates':[]}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    raise AssertionError(task)
                svc=ValidatingSemanticService(CallbackLLMProvider(cb))
                r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=svc)
                try:
                    w,people=household_world()
                    w['institutions']['workshop_steward']['wage']=.5
                    w['household_reproduction_charters']['household']['earned_cash_request_units']=[.25,.5,.75]
                    total=sum(w['accounts'].values())
                    r.ledger.initialize(w,people)
                    def choose(who,op,amount=None):
                        state.update(op=op,amount=amount);x=r.step(who)
                        self.assertEqual((x['attempt'],x['status']),(op,'PERFORMED'))
                    self.assertEqual(r.step('father',requested_action='WORK')['status'],'PERFORMED')
                    choose('father',RESERVE)
                    self.assertEqual(r.step('father',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
                    choose('mother',REQUEST,.75)
                    self.assertEqual({q['earned_cash_basis']['amount'] for q in state['offered']},{.25,.5,.75})
                    self.assertEqual(len({q['option_id'] for q in state['offered']}),3)
                    choose('father',OFFER,.25)
                    self.assertEqual({q['earned_cash_basis']['amount'] for q in state['offered']},{.25,.5})
                    self.assertEqual(len({q['option_id'] for q in state['offered']}),2)
                    w=r.ledger.world()[1];lots,requests,offers,closed,_=history(w)
                    lot=next(iter(lots.values()));escrow=lot['row']['escrow']
                    self.assertEqual(w['accounts'][escrow],.5)
                    self.assertEqual(w['accounts']['household-purse'],0.)
                    self.assertEqual(next(iter(requests.values()))['amount'],.75)
                    self.assertEqual(next(iter(offers.values()))['amount'],.25)
                    choose('mother',ACCEPT if arm=='accept' else DECLINE,.25)
                    w=r.ledger.world()[1]
                    self.assertEqual(w['accounts']['household-purse'],.25 if arm=='accept' else 0.)
                    self.assertEqual(w['accounts'][escrow],.25 if arm=='accept' else .5)
                    self.assertEqual(state['offered'][0]['earned_cash_basis']['requested_amount'],.75)
                    self.assertAlmostEqual(sum(w['accounts'].values()),total)
                    # Neither a partial offer nor refusal creates a residual debt.
                    self.assertEqual(len(history(w)[3]),1)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()

if __name__=='__main__':unittest.main()
