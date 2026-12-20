"""Actual interrupted material course and separately answered nonverbal call."""
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism.development import InvalidDevelopment
import um_sorok_organism.runtime as native
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,canonical,digest
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ambient_sensory import actor_ambient_access
from um_sorok_organism.preproject_agency import RECEIVED_COURSE,INTERRUPTED_COURSE,COURSE_CHOICE_FIELD,_interruption_basis
from um_sorok_organism.constitution import compose,materialize,actor_access
from test_h129_native_ordinary_material_sense import habitat
import json,sys

def need(q,msg):
    if not q:raise RuntimeError(msg)

def arm(mode='answer'):
    ctl={'op':'SIGNAL','object':None,'target':None,'typed':False,'acquire':True,'reply':'SPEAK'};out={};offers=[]
    def cb(task,p):
        if task=='expression':return {'task':task,'surface':'Ordinary life.'}
        if task=='development':
            qs=p.get('historically_possible_received_course_anticipations',[]);offers.extend(deepcopy(qs))
            if not ctl['acquire'] or not qs:return {'task':task,'candidates':[]}
            from um_sorok_organism.inference_handoffs import expand_development_decisions
            field='historically_possible_received_course_anticipations'
            c=expand_development_decisions(p,{'task':'development','decisions':[{'offer':field,'index':0,'construct':'EXACT','augment':{}}]})['candidates'][0]
            need(c==qs[0],'exact wire')
            if 'interrupted_response_basis' in c and mode=='forge':c['interrupted_response_basis']['responder_ref']='invented'
            return {'task':task,'candidates':[c]}
        if task=='actor_attempt':
            if p.get('requesting_actor'):return {'task':task,'action':ctl['reply']}
            rows=[q for q in p.get('practical_options',[]) if q.get('operation')==ctl['op'] and q.get('world_request',{}).get('material_object_ref')==ctl['object'] and q.get('world_request',{}).get('addressed_party_ref')==ctl['target'] and (q.get('grounds_status')=='ACQUIRED_RECEIVED_COURSE_CONTINUATION')==ctl['typed']]
            if ctl['op']=='SIGNAL' and ctl['target'] is not None:rows=[q for q in rows if q.get('grounds_status')=='PREPROJECT_ORDINARY_VOCAL_EXPLORATION']
            need(len(rows)==1,('actual option',ctl,rows));return {'task':task,'practical_option_id':rows[0]['option_id']}
        raise RuntimeError(task)
    svc=ValidatingSemanticService(CallbackLLMProvider(cb))
    with TemporaryDirectory() as d:
        r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=svc)
        def a():return r.ledger.actor('child')[1]
        def w():return r.ledger.world()[1]
        def rows():return [x for q in compose(materialize(a(),w()),actor_access(a(),w())).candidate_actions for x in q.get('practical_alternatives',[])]
        def step(aid,op,obj=None,target=None,typed=False):
            ctl.update(op=op,object=obj,target=target,typed=typed);q=r.step(aid);need(q['attempt']==op,q);return q
        def performed(*args,**kw):
            q=step(*args,**kw);need(q['status']=='PERFORMED',q);return q
        def orient():
            ss=[q for q in actor_ambient_access(w(),a(),'home') if q.get('material_sound_cue_ref')];need(len(ss)==1,ss);return performed('child','ORIENT',ss[0]['ambient_feature_ref'])
        def cycle(aid,obj):performed(aid,'TURN_OBJECT',obj);return orient()
        try:
            ww=habitat();ww['sites']['home']['ordinary_environment']['phases']=[{'ticks':1000,'light':'lit','sound_path':'audible'},{'ticks':1,'light':'dark','sound_path':'blocked'}];ww['sites']['workshop']['ordinary_surfaces']=['table'];tile=ww['material_objects']['tile'];tile['ordinary_handling']['participants']=['a','child','b'];tile['ordinary_handling']['destinations']=['home','workshop'];metal=deepcopy(tile);metal['id']='metal';metal['ordinary_handling']['source_ref']='metal-physical';metal['ordinary_handling']['destinations']=['home','workshop'];metal['ordinary_sound']['source_ref']='physical-metal';metal['ordinary_sound']['operations']['TURN_OBJECT']['quality']='metallic rattle';ww['material_objects']['metal']=metal
            c=newborn('child','Nadia');c['age_days']=270;c['body']['motor']=.30;speaker=adult('a','A');speaker['projects']=[{'id':'speech','object':'ordinary vocal activity','means':['SPEAK'],'priority':.2,'cue_terms':['home'],'status':'active'}];r.ledger.initialize(ww,[speaker,adult('b','B'),c]);performed('child','SIGNAL');ref=next(q['id'] for q in a()['power_exercises'] if q['operation']=='SIGNAL' and q.get('actor_selected_preproject_exercise'));start=w()['clock'];src=r.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'child','location':'home','start_clock':start,'end_clock':start+2,'max_hours_per_active_day':1,'description':'bounded ordinary bodily exploration','operation':'SIGNAL','preproject_exercise_ref':ref})['source_ref'];r.background(2,[{'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'child','location':'home','source_ref':src,'hours_per_active_day':1,'provisional_exposure_fraction':1.,'operation':'SIGNAL','mode':'SOLO_COMPONENT_PRACTICE','preproject_exercise_ref':ref}]);
            cycle('a','tile');cycle('child','tile');performed('child','WAIT');cycle('child','tile');need(any(q.get('acquisition')==RECEIVED_COURSE for q in a()['expectations']),'no acquisition');ctl['acquire']=False
            if mode=='no_alternate':
                need(r.step('b',requested_action='CARRY_OBJECT',object_ref='tile',target='workshop')['status']=='PERFORMED','remove alternate');need(r.step('b',requested_action='MOVE',object_ref='home')['status']=='PERFORMED','independent return')
            cycle('child','metal');performed('child','WAIT',typed=mode!='plain_wait');wait=deepcopy(a()['evidence_paths'][-1]);out['typed_wait']=COURSE_CHOICE_FIELD in wait
            q=r.step('b',requested_action='CARRY_OBJECT',object_ref='metal',target='workshop') if mode!='no_removal' else r.step('b',requested_action='WAIT');need(q['status']=='PERFORMED',q)
            absent=not any(x.get('operation')=='TURN_OBJECT' and x.get('world_request',{}).get('material_object_ref')=='metal' for x in rows());need(absent==(mode!='no_removal'),'original material availability');out['original_absent']=absent
            ctl['reply']='WAIT' if mode=='no_answer' else 'SPEAK';ctl['acquire']=mode!='decline'
            def call():return step('child','SIGNAL',target='a') if mode!='requested' else r.step('child',requested_action='SIGNAL',target='a')
            if mode in ('forge','missingissuer'):
                orig=native.admit;frozen=deepcopy((w(),r.ledger.actors(),r.ledger.events()))
                def missing(*args,**kwargs):return orig(*args,**{**kwargs,'issued_received_courses':()})
                try:
                    if mode=='missingissuer':
                        with patch.object(native,'admit',missing):call()
                    else:call()
                except InvalidDevelopment as e:need('UNISSUED_INTERRUPTED_RESPONSE_COURSE' in str(e),str(e));need((w(),r.ledger.actors(),r.ledger.events())==frozen,'not atomic');return {'atomic_refusal':True}
                else:raise RuntimeError('false source admitted')
            if mode=='answer':
                from um_sorok_organism.inference_lab import WorkloadCapture
                from um_sorok_organism.inference_lab_admission import AdmissionCapture,verify_admissions
                cap=WorkloadCapture(source_head='89f3502bc8a83e6b966209571c969598b0885586',fixture='HB187_INTERRUPTED_RESPONSE',sourcefree_fixture_attested=True)
                obs=AdmissionCapture(cap);orig=native.admit;propose=CallbackLLMProvider.propose;pending=[False];scratch=[]
                class Direct:
                    def __init__(self,p):self.provider=p
                    def propose(self,task,packet):return propose(self.provider,task,packet)
                def bridge(provider,task,p):
                    if task=='development' and any('interrupted_response_basis' in c for c in p.get('historically_possible_received_course_anticipations',[])):
                        ans=cap.invoke(Direct(provider),task,p);pending[0]=True;return ans
                    return propose(provider,task,p)
                def observe(*args,**kw):
                    if pending[0]:pending[0]=False;scratch.append((deepcopy(args),deepcopy(kw)));return obs.invoke(orig,*args,**kw)
                    return orig(*args,**kw)
                with patch.object(CallbackLLMProvider,'propose',bridge),patch.object(native,'admit',observe):q=call()
                state={'world':w(),'actors':r.ledger.actors(),'events':r.ledger.events()};doc=cap.document(owner_state_sha256=digest(state));wit=obs.document(doc,state);need(len(verify_admissions(doc,wit))==1,'actual admission replay');key='issued_received_courses'
                for mutation in ('missing','empty','tampered'):
                    bad=deepcopy(wit);e=bad['payload']['rows'][0]['issued_psychological_evidence']
                    if mutation=='missing':del e[key]
                    elif mutation=='empty':e[key]=[]
                    else:e[key][0]['interrupted_response_basis']['responder_ref']='invented'
                    bad['sha256']=digest(bad['payload'])
                    try:verify_admissions(doc,bad)
                    except ValueError as ex:need('LAB_ADMISSION_ISSUER_MISMATCH' in str(ex),str(ex))
                    else:raise RuntimeError('false capture accepted')
                args,kw=scratch[0];b=kw[key][0]['interrupted_response_basis'];cut=deepcopy(args[0]);cut['evidence_paths']=[p for p in cut['evidence_paths'] if p['event']!=b['own_course']['turn']['event_ref']];frozen=deepcopy(cut)
                try:orig(cut,*args[1:],**kw)
                except InvalidDevelopment as ex:need('UNQUALIFIED_INTERRUPTED_RESPONSE_COURSE' in str(ex),str(ex));need(cut==frozen,'scratch not atomic')
                else:raise RuntimeError('severed own source admitted')
                out.update(capture_replay=True,issuer_controls=3,scratch_cut_refused=True)
            else:q=call()
            ctl['acquire']=False
            out.update(reply=q['coactor'],status=q['status']);basis=_interruption_basis(w(),a(),w()['clock'],'home');expected=mode in ('answer','decline','restore','repeat','decline_use','no_alternate');need(bool(basis)==expected,('actual new basis',mode,basis));records=[x for x in a()['expectations'] if x.get('acquisition')==INTERRUPTED_COURSE];formed=expected and mode!='decline';need(bool(records)==formed,('formation',mode,records));out['formed']=formed;out['offer']=bool([x for x in offers if 'interrupted_response_basis' in x]);need(out['offer']==expected,'offer vs source');
            def alts(aa=None,ww=None):
                aa=a() if aa is None else aa;ww=w() if ww is None else ww
                return [x for z in compose(materialize(aa,ww),actor_access(aa,ww)).candidate_actions for x in z.get('practical_alternatives',[]) if x.get('received_course_continuation',{}).get('interrupted_response_basis')]
            need(bool(alts())==(formed and mode!='no_alternate'),('recruitment',mode,alts()));out['alternate_available']=bool(alts());need(not a()['forms'] and not a()['projects'],'unearned child project')
            if formed and mode=='no_alternate':performed('child','REST');out['later_action']='REST'
            elif formed:
                rec=records[0];b=rec['interrupted_response_basis'];need(len(alts())==1 and alts()[0]['world_request']['material_object_ref']=='tile','exact alternate');need(basis==b,'origin');cuts=[]
                for cut in ('own_turn','own_sound','wait','speech','vocal','parent','removal','world_response','aggregate'):
                    aa=deepcopy(a());ww=deepcopy(w())
                    if cut in ('own_turn','own_sound','wait'):
                        ev={'own_turn':b['own_course']['turn']['event_ref'],'own_sound':b['own_course']['orientation']['event_ref'],'wait':b['wait']['event_ref']}[cut];aa['evidence_paths']=[x for x in aa['evidence_paths'] if x['event']!=ev]
                    elif cut=='speech':next(x for x in aa['evidence_paths'] if x['event']==b['call']['event_ref'])['received_cue_refs'].remove(b['speech_sign_ref'])
                    elif cut=='vocal':aa['vocal_turn_experiences']=[]
                    elif cut=='parent':aa['expectations']=[x for x in aa['expectations'] if x['id']!=b['prior_expectation_ref']]
                    elif cut=='aggregate':ww['historical_time_allocations']=[]
                    elif cut=='removal':ww['public_history']=[x for x in ww['public_history'] if x.get('ordinary_object_act_ref')!=b['removal_act_ref_analytic_only']]
                    else:next(x for x in ww['public_history'] if x.get('primary_occurrence_cue_ref')==b['call']['sign_ref'])['coactor_action']='WAIT'
                    # Invalid world cache may refuse entire access; that also withholds projection, but not a native ledger edit.
                    try:valid=not alts(aa,ww)
                    except ValueError as e:valid=(cut=='removal' and 'ORDINARY_OBJECT_ACTUAL_SOURCE_MISSING' in str(e))
                    need(valid,('source cut',cut));need(any(x['id']==rec['id'] for x in aa['expectations']),'raw organization deleted');cuts.append(cut)
                out['cuts']=cuts
                if mode=='restore':
                    need(r.step('b',requested_action='CARRY_OBJECT',object_ref='metal',target='home')['status']=='PERFORMED','restore');need(not alts(),'stale response forces alternate');need(any(x['id']==rec['id'] for x in a()['expectations']),'organization erased');performed('child','TURN_OBJECT','metal');out['later_action']='TURN_OBJECT';out['later_object']='metal';out['restored']=True
                elif mode=='decline_use':
                    performed('child','REST');need(not alts(),'stale available reply');out['later_action']='REST'
                else:
                    performed('child','TURN_OBJECT','tile',typed=True);out['later_action']='TURN_OBJECT';out['later_object']=w()['public_history'][-1]['object_ref'];need(out['later_object']=='tile' and w()['material_objects']['metal']['location']=='workshop','reply restored object');orient();need(any(x.get('received_course_continuation',{}).get('operation')=='WAIT' for x in rows()),'new alternative not operative source');out['continued']=True
                    if mode=='repeat':
                        # Independently restore physical availability; then another ordinary start, not a forced response.
                        need(r.step('b',requested_action='CARRY_OBJECT',object_ref='metal',target='home')['status']=='PERFORMED','restore')
                        for _ in range(6):performed('child','REST')
                        cycle('child','metal');performed('child','WAIT',typed=True);need(r.step('b',requested_action='CARRY_OBJECT',object_ref='metal',target='workshop')['status']=='PERFORMED','second removal');performed('child','SIGNAL',target='a');need(len(alts())==1,'second response did not recruit');need(len([x for x in a()['expectations'] if x.get('acquisition')==INTERRUPTED_COURSE])==1,'second unnecessary formation');performed('child','TURN_OBJECT','tile',typed=True);out['second_actual_use']=True
            need(r.verify()['valid'],'ledger');return out
        finally:r.close()
if __name__=='__main__':print(json.dumps({m:arm(m) for m in (sys.argv[1:] or ('answer','decline','no_answer','no_removal','plain_wait','requested','restore','repeat','decline_use','no_alternate','forge','missingissuer'))},sort_keys=True,indent=2))
