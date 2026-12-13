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

if __name__=='__main__':unittest.main()
