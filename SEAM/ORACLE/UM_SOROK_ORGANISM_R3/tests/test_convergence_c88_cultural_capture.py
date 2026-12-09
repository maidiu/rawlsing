"""Exact native capture/replay for opposed contracted and free cultural affect."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from test_ag104r_remunerated_cultural_course import RemuneratedCulturalCourse
from um_sorok_organism import runtime as runtime_module
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider
from um_sorok_organism.inference_lab import WorkloadCapture
from um_sorok_organism.inference_lab_admission import AdmissionCapture,verify_admissions
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.types import digest

class CulturalCapture(unittest.TestCase):
    def test_actual_separate_course_capture_and_cross_basis_refusal(self):
        with TemporaryDirectory() as d:
            db=str(Path(d)/'life.db')
            capture=WorkloadCapture(source_head='4be7526df8f3b12d04f5b1d86a9e0d7297e195e8',fixture='C88_CULTURAL_AFFECT',sourcefree_fixture_attested=True)
            observer=AdmissionCapture(capture);native=runtime_module.admit;original=CallbackLLMProvider.propose;pending=[False]
            def observe(*args,**kw):
                if pending[0]:pending[0]=False;return observer.invoke(native,*args,**kw)
                return native(*args,**kw)
            def dispatch(provider,t,p):
                result=original(provider,t,p)
                selected=[c for c in result.get('candidates',[]) if c.get('kind')=='ACQUIRE_ACTIVITY_AFFECT' and c.get('basis',{}).get('singing_course_context')]
                if t=='development' and selected:
                    self.assertFalse(pending[0]);self.assertEqual(len(selected),1)
                    class FrozenProposal:
                        def propose(_provider,task,packet):
                            self.assertEqual(task,t);self.assertEqual(packet,p);return deepcopy(result)
                    out=capture.invoke(FrozenProposal(),t,p);pending[0]=True;return out
                return result
            with patch.object(CallbackLLMProvider,'propose',dispatch),patch.object(runtime_module,'admit',side_effect=observe):
                RemuneratedCulturalCourse().arm(Path(db),'affect')
            self.assertFalse(pending[0]);self.assertEqual(len(capture.rows),2)
            r=ConstitutiveRuntime(db)
            try:state={'world':r.ledger.world()[1],'actors':r.ledger.actors(),'events':r.ledger.events()};self.assertTrue(r.verify()['valid'])
            finally:r.close()
            doc=capture.document(owner_state_sha256=digest(state));wit=observer.document(doc,state)
            self.assertEqual(len(verify_admissions(doc,wit)),2)
            kinds=[row['proposal']['candidates'][0]['basis']['singing_course_context']['kind'] for row in doc['payload']['rows']]
            self.assertEqual(kinds,['UNPAID_SINGING','REMUNERATED_SINGING'])
            for i,witness in enumerate(wit['payload']['rows']):
                row=doc['payload']['rows'][i];p=row['packet'];proposal=deepcopy(row['proposal']['candidates']);other=doc['payload']['rows'][1-i]['proposal']['candidates'][0]['basis'];actor=deepcopy(witness['actor_before']);prior=deepcopy(actor)
                # Same project does not confer interchangeable paid/free histories.
                for substitute in ('context','basis','appraisal'):
                    bad=deepcopy(proposal);basis=bad[0]['basis']
                    if substitute=='context':basis['singing_course_context']=deepcopy(other['singing_course_context'])
                    elif substitute=='basis':bad[0]['basis']=deepcopy(other)
                    else:basis['appraisal_event_ref']=other['appraisal_event_ref']
                    with self.assertRaisesRegex(InvalidDevelopment,'ACTIVITY_AFFECT_UNQUALIFIED_HISTORY'):
                        native(actor,deepcopy(p['experience']),witness['event_ref'],bad,issued_trial=deepcopy(witness['issued_trial']),**deepcopy(witness['issued_psychological_evidence']))
                    self.assertEqual(actor,prior)
                # Sever the actual appraisal history even while retaining the original proposal.
                actor['evidence_paths']=[e for e in actor['evidence_paths'] if e.get('event')!=proposal[0]['basis']['appraisal_event_ref']];cut=deepcopy(actor)
                with self.assertRaisesRegex(InvalidDevelopment,'ACTIVITY_AFFECT_UNQUALIFIED_HISTORY'):
                    native(actor,deepcopy(p['experience']),witness['event_ref'],proposal,issued_trial=deepcopy(witness['issued_trial']),**deepcopy(witness['issued_psychological_evidence']))
                self.assertEqual(actor,cut)
            # Rehashing a false replay witness does not validate it.
            corrupt=deepcopy(wit);corrupt['payload']['rows'][1]['actor_before']['evidence_paths']=[];corrupt['sha256']=digest(corrupt['payload'])
            with self.assertRaises(InvalidDevelopment):verify_admissions(doc,corrupt)
