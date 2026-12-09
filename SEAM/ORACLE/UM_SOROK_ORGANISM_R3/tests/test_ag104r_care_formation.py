"""A qualified aggregate-origin relation becomes material of a distinct form only through lived fulfilled exercise."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_material_provisioning_r16 import family
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.co_regulation_history import sourcefree_co_regulation_proposal
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.inference_handoffs import expand_development_decisions

class CareFormation(unittest.TestCase):
    def arm(self,respond,form,dispatch=None):
        stage={'call':False,'focal':False,'later':False};offers=[]; selected=[]
        def cb(task,p):
            if task=='actor_attempt':
                aid=p['actor']['id']
                if stage['call'] and aid=='mother' and respond:
                    return {'task':task,'action':'CARE'}
                if aid=='nadia':
                    if stage['call']:
                        rows=[q for q in p.get('practical_options',[]) if q.get('grounds_status')=='HISTORICALLY_ACQUIRED_CO_REGULATION']
                        if rows:return {'task':task,'action':'SIGNAL','practical_option_id':rows[0]['option_id']}
                    if stage['focal']:return {'task':task,'action':'PRACTICE'}
                    if stage['later']:
                        rows=[q for q in p['options'] if q.get('action')=='PRACTICE' and 'supported_play' in q.get('basis',[])]
                        if rows:selected.extend(rows);return {'task':task,'action':'PRACTICE'}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                if p['actor']['id']!='nadia':return {'task':task,'candidates':[]}
                rows=p.get('historically_possible_co_regulation',[])
                if rows:return {'task':task,'candidates':sourcefree_co_regulation_proposal(rows)}
                if stage['focal']:
                    field='historically_exercised_coregulation_sources';rows=p.get(field,[]);offers.extend(deepcopy(rows))
                    if rows and form:
                        answer=expand_development_decisions(p,{'task':task,'decisions':[{'offer':field,'index':0,'construct':'EXERCISED_COREGULATION_FORMATION','augment':{'form':{'id':'supported_play','kind':'MEDIATOR','content':'After being helped, this movement can be approached in its own right','cues':['performed_practice'],'enables':['PRACTICE'],'scope':{'locations':['home']},'access':'tacit'},'receiving_signs':[{'kind':'performed_practice','source_actor':'nadia'}]}}]})
                        return dispatch(task,p,answer) if dispatch else answer
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        with TemporaryDirectory() as d:
            db=str(Path(d)/'life');svc=ValidatingSemanticService(CallbackLLMProvider(cb));r=ConstitutiveRuntime(db,semantic=svc)
            try:
                w,a=family();w['positions'].clear();w['sites']['home']['ordinary_lived_course']=LIVED_COURSE_POLICY
                r.ledger.initialize(w,list(a.values()))
                src=r.register_historical_routine_source({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':'mother','location':'home','start_clock':0,'end_clock':4,'max_hours_per_active_day':4,'description':'actual care'})
                r.background(4,[{'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':'mother','recipient':'nadia','location':'home','source_ref':src['source_ref'],'hours_per_active_day':4,'provisional_exposure_fraction':1.0}])
                r.step('nadia',requested_action='ORIENT');stage['call']=True;out=r.step('nadia');stage['call']=False
                self.assertEqual((out['attempt'],out['status']),('SIGNAL','PERFORMED' if respond else 'PARTIAL'))
                stage['focal']=True;out=r.step('nadia');stage['focal']=False
                self.assertEqual((out['attempt'],out['status']),('PRACTICE','PERFORMED'));self.assertEqual(bool(offers),respond)
                w=r.ledger.world()[1];a=r.ledger.actor('nadia')[1];self.assertEqual('supported_play' in a['forms'],respond and form)
                if respond and form:
                    f=a['forms']['supported_play'];source=f['historical_formation']['exercised_coregulation_use'];self.assertTrue(source['aggregate_origin_care_refs']);self.assertEqual(source['original_care_digests'],[])
                    self.assertTrue(historical_form_standing(materialize(a,w),f))
                    for cut in ('period','allocation','effect','personal','response','experienced','episode'):
                        v,x=deepcopy(w),deepcopy(a)
                        if cut=='period':v['historical_periods']=[]
                        if cut=='allocation':v['historical_time_allocations']=[]
                        if cut=='effect':v['reproductive_labor_periods']=[]
                        if cut=='personal':x['undergone_care_periods']=[]
                        if cut=='response':x['co_regulation_orientations'][0]['response_history']=[]
                        if cut=='experienced':x['experienced_care_events']=[]
                        if cut=='episode':x['lived_genesis_episodes']=[e for e in x['lived_genesis_episodes'] if e['id']!=source['episode_ref']]
                        self.assertFalse(historical_form_standing(materialize(x,v),f),cut)
                        self.assertIn('supported_play',x['forms'])
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
            r=ConstitutiveRuntime(db,semantic=svc)
            try:
                stage['later']=True;out=r.step('nadia');self.assertEqual(out['attempt'],'PRACTICE' if respond and form else 'WAIT');self.assertEqual(bool(selected),respond and form);self.assertTrue(r.verify()['valid'])
                return {'world':r.ledger.world()[1],'actors':r.ledger.actors(),'events':r.ledger.events()}
            finally:r.close()
    def test_actual_fulfilled_call_distinct_own_activity_and_formation(self):
        for respond,form in ((True,True),(True,False),(False,True)):
            with self.subTest(respond=respond,form=form):self.arm(respond,form)


    def test_actual_exercised_care_issuer_capture(self):
        from unittest.mock import patch
        from um_sorok_organism import runtime as runtime_module
        from um_sorok_organism.inference_lab import WorkloadCapture,ExactTapeProvider
        from um_sorok_organism.inference_lab_admission import AdmissionCapture,verify_admissions
        from um_sorok_organism.development import InvalidDevelopment
        from um_sorok_organism.types import digest
        head='f2ce5c360985c46aff840f362d6c88887e2ecf33'
        cap=WorkloadCapture(source_head=head,fixture='AG104R_C78_EXERCISED_CARE_FORMATION',sourcefree_fixture_attested=True)
        observer=AdmissionCapture(cap);native=runtime_module.admit;pending=[False]
        def observe(*a,**kw):
            if pending[0]:pending[0]=False;return observer.invoke(native,*a,**kw)
            return native(*a,**kw)
        def dispatch(task,p,expected):
            ans=cap.invoke(CallbackLLMProvider(lambda t,p:expected),task,p);pending[0]=True;return ans
        with patch.object(runtime_module,'admit',side_effect=observe):state=self.arm(True,True,dispatch)
        self.assertFalse(pending[0]);doc=cap.document(owner_state_sha256=digest(state));wit=observer.document(doc,state)
        self.assertEqual(len(verify_admissions(doc,wit)),1)
        bad=deepcopy(wit);bad['payload']['rows'][0]['issued_psychological_evidence']['issued_exercised_coregulation_sources']=[];bad['sha256']=digest(bad['payload'])
        with self.assertRaisesRegex(ValueError,'LAB_ADMISSION_ISSUER_MISMATCH'):verify_admissions(doc,bad)
        row=doc['payload']['rows'][0];w=wit['payload']['rows'][0];a=deepcopy(w['actor_before']);snap=deepcopy(a)
        with self.assertRaisesRegex(InvalidDevelopment,'UNISSUED_WORLD_BACKED_EXERCISED_CARE_SOURCE'):native(a,row['packet']['experience'],w['event_ref'],row['proposal']['candidates'])
        self.assertEqual(a,snap)
        tape=ExactTapeProvider(doc,source_head=head,original_grade='SOURCEFREE_SELECTED_DEVELOPMENT')
        self.assertEqual(self.arm(True,True,lambda t,p,x:tape.propose(t,p)),state);tape.finish()
