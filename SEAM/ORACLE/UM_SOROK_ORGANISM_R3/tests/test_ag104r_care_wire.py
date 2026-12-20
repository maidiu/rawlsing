"""Selected actual care development through existing conditional/indexed providers and replay."""
from copy import deepcopy
from dataclasses import replace
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
import unittest
from tests.test_material_provisioning_r16 import family
from test_inference_handoffs_r1 import SONNET,DEEP,opts,body,system,reply
from um_sorok_organism import runtime as runtime_module
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.co_regulation_history import sourcefree_co_regulation_proposal
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY
from um_sorok_organism.inference_handoffs import expand_development_decisions,development_offer_contract
from um_sorok_organism.live_psychological_llm import ExplicitJSONLLMProvider,expand_actor_wire_request
from um_sorok_organism.inference_lab import WorkloadCapture,ExactTapeProvider
from um_sorok_organism.inference_lab_admission import AdmissionCapture,verify_admissions
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.types import digest
from modern_generation_port_r28 import ConditionalPolicy,policy_check,RecursionRefusal

HEAD='f2ce5c360985c46aff840f362d6c88887e2ecf33'
FIELD='historically_possible_co_regulation'
class CareWire(unittest.TestCase):
    def arm(self,dispatch=None,accept=True):
        stage={'call':False};selected=[]
        def policy(task,p):
            if task=='actor_attempt':
                if stage['call'] and p['actor']['id']=='nadia':
                    rows=[q for q in p.get('practical_options',[]) if q.get('grounds_status')=='HISTORICALLY_ACQUIRED_CO_REGULATION']
                    if rows:
                        selected.append(rows[0]);return {'task':task,'action':'SIGNAL','practical_option_id':rows[0]['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='development':
                rows=p.get(FIELD,[]) if p['actor']['id']=='nadia' else []
                expected={'task':task,'candidates':sourcefree_co_regulation_proposal(rows) if accept else []}
                return dispatch(task,p,expected) if rows and dispatch else expected
            raise AssertionError(task)
        with TemporaryDirectory() as d:
            db=str(Path(d)/'life');svc=ValidatingSemanticService(CallbackLLMProvider(policy));r=ConstitutiveRuntime(db,semantic=svc)
            try:
                w,a=family();w['positions'].clear();w['sites']['home']['ordinary_lived_course']=LIVED_COURSE_POLICY
                r.ledger.initialize(w,list(a.values()))
                src=r.register_historical_routine_source({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':'mother','location':'home','start_clock':0,'end_clock':4,'max_hours_per_active_day':4,'description':'actual care'})
                r.background(4,[{'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':'mother','recipient':'nadia','location':'home','source_ref':src['source_ref'],'hours_per_active_day':4,'provisional_exposure_fraction':1.0}])
                r.step('nadia',requested_action='ORIENT')
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=svc)
            try:
                stage['call']=True;out=r.step('nadia');self.assertEqual(out['attempt'],'SIGNAL' if accept else 'WAIT')
                self.assertEqual(bool(selected),accept);self.assertTrue(r.verify()['valid'])
                return {'world':r.ledger.world()[1],'actors':r.ledger.actors(),'events':r.ledger.events()}
            finally:r.close()
    def test_actual_indexed_care_and_owner_capture(self):
        baseline=self.arm()
        for profile in (SONNET,DEEP):
            cap=WorkloadCapture(source_head=HEAD,fixture='AG104R_C78_SELECTED_CARE',sourcefree_fixture_attested=True)
            observer=AdmissionCapture(cap);admit=runtime_module.admit;pending=[False]
            def observe(*args,**kw):
                if pending[0]:pending[0]=False;return observer.invoke(admit,*args,**kw)
                return admit(*args,**kw)
            def dispatch(task,p,expected):
                q=p[FIELD][0];rule={'offer':FIELD,'construct':'CARE_ORIENTATION','match':{'caregiver_ref':q['caregiver_ref']},'augment':{}}
                policy={'formation':{'base':'NONE','rules':[rule]}};policy_check(policy)
                compile=lambda x:ConditionalPolicy({p['actor']['id']:policy}).propose(task,x)
                self.assertEqual(compile(p),expected)
                for cut in ('missing','duplicate','foreign','cue'):
                    bad=deepcopy(p)
                    if cut=='missing':bad[FIELD]=[]
                    elif cut=='duplicate':bad[FIELD].append(deepcopy(q))
                    elif cut=='foreign':bad['experience']['actor']='father'
                    else:bad['experience']['perceived_cues']=[]
                    self.assertEqual(compile(bad),{'task':task,'candidates':[]})
                decision={'task':task,'decisions':[{'offer':FIELD,'index':0,'construct':'CARE_ORIENTATION','augment':{}}]}
                self.assertIn('CARE_ORIENTATION',development_offer_contract(p)[FIELD]);self.assertEqual(expand_development_decisions(p,decision),expected)
                bad=deepcopy(decision);bad['decisions'][0]['augment']['caregiver_ref']='father'
                with self.assertRaises((ValueError,RecursionRefusal)):expand_development_decisions(p,bad)
                def transport(w):
                    self.assertEqual(expand_actor_wire_request(body(w)),{'task':task,'actor_source_packet':p});self.assertIn('CARE_ORIENTATION',system(w));return reply(profile,decision)
                provider=ExplicitJSONLLMProvider(**opts(replace(profile,development_scaffold=True)),transport=transport,compact_exact_packet=True,compact_structured_packet=True)
                actual=cap.invoke(provider,task,p);pending[0]=True;self.assertEqual(actual,expected);return actual
            with patch.object(runtime_module,'admit',side_effect=observe):state=self.arm(dispatch)
            self.assertEqual(state,baseline);self.assertFalse(pending[0]);doc=cap.document(owner_state_sha256=digest(state));wit=observer.document(doc,state)
            self.assertEqual(len(verify_admissions(doc,wit)),1)
            w=wit['payload']['rows'][0];bad=deepcopy(wit);bad['payload']['rows'][0]['issued_psychological_evidence']['issued_co_regulation']=[];bad['sha256']=digest(bad['payload'])
            with self.assertRaisesRegex(ValueError,'LAB_ADMISSION_ISSUER_MISMATCH'):verify_admissions(doc,bad)
            bad=deepcopy(wit);del bad['payload']['rows'][0]['issued_psychological_evidence']['issued_co_regulation'];bad['sha256']=digest(bad['payload'])
            with self.assertRaisesRegex(ValueError,'LAB_ADMISSION_ISSUER_MISMATCH'):verify_admissions(doc,bad)
            a=deepcopy(w['actor_before']);snap=deepcopy(a);row=doc['payload']['rows'][0]
            with self.assertRaisesRegex(InvalidDevelopment,'COREGULATION_UNISSUED_AGGREGATE_SOURCE'):admit(a,row['packet']['experience'],w['event_ref'],row['proposal']['candidates'])
            self.assertEqual(a,snap)
            tape=ExactTapeProvider(doc,source_head=HEAD,original_grade='SOURCEFREE_SELECTED_DEVELOPMENT')
            self.assertEqual(self.arm(lambda t,p,x:tape.propose(t,p)),state);tape.finish()
        self.assertFalse(self.arm(accept=False)['actors']['nadia']['co_regulation_orientations'])

    def test_actual_contradiction_revision_and_renewed_care(self):
        from um_sorok_organism.co_regulation_history import sourcefree_revision_proposal
        from um_sorok_organism.plural_care_paths import propose_one_reopening
        for revise,reopen in ((True,True),(True,False),(False,False)):
            with self.subTest(revise=revise,reopen=reopen),TemporaryDirectory() as d:
                db=str(Path(d)/'life');stage={'call':False};seen=[];selected=[]
                def cb(task,p):
                    if task=='actor_attempt':
                        if stage['call'] and p['actor']['id']=='nadia':
                            rows=[q for q in p.get('practical_options',[]) if q.get('grounds_status')=='HISTORICALLY_ACQUIRED_CO_REGULATION']
                            if rows:selected.append(rows[0]);return {'task':task,'action':'SIGNAL','practical_option_id':rows[0]['option_id']}
                        return {'task':task,'action':'WAIT'}
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    if task=='development':
                        if p['actor']['id']!='nadia':return {'task':task,'candidates':[]}
                        for field,kind,enabled,native in ((FIELD,'CARE_ORIENTATION',True,sourcefree_co_regulation_proposal),('historically_possible_co_regulation_revision','CARE_REVISION',revise,sourcefree_revision_proposal),('historically_possible_reopened_care','CARE_REOPENING',reopen,propose_one_reopening)):
                            if not p.get(field):continue
                            seen.append(kind)
                            if not enabled:return {'task':task,'candidates':[]}
                            choice={'task':task,'decisions':[{'offer':field,'index':0,'construct':kind,'augment':{}}]}
                            answer=expand_development_decisions(p,choice)
                            self.assertEqual(answer['candidates'],native(p[field]));return answer
                        return {'task':task,'candidates':[]}
                    raise AssertionError(task)
                svc=ValidatingSemanticService(CallbackLLMProvider(cb));r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    w,a=family();w['positions'].clear();w['sites']['home']['ordinary_lived_course']=LIVED_COURSE_POLICY
                    r.ledger.initialize(w,list(a.values()))
                    src=r.register_historical_routine_source({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':'mother','location':'home','start_clock':0,'end_clock':4,'max_hours_per_active_day':4,'description':'actual care'})
                    r.background(4,[{'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':'mother','recipient':'nadia','location':'home','source_ref':src['source_ref'],'hours_per_active_day':4,'provisional_exposure_fraction':1.0}])
                    r.step('nadia',requested_action='ORIENT');stage['call']=True
                    for i in range(2):
                        out=r.step('nadia');self.assertEqual((out['attempt'],out['status']),('SIGNAL','PARTIAL'))
                    n=r.ledger.actor('nadia')[1];o=n['co_regulation_orientations'][0]
                    self.assertEqual(len(o['response_history']),2);self.assertIn('CARE_REVISION',seen)
                    self.assertEqual(o.get('interpretation_phase','PROVISIONAL'),'UNRESOLVED_AFTER_NONRESPONSE' if revise else 'PROVISIONAL')
                    self.assertEqual(r.plan('nadia').action,'WAIT' if revise else 'SIGNAL')
                    stage['call']=False
                    out=r.step('mother',requested_action='CARE',target='nadia');self.assertEqual(out['status'],'PERFORMED')
                    n=r.ledger.actor('nadia')[1];o=n['co_regulation_orientations'][0]
                    self.assertEqual('CARE_REOPENING' in seen,revise)
                    self.assertEqual(o.get('interpretation_phase','PROVISIONAL'),'OPEN_AFTER_LIVED_CARE_NOT_SETTLED_TRUST' if reopen else 'UNRESOLVED_AFTER_NONRESPONSE' if revise else 'PROVISIONAL')
                    self.assertEqual(len(o['response_history']),2);self.assertTrue(r.verify()['valid'])
                finally:r.close()
                r=ConstitutiveRuntime(db,semantic=svc)
                try:
                    stage['call']=True;self.assertEqual(r.step('nadia')['attempt'],'SIGNAL' if reopen or not revise else 'WAIT')
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
