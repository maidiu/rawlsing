"""Isolated M2 consumer repair; apply h136_detached_neutral_response.patch first.
C56 already has this exact owner-side choice. No body act or refusal attributed.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import blank_world,adult,newborn
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService

class IndependentNonparticipation(unittest.TestCase):
    def test_actual_unanswered_signal_not_performed_other_wait(self):
        proposals=[]
        def cb(task,p):
            if task=='actor_attempt':
                if p['actor']['id']=='mother':proposals.append(p)
                return {'task':task,'action':'WAIT'}
            if task=='development':return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        with TemporaryDirectory() as d:
            r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
            try:
                r.ledger.initialize(blank_world(),[newborn('nadia','Nadia'),adult('mother','Mother')])
                before=r.ledger.actor('mother')[1]
                w=r.ledger.world()[1];food=w['sites']['home']['food']
                x=r.step('nadia',requested_action='SIGNAL',target='mother')
                self.assertTrue(proposals)
                self.assertIn(x['coactor'],(None,'WAIT'))
                self.assertEqual(r.ledger.world()[1]['sites']['home']['food'],food)
                after=r.ledger.actor('mother')[1]
                self.assertEqual(after['body'],before['body'])
                self.assertFalse(any(q.get('own_attempted_operation') in ('WAIT','REFUSE','FEED','CARE') for q in after.get('participation_history',[])))
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
