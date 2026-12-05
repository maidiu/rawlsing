"""M2-discovered projection regression: accepted obligation survives charter succession.
Adopted on the M1 shared consumer lane, preserving the originating tests.
"""
import unittest,tempfile
from pathlib import Path
from copy import deepcopy
import test_h09_m2_charter_succession as charter
import test_h07_m1_artifact_activity as artifact

class NewProjection(unittest.TestCase):
    def test_own_actual_accepted_loan_remains_returnable_after_withdrawal(self):
        with tempfile.TemporaryDirectory() as d:
            m=artifact.ActorArtifactActivity(); c=charter.CharterSuccession(); stage={};rt=m.runtime(Path(d)/'life.db',stage)
            try:
                ref=c.setup_life(rt,withdrawal=True)
                for aid,op,target in [('teacher','OFFER_ARTIFACT_LOAN','boarder'),('boarder','ACCEPT_ARTIFACT_LOAN','teacher'),('boarder','CARRY_ARTIFACT','home')]:
                    stage.update({aid:op,'target':target});r=rt.step(aid);self.assertEqual((r['attempt'],r['status']),(op,'PERFORMED'))
                c.advance(rt,30)
                self.assertEqual({a['world_request']['addressed_party_ref'] for a in m.options(rt,'boarder','CARRY_ARTIFACT')},{'hall'})
                self.assertFalse(m.options(rt,'other','CARRY_ARTIFACT'))
                a=deepcopy(rt.ledger.actor('boarder')[1]);a['evidence_paths']=[p for p in a['evidence_paths'] if p.get('own_action')!='ACCEPT_ARTIFACT_LOAN']
                self.assertFalse(m.options(rt,'boarder','CARRY_ARTIFACT',actor=a))
                stage.update(boarder='CARRY_ARTIFACT',target='hall');r=rt.step('boarder');self.assertEqual((r['attempt'],r['status']),('CARRY_ARTIFACT','PERFORMED'))
                self.assertFalse(m.options(rt,'boarder','CARRY_ARTIFACT'))
                stage.update(boarder='RETURN_ARTIFACT_LOAN',target='teacher');r=rt.step('boarder');self.assertEqual((r['attempt'],r['status']),('RETURN_ARTIFACT_LOAN','PERFORMED'))
                self.assertEqual(c.obj(rt,ref)['possessor'],'hall_board');self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
    def test_replaced_unaccepted_offer_allows_new_lender_not_old_acceptance(self):
        with tempfile.TemporaryDirectory() as d:
            m=artifact.ActorArtifactActivity();c=charter.CharterSuccession();stage={};rt=m.runtime(Path(d)/'life.db',stage)
            try:
                ref=c.setup_life(rt);stage.update(teacher='OFFER_ARTIFACT_LOAN',target='boarder');self.assertEqual(rt.step('teacher')['status'],'PERFORMED')
                c.advance(rt,30)
                self.assertFalse(m.options(rt,'boarder','ACCEPT_ARTIFACT_LOAN'))
                self.assertFalse(m.options(rt,'teacher','OFFER_ARTIFACT_LOAN'))
                stage.update(other='OFFER_ARTIFACT_LOAN',target='boarder');r=rt.step('other');self.assertEqual((r['attempt'],r['status']),('OFFER_ARTIFACT_LOAN','PERFORMED'))
                stage.update(boarder='ACCEPT_ARTIFACT_LOAN',target='other');r=rt.step('boarder');self.assertEqual((r['attempt'],r['status']),('ACCEPT_ARTIFACT_LOAN','PERFORMED'))
                self.assertEqual(c.obj(rt,ref)['custody_history'][-1]['lender'],'other');self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
    def test_prospective_policy_tick_not_early_knowledge(self):
        with tempfile.TemporaryDirectory() as d:
            m=artifact.ActorArtifactActivity(); c=charter.CharterSuccession(); stage={};rt=m.runtime(Path(d)/'life.db',stage)
            try:
                ref=c.setup_life(rt);stage.update(teacher='OFFER_ARTIFACT_LOAN',target='boarder')
                self.assertEqual(rt.step('teacher')['status'],'PERFORMED')
                c.advance(rt,28)
                self.assertTrue(m.options(rt,'boarder','ACCEPT_ARTIFACT_LOAN'))
                self.assertFalse(m.options(rt,'other','OFFER_ARTIFACT_LOAN'))
                c.advance(rt,29)
                self.assertEqual(charter._loan_charter(c.world(rt),c.obj(rt,ref))['id'],'hall-loan-A')
                self.assertFalse(m.options(rt,'boarder','ACCEPT_ARTIFACT_LOAN'))
                self.assertFalse(m.options(rt,'teacher','OFFER_ARTIFACT_LOAN'))
                rows=m.options(rt,'other','OFFER_ARTIFACT_LOAN')
                self.assertTrue(rows)
                self.assertNotIn('hall-loan-B',str(rows))
                self.assertNotIn('fictional:loan-B',str(rows))
                stage.update(other='OFFER_ARTIFACT_LOAN',target='boarder')
                r=rt.step('other');self.assertEqual((r['attempt'],r['status']),('OFFER_ARTIFACT_LOAN','PERFORMED'))
                self.assertEqual(c.world(rt)['clock'],30)
                self.assertEqual(c.obj(rt,ref)['custody_history'][-1]['charter_ref'],'hall-loan-B')
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

    def test_return_only_boundary_at_prospective_tick(self):
        with tempfile.TemporaryDirectory() as d:
            m=artifact.ActorArtifactActivity(); c=charter.CharterSuccession();stage={};rt=m.runtime(Path(d)/'life.db',stage)
            try:
                ref=c.setup_life(rt,withdrawal=True)
                for aid,op,target in [('teacher','OFFER_ARTIFACT_LOAN','boarder'),('boarder','ACCEPT_ARTIFACT_LOAN','teacher')]:
                    stage.update({aid:op,'target':target});self.assertEqual(rt.step(aid)['status'],'PERFORMED')
                # Both home and hall have been lived. The object is still at its origin.
                c.advance(rt,28)
                self.assertTrue(m.options(rt,'boarder','CARRY_ARTIFACT'))
                c.advance(rt,29)
                self.assertEqual(charter._loan_charter(c.world(rt),c.obj(rt,ref))['id'],'hall-loan-A')
                self.assertFalse(m.options(rt,'boarder','CARRY_ARTIFACT'))
                self.assertTrue(m.options(rt,'boarder','RETURN_ARTIFACT_LOAN'))
                stage.update(boarder='RETURN_ARTIFACT_LOAN',target='teacher')
                r=rt.step('boarder');self.assertEqual((r['attempt'],r['status']),('RETURN_ARTIFACT_LOAN','PERFORMED'))
                self.assertEqual(c.world(rt)['clock'],30)
                self.assertEqual(c.obj(rt,ref)['possessor'],'hall_board');self.assertTrue(rt.verify()['valid'])
            finally:rt.close()
if __name__=='__main__':unittest.main()
