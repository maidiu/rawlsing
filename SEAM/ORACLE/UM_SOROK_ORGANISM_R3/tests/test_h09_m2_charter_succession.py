"""Actual circulation across independently authored changes of institutional power."""
import tempfile, unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import adult, newborn, blank_world, Attempt, digest
from um_sorok_organism.material_objects import (
    _loan_charter, _loan_state, artifact_return_only, settle_artifact_custody)
from um_sorok_organism.constitution import actor_access
import test_h05_m2_institutional_practice as hall

class CharterSuccession(unittest.TestCase):
    def setup_life(self, rt, *, withdrawal=False):
        w=blank_world();w['sites']['hall'].update(stock=8,material_use_grants=['teacher'])
        board=w['institutions']['hall_board'];board['members']=['teacher']
        old={'id':'hall-loan-A','source_ref':'fictional:loan-A','duration_ticks':100,
             'lenders':['teacher'],'destinations':['hall','home']}
        new=None if withdrawal else {'id':'hall-loan-B','source_ref':'fictional:loan-B',
             'duration_ticks':50,'lenders':['other'],'destinations':['hall','home']}
        successor={'effective_from':30,'source_ref':'fictional:loan-withdrawal' if withdrawal else new['source_ref'],
                   'prior_charter_digest':digest(old),'charter':new}
        board['artifact_loan_charter']=old;board['artifact_loan_charter_successions']=[successor]
        actors=[adult('teacher','Teacher'),adult('boarder','Boarder'),adult('other','Other'),newborn('nadia','Nadia')]
        actors[-1]["body"].update(motor=.45,rest=.9)
        rt.ledger.initialize(w,actors,source_seals=[('loan_history','FICTIONAL_WORLD_CONDITIONING',
                         {'initial':old,'successions':[successor]})])
        hall.InstitutionalPractice().open_hall(rt)
        self.assertEqual(self.act(rt,'teacher','MAKE_OBJECT'),'PERFORMED')
        return next(iter(self.world(rt)['material_objects']))
    def world(self,rt):return rt.ledger.world()[1]
    def obj(self,rt,ref):return self.world(rt)['material_objects'][ref]
    def act(self,rt,aid,op,**kw):return rt.step(aid,requested_action=op,**kw)['status']
    def advance(self,rt,t):
        self.assertLess(self.world(rt)['clock'],t)
        rt.background(t-self.world(rt)['clock'],[])
        self.assertEqual(self.world(rt)['clock'],t)
    def test_pending_offer_revoked_and_different_lender_can_act(self):
        with tempfile.TemporaryDirectory() as d:
            rt=hall.InstitutionalPractice().runtime(Path(d)/'life.db')
            try:
                ref=self.setup_life(rt)
                self.assertEqual(self.act(rt,'teacher','OFFER_ARTIFACT_LOAN',target='boarder',object_ref=ref),'PERFORMED')
                original=deepcopy(self.obj(rt,ref)['custody_history'][0])
                self.advance(rt,29)
                self.assertEqual(_loan_charter(self.world(rt),self.obj(rt,ref))['id'],'hall-loan-A')
                self.assertEqual(_loan_charter(self.world(rt),self.obj(rt,ref),30)['id'],'hall-loan-B')
                self.assertEqual(self.act(rt,'boarder','ACCEPT_ARTIFACT_LOAN',target='teacher',object_ref=ref),'BLOCKED')
                self.assertEqual(self.obj(rt,ref)['possessor'],'hall_board')
                self.assertEqual(self.act(rt,'teacher','OFFER_ARTIFACT_LOAN',target='boarder',object_ref=ref),'BLOCKED')
                self.assertEqual(self.act(rt,'other','OFFER_ARTIFACT_LOAN',target='boarder',object_ref=ref),'PERFORMED')
                self.assertLess(self.world(rt)['clock'],original['deadline'])
                self.assertEqual(self.act(rt,'boarder','ACCEPT_ARTIFACT_LOAN',target='teacher',object_ref=ref),'BLOCKED')
                self.assertEqual(self.act(rt,'boarder','ACCEPT_ARTIFACT_LOAN',target='other',object_ref=ref),'PERFORMED')
                w=self.world(rt);o=self.obj(rt,ref);pending,active,_=_loan_state(w,o)
                self.assertIsNone(pending);self.assertEqual(active['lender'],'other')
                self.assertEqual(o['custody_history'][0],original)
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
    def test_withdrawal_preserves_actual_custody_and_return_after_reopen(self):
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/'life.db';rt=hall.InstitutionalPractice().runtime(db)
            try:
                ref=self.setup_life(rt,withdrawal=True)
                self.assertEqual(self.act(rt,'teacher','OFFER_ARTIFACT_LOAN',target='boarder',object_ref=ref),'PERFORMED')
                self.assertEqual(self.act(rt,'boarder','ACCEPT_ARTIFACT_LOAN',target='teacher',object_ref=ref),'PERFORMED')
                self.assertEqual(self.act(rt,'boarder','CARRY_ARTIFACT',target='home',object_ref=ref),'PERFORMED')
                history=deepcopy(self.obj(rt,ref)['custody_history']);self.advance(rt,30)
                self.assertEqual(self.obj(rt,ref)['location'],'home');self.assertEqual(self.obj(rt,ref)['possessor'],'boarder')
                self.assertEqual(self.obj(rt,ref)['custody_history'],history)
                w=self.world(rt);o=self.obj(rt,ref);_,active,_=_loan_state(w,o)
                self.assertIsNone(_loan_charter(w,o));self.assertTrue(artifact_return_only(w,o,active))
                # Independent institution still controls entry. Actual inability
                # to return must not erase the old material obligation.
                bad=deepcopy(w);bad['sites']['hall']['access']='controlled';bad['sites']['hall']['admitted']=[]
                before=deepcopy(bad)
                result=settle_artifact_custody(bad,rt.ledger.actors(),Attempt('boarder','CARRY_ARTIFACT',target='hall',object_ref=ref),'home')
                self.assertEqual(result['status'],'BLOCKED');self.assertEqual(bad,before)
            finally:rt.close()
            rt=hall.InstitutionalPractice().runtime(db)
            try:
                self.assertEqual(self.act(rt,'boarder','CARRY_ARTIFACT',target='hall',object_ref=ref),'PERFORMED')
                # Now physically back at origin, not permitted to restart travel.
                self.assertEqual(self.act(rt,'boarder','CARRY_ARTIFACT',target='home',object_ref=ref),'BLOCKED')
                self.assertEqual(self.act(rt,'boarder','RETURN_ARTIFACT_LOAN',target='other',object_ref=ref),'BLOCKED')
                self.assertEqual(self.act(rt,'boarder','RETURN_ARTIFACT_LOAN',target='teacher',object_ref=ref),'PERFORMED')
                o=self.obj(rt,ref);self.assertEqual((o['location'],o['possessor'],o['owner']),('hall','hall_board','hall_board'))
                self.assertEqual(o['custody_history'][:3],history)
                self.assertEqual(o['custody_history'][-1]['charter_basis'],history[1]['charter_basis'])
                self.assertEqual(self.act(rt,'teacher','OFFER_ARTIFACT_LOAN',target='boarder',object_ref=ref),'BLOCKED')
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
    def test_malformed_or_retroactively_rewritten_schedule_refused(self):
        with tempfile.TemporaryDirectory() as d:
            rt=hall.InstitutionalPractice().runtime(Path(d)/'life.db')
            try:
                ref=self.setup_life(rt)
                self.assertEqual(self.act(rt,'teacher','OFFER_ARTIFACT_LOAN',target='boarder',object_ref=ref),'PERFORMED')
                w=self.world(rt)
                for mode in ('wrong_predecessor','duplicate_source','rewrite_history','nonchronological','removed_history','future_source_drift'):
                    bad=deepcopy(w);board=bad['institutions']['hall_board'];rows=board['artifact_loan_charter_successions']
                    if mode=='wrong_predecessor':rows[0]['prior_charter_digest']='forged'
                    elif mode=='duplicate_source':rows[0]['source_ref']=board['artifact_loan_charter']['source_ref']
                    elif mode=='rewrite_history':rows[0]['effective_from']=1
                    elif mode=='nonchronological':rows.append(deepcopy(rows[0]))
                    elif mode=='removed_history':del board['artifact_loan_charter_successions']
                    else:rows[0]['effective_from']=31
                    before=deepcopy(bad)
                    with self.assertRaisesRegex(ValueError,'ARTIFACT_LOAN_'):
                        settle_artifact_custody(bad,rt.ledger.actors(),Attempt('boarder','ACCEPT_ARTIFACT_LOAN',target='teacher',object_ref=ref),'hall')
                    self.assertEqual(bad,before)
                self.assertEqual(self.act(rt,'boarder','ACCEPT_ARTIFACT_LOAN',target='teacher',object_ref=ref),'PERFORMED')
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
if __name__=='__main__':unittest.main()
