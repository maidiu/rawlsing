"""Actual nonproject received action/effect/interval, independently settled reentry."""
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,canonical,digest,stable_id
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ambient_sensory import actor_ambient_access
from um_sorok_organism.preproject_agency import RECEIVED_COURSE,COURSE_CHOICE_FIELD,_course_origin,_own_action_effect,_course_episode,project_received_course_expectations
from um_sorok_organism.constitution import compose,materialize,actor_access
from test_h129_native_ordinary_material_sense import habitat
from um_sorok_organism.development import InvalidDevelopment
from unittest.mock import patch
import um_sorok_organism.runtime as native
import json

def need(x,msg):
    if not x:raise RuntimeError(msg)

def arm(mode):
    ctl={'op':'TURN_OBJECT','object':'tile','probe':False,'acquire':True};offers=[];choices=[];out={}
    def cb(task,p):
        if task=='expression':return {'task':task,'surface':'Ordinary life.'}
        if task=='actor_attempt':
            rows=p.get('practical_options',[])
            if ctl['probe']:
                own=[o for o in rows if o.get('grounds_status')=='ACQUIRED_RECEIVED_COURSE_CONTINUATION']
                choices.append(deepcopy(own))
                if own and mode!='decline_use':return {'task':task,'practical_option_id':own[0]['option_id']}
                return {'task':task,'action':'REST'}
            rows=[o for o in rows if o.get('operation')==ctl['op'] and o.get('world_request',{}).get('material_object_ref')==ctl['object'] and o.get('grounds_status')!='ACQUIRED_RECEIVED_COURSE_CONTINUATION']
            need(len(rows)==1,('practical choice',ctl,rows));return {'task':task,'practical_option_id':rows[0]['option_id']}
        if task=='development':
            qs=p.get('historically_possible_received_course_anticipations',[])
            if qs:offers.append(deepcopy(qs))
            if qs and ctl['acquire'] and mode!='decline':
                need(len(qs)==1,'source ambiguity');c=deepcopy(qs[0])
                from um_sorok_organism.inference_handoffs import expand_development_decisions
                field='historically_possible_received_course_anticipations'
                c=expand_development_decisions(p,{'task':'development','decisions':[{'offer':field,'index':0,'construct':'EXACT','augment':{}}]})['candidates'][0]
                need(c==qs[0],'exact wire')
                try:expand_development_decisions(p,{'task':'development','decisions':[{'offer':field,'index':0,'construct':'EXACT','augment':{'possible_operation':'SING'}}]})
                except ValueError:pass
                else:raise RuntimeError('wire augmentation accepted')
                if mode=='forge':c['received_course_basis']['interval']['event_ref']='invented'
                return {'task':task,'candidates':[c]}
            return {'task':task,'candidates':[]}
        raise RuntimeError(task)
    svc=ValidatingSemanticService(CallbackLLMProvider(cb))
    with TemporaryDirectory() as d:
        db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=svc)
        def a():return r.ledger.actor('child')[1]
        def w():return r.ledger.world()[1]
        def step(aid,op,obj=None):
            ctl.update(op=op,object=obj,probe=False);q=r.step(aid);need((q['attempt'],q['status'])==(op,'PERFORMED'),q);return q
        def orient():
            sounds=[q for q in actor_ambient_access(w(),a(),'home') if q.get('material_sound_cue_ref')];need(len(sounds)==1,('present sound',sounds));return step('child','ORIENT',sounds[0]['ambient_feature_ref'])
        def cycle(aid,obj):
            step(aid,'TURN_OBJECT',obj);return orient()
        def rows(ca=None,cw=None):
            ca=a() if ca is None else ca;cw=w() if cw is None else cw
            return [alt for o in compose(materialize(ca,cw),actor_access(ca,cw)).candidate_actions for alt in o.get('practical_alternatives',[]) if alt.get('grounds_status')=='ACQUIRED_RECEIVED_COURSE_CONTINUATION']
        try:
            ww=habitat();ww['sites']['home']['ordinary_environment']['phases']=[{'ticks':100,'light':'lit','sound_path':'audible'},{'ticks':1,'light':'dark','sound_path':'blocked'}];tile=ww['material_objects']['tile'];tile['ordinary_handling']['participants']=['a','child'];metal=deepcopy(tile);metal['id']='metal';metal['ordinary_handling']['source_ref']='metal-physical';metal['ordinary_sound']['source_ref']='physical-metal';metal['ordinary_sound']['operations']['TURN_OBJECT']['quality']='a metallic rattle';ww['material_objects']['metal']=metal
            c=newborn('child','Nadia');c['age_days']=270;c['body']['motor']=.30;r.ledger.initialize(ww,[adult('a','A'),c])
            cycle('a','tile');cycle('child','tile')
            step('child','REST' if mode=='no_interval' else 'WAIT')
            step('child','TURN_OBJECT','tile');before=deepcopy((w(),a(),r.ledger.events()))
            if mode in ('forge','missingissuer'):
                orig=native.admit
                def missing(*args,**kwargs):return orig(*args,**{**kwargs,'issued_received_courses':()})
                try:
                    if mode=='missingissuer':
                        with patch.object(native,'admit',missing):orient()
                    else:orient()
                except InvalidDevelopment as e:need('UNISSUED_RECEIVED_ACTION_EFFECT_COURSE' in str(e),str(e));need((w(),a(),r.ledger.events())==before,'non-atomic refusal');out['atomic_refusal']=True;return out
                else:raise RuntimeError('forged course admitted')
            if mode=='accept':
                from um_sorok_organism.inference_lab import WorkloadCapture
                from um_sorok_organism.inference_lab_admission import AdmissionCapture,verify_admissions
                cap=WorkloadCapture(source_head='89f3502bc8a83e6b966209571c969598b0885586',fixture='HB186_RECEIVED_COURSE',sourcefree_fixture_attested=True)
                obs=AdmissionCapture(cap);orig=native.admit;propose=CallbackLLMProvider.propose;pending=[False];scratch=[]
                class Direct:
                    def __init__(self,p):self.provider=p
                    def propose(self,task,packet):return propose(self.provider,task,packet)
                def bridge(provider,task,p):
                    if task=='development' and p.get('historically_possible_received_course_anticipations'):
                        ans=cap.invoke(Direct(provider),task,p);pending[0]=True;return ans
                    return propose(provider,task,p)
                def observe(*args,**kw):
                    if pending[0]:
                        pending[0]=False;scratch.append((deepcopy(args),deepcopy(kw)));return obs.invoke(orig,*args,**kw)
                    return orig(*args,**kw)
                with patch.object(CallbackLLMProvider,'propose',bridge),patch.object(native,'admit',observe):orient()
                state={'world':w(),'actors':r.ledger.actors(),'events':r.ledger.events()};doc=cap.document(owner_state_sha256=digest(state));wit=obs.document(doc,state)
                need(len(verify_admissions(doc,wit))==1,'actual admission replay');key='issued_received_courses'
                need(len(wit['payload']['rows'][0]['issued_psychological_evidence'][key])==1,'missing actual issuer')
                for mutation in ('missing','empty','tampered'):
                    bad=deepcopy(wit);e=bad['payload']['rows'][0]['issued_psychological_evidence']
                    if mutation=='missing':del e[key]
                    elif mutation=='empty':e[key]=[]
                    else:e[key][0]['received_course_basis']['interval']['event_ref']='invented'
                    bad['sha256']=digest(bad['payload'])
                    try:verify_admissions(doc,bad)
                    except ValueError as ex:need('LAB_ADMISSION_ISSUER_MISMATCH' in str(ex),str(ex))
                    else:raise RuntimeError('false capture accepted')
                args,kw=scratch[0];b=kw[key][0]['received_course_basis'];cut=deepcopy(args[0]);cut['evidence_paths']=[p for p in cut['evidence_paths'] if p['event']!=b['interval']['event_ref']];frozen=deepcopy(cut)
                try:orig(cut,*args[1:],**kw)
                except InvalidDevelopment as ex:need('UNQUALIFIED_RECEIVED_ACTION_EFFECT_COURSE' in str(ex),str(ex));need(cut==frozen,'scratch not atomic')
                else:raise RuntimeError('severed local receipt admitted')
                out['capture_replay']=True;out['issuer_controls']=3;out['scratch_cut_refused']=True
            else:orient()
            basis=_course_origin(w(),a(),7,'home');expected=mode!='no_interval';need(bool(basis)==expected,('basis',basis,[(e['clock'],e['actor_felt_attempt']) for e in a()['lived_genesis_episodes']],w()['public_history'][-3:]));need(bool(offers)==expected,'offer mismatch')
            records=[e for e in a()['expectations'] if e.get('acquisition')==RECEIVED_COURSE];formed=mode not in ('decline','no_interval');need(bool(records)==formed,'formation');out['formed']=formed;out['offers']=len(offers);out['initial_clock']=w()['clock'];need(not a()['forms'] and not a()['projects'],'project inferred');need(not rows(),'origin treated as fresh use')
            ctl['acquire']=False
            # Actual independent Other leaves. No other response required for re-use.
            need(r.step('a',requested_action='MOVE',object_ref='workshop')['status']=='PERFORMED','other move')
            cycle('child','tile' if mode=='same' else 'metal') if mode!='other' else None
            if mode=='other':
                need(r.step('a',requested_action='MOVE',object_ref='home')['status']=='PERFORMED','other return');cycle('a','metal')
            selected=rows();expected_use=formed and mode!='other';need(bool(selected)==expected_use,('new projection',mode,selected));out['new_current']=bool(selected)
            if selected:
                b=selected[0]['received_course_continuation'];out['quality']=b['received_course']['received_quality'];need(b['operation']=='WAIT','incorrect phase');need(b['received_course']['own_selected_object_ref']==('tile' if mode=='same' else 'metal'),'object laundering')
                # Past sound is not currently accessible once the clock advances.
                r.close();r=ConstitutiveRuntime(db,semantic=svc);need(rows()==selected,'cold current mismatch')
                record=records[0];source=record['received_course_basis'];cuts=[]
                for cut in ('earlier_turn','earlier_orientation','interval','later_orientation','other_orientation','actual_sound','current_orientation','source_option'):
                    aa=deepcopy(a());world=deepcopy(w());
                    ids={'earlier_turn':source['earlier_own_course']['turn']['event_ref'],'earlier_orientation':source['earlier_own_course']['orientation']['event_ref'],'interval':source['interval']['event_ref'],'later_orientation':source['later_own_course']['orientation']['event_ref'],'other_orientation':source['other_received_occasion']['orientation']['event_ref'],'current_orientation':b['received_course']['orientation']['event_ref']}
                    if cut in ids:aa['evidence_paths']=[p for p in aa['evidence_paths'] if p['event']!=ids[cut]]
                    elif cut=='source_option':next(p for p in aa['evidence_paths'] if p['event']==source['earlier_own_course']['turn']['event_ref'])['practical_option_ref']='forged'
                    else:
                        path=next(p for p in aa['evidence_paths'] if p['event']==source['earlier_own_course']['orientation']['event_ref']);sound=path['received_oriented_material_sound_analytic_only']['material_sound_cue_ref'];world['cues']=[q for q in world['cues'] if q['id']!=sound]
                    need(not rows(aa,world),('accepted source cut',cut));need(any(e['id']==record['id'] for e in aa['expectations']),'raw history lost');cuts.append(cut)
                out['cuts']=cuts
            ctl.update(probe=True);q=r.step('child');want='WAIT' if expected_use and mode!='decline_use' else 'REST';need((q['attempt'],q['status'])==(want,'PERFORMED'),('interval choice',mode,q));out['next_action']=q['attempt'];later=rows();want_return=want=='WAIT';need(bool(later)==want_return,('continuation',mode,later));out['continuation']=bool(later)
            if want_return:
                b=later[0]['received_course_continuation'];need(b['operation']=='TURN_OBJECT','bad continuation')
                raw=a()['evidence_paths'][-1];need(raw.get(COURSE_CHOICE_FIELD),'no explicit selected interval receipt')
                ca=deepcopy(a());ca['body']['rest']=.001;need(not rows(ca,w()),'fatigue confers turn')
                ca=deepcopy(a());ca['evidence_paths'][-1].pop(COURSE_CHOICE_FIELD);need(not rows(ca,w()),'unselected interval continuation')
                q=r.step('child');need((q['attempt'],q['status'])==('TURN_OBJECT','PERFORMED'),q);out['later_action']=q['attempt'];out['later_object']=w()['public_history'][-1]['object_ref'];need(out['later_object']==b['object_ref'],'object substituted');need(w()['public_history'][-1].get('material_sound_cue_ref'),'no actual renewed emission')
                orient();need(rows() and rows()[0]['operation']=='WAIT','new actual course not renewable')
                ca=deepcopy(a());ca['evidence_paths']=[p for p in ca['evidence_paths'] if p['event']!=raw['event']];need(not rows(ca,w()),'renewed course laundered severed elected interval');out['renewed_interval_cut']=True
            need(r.verify()['valid'],'ledger invalid');return out
        finally:r.close()

if __name__=='__main__':
    import sys
    modes=sys.argv[1:] or ('accept','same','decline','no_interval','other','decline_use','forge','missingissuer')
    print(json.dumps({m:arm(m) for m in modes},sort_keys=True,indent=2))
