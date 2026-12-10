"""Personally available paid-care terms can precede a care project."""
from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import actor_access
from um_sorok_organism.dependent_care import active_grant,received_care_offer_alternatives
from um_sorok_organism.care_compensation import POLICY
from test_h42_m2_dependent_care import fixture,offer,do

class SituatedCareTerms(unittest.TestCase):
    def test_receipt_optional_response_and_no_premature_pay(self):
        for decision in ('ACCEPT_DEPENDENT_CARE','DECLINE_DEPENDENT_CARE','WAIT'):
            seen=[]
            def cb(task,p):
                if task=='actor_attempt':
                    for q in p['practical_options']:
                        if q.get('binding_status')=='RECEIVED_CARE_TERMS_NOT_ASSENT_OR_FUNDING':
                            seen.append(q)
                            if q['operation']==decision:return {'task':task,'practical_option_id':q['option_id']}
                    return {'task':task,'action':'WAIT'}
                if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                if task=='development':return {'task':task,'candidates':[]}
                raise AssertionError(task)
            with tempfile.TemporaryDirectory() as d:
                r=ConstitutiveRuntime(str(Path(d)/'w'),semantic=ValidatingSemanticService(CallbackLLMProvider(cb)))
                try:
                    w,p=fixture();w['dependent_care_programs']['nursery']['care_compensation']={'policy':POLICY,'payer':'workshop_steward','per_act':.5,'per_supported_hour':.25};w['accounts']['workshop_steward']=.12345
                    for a in p:a['projects']=[]
                    r.ledger.initialize(w,p);do(r,'mother','CARRY_CHILD','nadia','workshop');_,o=offer(r);w=r.ledger.world()[1];n=r.ledger.actor('neighbor')[1]
                    rows=received_care_offer_alternatives(w,n,actor_access(n,w),'ACCEPT_DEPENDENT_CARE');self.assertEqual(len(rows),1);self.assertEqual(rows[0]['care_offer_terms']['compensation']['per_act'],.5);self.assertNotIn('opening',str(rows));self.assertNotIn('.12345',str(rows));self.assertIsNone(rows[0]['project_id'])
                    self.assertFalse(any(c.get('care_offer_terms') for c in actor_access(r.ledger.actor('father')[1],w).cues))
                    bad=deepcopy(w);next(c for c in bad['cues'] if c.get('dependent_care_offer_ref')==o)['care_offer_terms']['compensation']['per_act']=99
                    self.assertFalse(received_care_offer_alternatives(bad,n,actor_access(n,bad),'ACCEPT_DEPENDENT_CARE'))
                    x=r.step('neighbor');self.assertEqual((x['attempt'],x['status']),(decision,'PERFORMED'));self.assertTrue(seen);w=r.ledger.world()[1];self.assertEqual(w['accounts']['neighbor'],0.);self.assertEqual(w['accounts']['workshop_steward'],.12345)
                    self.assertEqual(bool(active_grant(w,'neighbor','nadia')),decision=='ACCEPT_DEPENDENT_CARE');self.assertTrue(r.verify()['valid'])
                finally:r.close()
