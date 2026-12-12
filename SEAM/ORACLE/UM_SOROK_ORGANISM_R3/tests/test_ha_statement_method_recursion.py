"""R36 MINE-B actual report origin, then acquired method -> further formation.
Adapted from the two exact B reports/scripts; no claim of live semantic discovery.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY
from um_sorok_organism.dependent_care import SUPPLEMENTAL_POLICY,care_time_notice_ref
from um_sorok_organism.prospective_course_statement import notice_ref,statement_revision_standing
from um_sorok_organism.historical_routine_reorganization import method_standing,method_world_standing,statement_method_world_view,possible_exercised_method_sources,possible_regulatory_methods,statement_method_issuers
from um_sorok_organism.historical_formation import world_qualified_formation_view,historical_form_standing
from um_sorok_organism.constitution import materialize
from um_sorok_organism.development import InvalidDevelopment,admit
from test_h42_m2_dependent_care import fixture,do,offer

class StatementMethodRecursion(unittest.TestCase):
    def arm(self,stock,mode,dispatch=None,observer=None,course_operation='REST'):
        descendant_operation='PRACTICE' if course_operation=='REST' else 'REST'
        effect_key='rest_recovery_periods' if course_operation=='REST' else 'supported_practice_doses'
        ctl={'phase':'train','methods':[],'applications':[],'uses':[],'selected':[]};captured=[]
        def model(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='prospective_course_election':return {'task':task,'selected_option_ids':[q['option']['option_id'] for q in p['options'] if q['option']['operation']=='EAT' and q['scope']=='RELEASE']}
            if task=='actor_attempt':
                if p['actor']['id']!='mother':return {'task':task,'action':'WAIT'}
                phase=ctl['phase']
                for q in p['practical_options']:
                    if phase=='inspect' and q['operation']=='INSPECT' and q.get('grounds_status')=='ACTOR_ACCESSIBLE_COURSE_STATEMENT_DESK':return {'task':task,'practical_option_id':q['option_id']}
                    if phase in ('rest_train','form','use') and q['operation']==course_operation and q.get('project_id')=='recovery':return {'task':task,'practical_option_id':q['option_id']}
                    if phase=='train' and q['operation']=='EAT' and q.get('project_id')=='own-meals' and q.get('selected_self_meal_source') in (None,'GIVER_HELD_FOOD'):return {'task':task,'practical_option_id':q['option_id']}
                    if phase=='descendant' and q['operation']==descendant_operation and q.get('project_id')=='movement':return {'task':task,'practical_option_id':q['option_id']}
                    if phase=='cold' and q['operation']==descendant_operation and q.get('project_id')=='reconsidered-movement':ctl['selected'].append(q);return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task!='development':raise AssertionError(task)
            if p['actor']['id']!='mother':return {'task':task,'candidates':[]}
            phase=ctl['phase'];cs=[]
            if phase in ('train','rest_train'):
                op='EAT' if phase=='train' else course_operation
                for q in p.get('historically_possible_recurrent_routines',[]):
                    if q['basis']['operation']==op:cs=[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':90,'hours_per_active_day':1.,'provisional_exposure_fraction':1.,**({'food_units_per_active_day':1.} if op=='EAT' else {})}];break
            elif phase=='inspect':
                for q in p.get('historically_possible_routine_revisions',[]):
                    b=q['basis'];st=b.get('own_course_statement_basis')
                    if b['operation']!='EAT' or not st:continue
                    d=st['course'].get('own_material_delivery',{})
                    if d and d['consumed_food_units']<d['requested_food_units'] and mode!='decline_revision':cs=[{'kind':'REVISE_RECURRENT_ROUTINE','basis':b,'mode':'RESIZE','dose':{'hours_per_active_day':.5,'provisional_exposure_fraction':1.,'food_units_per_active_day':1.},'interpretive_hypothesis':'Reconsider the time committed to this meal course.'}];break
            elif phase=='form':
                ctl['methods']=deepcopy(p.get('historically_possible_regulatory_methods',[]))
                if ctl['methods'] and mode!='decline_method':
                    q=ctl['methods'][0];cs=[{'kind':'ACQUIRE_REFLECTIVE_REGULATION','routine_reorganization_basis_ref':q['basis_ref'],'historical_source_ref':q['historical_source_ref'],'perceived_cue_ref':q['perceived_cue_ref'],'future_operation':course_operation,'recruitment_polarity':'APPROACH','method_meaning':'Reconsider how my time is used.'}]
            elif phase=='use':
                for q in p.get('historically_possible_routine_revisions',[]):
                    if q['basis']['operation']==course_operation:
                        ctl['applications']=deepcopy(q.get('historically_available_regulatory_methods',[]))
                        if ctl['applications'] and mode!='decline_use':cs=[{'kind':'REVISE_RECURRENT_ROUTINE','basis':q['basis'],'mode':'RESIZE','dose':{'hours_per_active_day':.5,'provisional_exposure_fraction':1.},'regulatory_method_ref':ctl['applications'][0]['method_ref']}]
            elif phase=='descendant':
                ctl['uses']=deepcopy(p.get('historically_exercised_regulatory_method_sources',[]))
                if ctl['uses'] and mode!='decline_descendant':
                    q=ctl['uses'][0];e=p['experience'];sign=next(c for c in e['perceived_cues'] if c.get('kind')=='performed_'+descendant_operation.lower() and c.get('source_actor')=='mother')
                    cs=[{'kind':'ADD_FORM','form':{'id':'reconsidered_movement','kind':'PRACTICE','content':('Reflective time organization can make room for other own movement' if course_operation=='REST' else 'Reflective time organization can make room for bodily recovery'),'cues':['performed_'+descendant_operation.lower()],'enables':[descendant_operation],'scope':{'locations':['workshop']},'access':'tacit'},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[q['prior_episode_ref']],'source_form_refs':[q['method_ref']]},'new_undertaking':{'id':'reconsidered-movement','object':('Develop movement in its own right' if course_operation=='REST' else 'Develop recovery in its own right'),'motive':'Find other own ways of spending time','means':[descendant_operation],'priority':.8}}]
            ans={'task':task,'candidates':cs}
            return dispatch(task,p,ans,phase) if dispatch and cs and phase in ('form','use','descendant') else ans
        with TemporaryDirectory() as d:
            db=str(Path(d)/'life');svc=ValidatingSemanticService(CallbackLLMProvider(model));r=ConstitutiveRuntime(db,semantic=svc)
            def a():return r.ledger.actor('mother')[1]
            def w():return r.ledger.world()[1]
            def step(phase,op):
                ctl['phase']=phase;out=r.step('mother');ctl['phase']='quiet';self.assertEqual((out['attempt'],out['status']),(op,'PERFORMED'));return out
            def rt_capture(actor,experience,event_ref,candidates,**kw):
                if ctl['phase'] in ('form','use','descendant') and candidates and actor['id']=='mother':captured.append((ctl['phase'],deepcopy(actor),deepcopy(experience),event_ref,deepcopy(candidates),deepcopy(kw),deepcopy(w())))
                return (observer(native,actor,experience,event_ref,candidates,**kw) if observer and ctl['phase'] in ('form','use','descendant') and candidates and actor['id']=='mother' else native(actor,experience,event_ref,candidates,**kw))
            from um_sorok_organism import runtime as rm
            native=rm.admit
            try:
                world,people=fixture();program=world['dependent_care_programs']['nursery'];ref=care_time_notice_ref(program);desk=notice_ref('workshop');program.update(duration=60,supplemental_guardian_care={'policy':SUPPLEMENTAL_POLICY,'pairs':[{'guardian':'mother','child':'nadia'}],'statement_notice_ref':ref});world['sites']['workshop'].update(ordinary_lived_course=LIVED_COURSE_POLICY,prospective_course_statement_notice_ref=desk);world['public_notices']=[{'id':ref,'location':'workshop','public':True,'origin_rule_ref':program['id'],'public_text':'Own care time statements.','public_terms':['care_time_inquiry']},{'id':desk,'location':'workshop','public':True,'origin_rule_ref':'workshop','public_text':'Own course statements.','public_terms':['own_course_inquiry']}];world['holdings']['mother']['food']=stock+3
                for x in people:
                    if x['id']=='mother':x['projects'] += [{'id':'own-meals','object':'own nourishment','means':['EAT'],'status':'active'},{'id':'recovery','object':'recover bodily capacity','means':[course_operation],'status':'active'},{'id':'movement','object':'move and explore','means':[descendant_operation],'status':'active'}]
                    if x['id']=='neighbor':x['projects'].append({'id':'nursery-care','object':'care','means':['CARE'],'status':'active'})
                r.ledger.initialize(world,people);do(r,'mother','CARRY_CHILD','nadia','workshop');_,o=offer(r);do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)
                for _ in range(3):step('rest_train',course_operation)
                for _ in range(3):step('train','EAT')
                meal,=[q for q in acquired_routine_processes(w()) if q['kind']=='QUALIFIED_SELF_MEAL'];rr=meal['source_ref'];start=w()['clock'];rows=[]
                for aid,h in [('mother',16),('neighbor',4)]:
                    src=r.register_historical_routine_source({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':aid,'location':'workshop','start_clock':start,'end_clock':start+45,'max_hours_per_active_day':h,'description':'qualified care'})
                    rows.append({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':aid,'recipient':'nadia','location':'workshop','source_ref':src['source_ref'],'hours_per_active_day':h,'provisional_exposure_fraction':1.})
                r.background(2,rows);self.assertEqual(do(r,'mother','INSPECT',obj=ref)['status'],'PERFORMED');r.background(2,rows,electing_actor_ids=['mother'])
                if mode=='no_inspect':do(r,'mother','WAIT')
                else:step('inspect','INSPECT')
                prior=next(q for p in a()['projects'] for q in p.get('recurrent_routines',[]) if q['id']==rr).get('revisions',[])
                positive=stock<2 and mode not in ('no_inspect','decline_revision')
                self.assertEqual(bool(prior),positive)
                if prior:
                    self.assertEqual(prior[0]['basis']['own_attempt']['selected_project_refs'],[]);self.assertTrue(statement_revision_standing(w(),a(),prior[0]))
                do(r,'mother','INSPECT',obj=ref);r.background(2,rows,electing_actor_ids=['mother'])
                rest=next(q for q in acquired_routine_processes(w()) if q['kind']==('QUALIFIED_REST_RECOVERY' if course_operation=='REST' else 'QUALIFIED_ROUTINE_PRACTICE'));rp={**rest,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'}
                if mode!='no_local':r.background(2,[rp])
                with patch.object(rm,'admit',side_effect=rt_capture):step('form',course_operation)
                expected=positive and mode!='no_local' and mode!='decline_method';self.assertEqual(bool(ctl['methods']),positive and mode!='no_local');forms=[f for f in a()['forms'].values() if f.get('routine_reorganization_basis')];self.assertEqual(bool(forms),expected)
                snap=(w(),a());r.close();r=ConstitutiveRuntime(db,semantic=svc);self.assertEqual((w(),a()),snap)
                if course_operation=='PRACTICE':
                    for _ in range(2):self.assertEqual(do(r,'mother','REST')['status'],'PERFORMED')
                with patch.object(rm,'admit',side_effect=rt_capture):step('use',course_operation)
                applied=expected and mode!='decline_use';self.assertEqual(bool(ctl['applications']),expected)
                result=r.background(2,[rp]);last=next(q for p in a()['projects'] for q in p.get('recurrent_routines',[]) if q['operation']==course_operation)['modeled_course_receipts'][-1];self.assertEqual(last['period_ref'],result['period']['id']);self.assertEqual(last['own_modeled_hours'],1. if applied else 2.)
                with patch.object(rm,'admit',side_effect=rt_capture):step('descendant',descendant_operation)
                formed=applied and mode!='decline_descendant';self.assertEqual(bool(ctl['uses']),applied);self.assertEqual('reconsidered_movement' in a()['forms'],formed)
                if expected:
                    f=forms[0];self.assertTrue(method_standing(a(),f));self.assertTrue(method_world_standing(w(),a(),f))
                    # Original distinct course is not the statement's own meal period
                    # or the later method application. Conserve all three separately.
                    origin_period=f['routine_reorganization_basis']['period_ref']
                    for cut in ('period','allocation','rest_effect','process','routine_registry'):
                        ww,aa=deepcopy(w()),deepcopy(a())
                        pp=next(p for p in ww['historical_periods'] if p['id']==origin_period)
                        ar=pp['qualified_material_time_allocation_ref'];rid=f['routine_reorganization_basis']['lived_routine_ref']
                        if cut=='period':ww['historical_periods'].remove(pp)
                        elif cut=='allocation':ww['historical_time_allocations']=[q for q in ww['historical_time_allocations'] if q['id']!=ar]
                        elif cut=='rest_effect':next(q for q in ww['historical_time_allocations'] if q['id']==ar)[effect_key]=[]
                        elif cut=='process':pp['processes']=[q for q in pp['processes'] if q.get('source_ref')!=rid]
                        else:del ww['routine_source_registry'][rid]
                        self.assertTrue(method_standing(aa,f),cut)
                        self.assertFalse(method_world_standing(ww,aa,f),cut)
                        fcap=next(t for t in captured if t[0]=='form');_,before,e,event,_,kw,_=fcap
                        self.assertTrue(possible_regulatory_methods(statement_method_world_view(w(),before),e,event))
                        self.assertFalse(possible_regulatory_methods(statement_method_world_view(ww,before),e,event),cut)
                        if formed:self.assertFalse(historical_form_standing(materialize(aa,ww),aa['forms']['reconsidered_movement']),cut)
                    source=prior[0]['basis']['own_course_statement_basis']
                    for cut in ('cue','occurrence','registry','delivery','part','path'):
                        ww,aa=deepcopy(w()),deepcopy(a())
                        if cut=='cue':ww['cues']=[q for q in ww['cues'] if q['id']!=source['statement_cue_ref']]
                        elif cut=='occurrence':ww['public_history']=[q for q in ww['public_history'] if q.get('primary_occurrence_cue_ref')!=source['statement_cue_ref']]
                        elif cut=='registry':ww['routine_source_registry'][rr]['revisions']=[]
                        elif cut=='delivery':next(q for q in ww['material_self_meal_periods'] if q['source_ref']==rr)['consumed_food_units']=99.
                        elif cut=='part':aa['participation_history']=[q for q in aa['participation_history'] if q['id']!=source['statement_participation_ref']]
                        else:aa['evidence_paths']=[q for q in aa['evidence_paths'] if q['event']!=source['statement_event_ref']]
                        self.assertFalse(method_world_standing(ww,aa,f),cut)
                        if formed:self.assertFalse(historical_form_standing(materialize(aa,ww),aa['forms']['reconsidered_movement']),cut)
                    if formed:
                        self.assertTrue(historical_form_standing(materialize(a(),w()),a()['forms']['reconsidered_movement']))
                        for cut in ('application','allocation','rest_effect'):
                            ww,aa=deepcopy(w()),deepcopy(a())
                            pp=next(p for p in ww['historical_periods'] if p['id']==last['period_ref'])
                            if cut=='application':pp['routine_revision_material_applications']=[]
                            elif cut=='allocation':ww['historical_time_allocations']=[q for q in ww['historical_time_allocations'] if q['id']!=last['allocation_ref']]
                            else:next(q for q in ww['historical_time_allocations'] if q['id']==last['allocation_ref'])[effect_key]=[]
                            self.assertTrue(method_world_standing(ww,aa,f),cut)
                            self.assertFalse(historical_form_standing(materialize(aa,ww),aa['forms']['reconsidered_movement']),cut)
                    keys={'form':'issued_statement_methods','use':'issued_statement_method_applications','descendant':'issued_statement_method_uses'}
                    errors={'form':'REGULATORY_METHOD_UNISSUED_STATEMENT_ORIGIN','use':'LIVED_ROUTINE_REVISION_UNISSUED_STATEMENT_METHOD','descendant':'UNISSUED_STATEMENT_METHOD_EXERCISE'}
                    for phase,actor,e,event,cs,kw,ww in captured:
                        if phase not in keys:continue
                        key=keys[phase];self.assertTrue(kw[key]);bad=deepcopy(actor);snap=deepcopy(bad);kw[key]=[]
                        with self.assertRaisesRegex(InvalidDevelopment,errors[phase]):admit(bad,e,event,cs,**kw)
                        self.assertEqual(bad,snap)
                self.assertTrue(r.verify()['valid']);snap=(w(),a());r.close();r=ConstitutiveRuntime(db,semantic=svc);self.assertEqual((w(),a()),snap)
                step('cold',descendant_operation if formed else 'WAIT');self.assertEqual(bool(ctl['selected']),formed);self.assertTrue(r.verify()['valid'])
                return {'world':w(),'actors':r.ledger.actors(),'events':r.ledger.events()}
            finally:r.close()

    def test_actual_report_method_application_further_formation(self):
        for stock,mode in ((1,'partial'),(0,'empty'),(2,'full'),(0,'decline_revision'),(0,'no_inspect'),(0,'no_local'),(0,'decline_method'),(0,'decline_use'),(0,'decline_descendant')):
            with self.subTest(mode=mode):self.arm(stock,mode)

    def test_exact_native_issuer_and_profile_replay(self):
        from dataclasses import replace
        from test_inference_handoffs_r1 import SONNET,DEEP,opts,body,reply
        from um_sorok_organism.inference_lab import WorkloadCapture,ExactTapeProvider
        from um_sorok_organism.inference_lab_admission import AdmissionCapture,verify_admissions
        from um_sorok_organism.inference_handoffs import expand_development_decisions
        from um_sorok_organism.live_psychological_llm import ExplicitJSONLLMProvider,expand_actor_wire_request
        from um_sorok_organism.types import digest
        head='89f3502bc8a83e6b966209571c969598b0885586'
        baseline=self.arm(0,'empty')
        for i,profile in enumerate((SONNET,DEEP)):
            cap=WorkloadCapture(source_head=head,fixture='HA_STATEMENT_METHOD_HB181',sourcefree_fixture_attested=True)
            observer=AdmissionCapture(cap)
            def dispatch(task,p,expected,phase):
                c=expected['candidates'][0]
                if phase=='form':
                    field='historically_possible_regulatory_methods';idx=next(i for i,q in enumerate(p[field]) if q['basis_ref']==c['routine_reorganization_basis_ref']);construct='REGULATORY_METHOD';aug={k:v for k,v in c.items() if k not in ('kind','routine_reorganization_basis_ref','historical_source_ref','perceived_cue_ref')}
                elif phase=='use':
                    field='historically_possible_routine_revisions';idx=next(i for i,q in enumerate(p[field]) if q['basis']==c['basis']);construct='ROUTINE_REVISION';aug={k:v for k,v in c.items() if k not in ('kind','basis')}
                else:field=None
                decision={'task':'development','decisions':[{'offer':field,'index':idx,'construct':construct,'augment':aug} if field else {'candidate':c}]}
                self.assertEqual(expand_development_decisions(p,decision),expected)
                def transport(w):
                    self.assertEqual(expand_actor_wire_request(body(w)),{'task':task,'actor_source_packet':p})
                    return reply(profile,decision)
                provider=ExplicitJSONLLMProvider(**opts(replace(profile,development_scaffold=True)),transport=transport,compact_exact_packet=True,compact_structured_packet=True)
                actual=cap.invoke(provider,task,p);self.assertEqual(actual,expected);return actual
            state=self.arm(0,'empty',dispatch,observer.invoke)
            self.assertEqual(state,baseline)
            doc=cap.document(owner_state_sha256=digest(state));wit=observer.document(doc,state)
            self.assertEqual(len(verify_admissions(doc,wit)),3)
            for key in ('issued_statement_methods','issued_statement_method_applications','issued_statement_method_uses'):
                bad=deepcopy(wit);row=next(q for q in bad['payload']['rows'] if q['issued_psychological_evidence'][key]);row['issued_psychological_evidence'][key]=[];bad['sha256']=digest(bad['payload'])
                with self.assertRaisesRegex(ValueError,'LAB_ADMISSION_ISSUER_MISMATCH'):verify_admissions(doc,bad)
            tape=ExactTapeProvider(doc,source_head=head,original_grade='SOURCEFREE_SELECTED_DEVELOPMENT')
            replay=self.arm(0,'empty',lambda t,p,expected,phase:tape.propose(t,p));tape.finish();self.assertEqual(replay,state)
            print('STATEMENT_METHOD_NATIVE_MOCK_TAPE',i,digest(state),flush=True)

    def test_supported_practice_as_distinct_course_and_application(self):
        for stock,mode in ((0,'empty'),(0,'decline_method'),(0,'decline_use'),(0,'decline_descendant'),(0,'no_local')):
            with self.subTest(mode=mode):self.arm(stock,mode,course_operation='PRACTICE')
