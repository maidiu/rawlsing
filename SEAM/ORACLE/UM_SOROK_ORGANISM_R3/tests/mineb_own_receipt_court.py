"""Actual elected acquired child activity as personally received material for adult formation."""
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,digest
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ambient_sensory import actor_ambient_access
from um_sorok_organism.preproject_agency import RECEIVED_COURSE,COURSE_CHOICE_FIELD
from um_sorok_organism.constitution import compose,materialize,actor_access
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.development import InvalidDevelopment
from test_h129_native_ordinary_material_sense import habitat
import json,sys

def need(x,msg):
    if not x:raise RuntimeError(msg)

def arm(mode):
    ctl={'op':'WAIT','obj':None,'typed':False,'stage':'ordinary','prior':None};out={};seen=[]
    def cb(task,p):
        aid=p.get('actor',{}).get('id')
        if task=='expression':return {'task':task,'surface':'Ordinary life.'}
        if task=='actor_attempt':
            rows=p.get('practical_options',[])
            if aid=='a' and ctl['stage']=='later':
                choices=[q for q in rows if q.get('project_id')=='new-care' and q.get('operation')=='REST']
                return {'task':task,'practical_option_id':choices[0]['option_id']} if choices else {'task':task,'action':'WAIT'}
            if aid=='a' and ctl['stage']=='prior':
                choices=[q for q in rows if q.get('project_id')=='prior-care' and q.get('operation')=='CARE']
                need(len(choices)==1,('prior',choices));return {'task':task,'practical_option_id':choices[0]['option_id']}
            choices=[q for q in rows if q.get('operation')==ctl['op'] and q.get('world_request',{}).get('material_object_ref')==ctl['obj'] and q.get('world_request',{}).get('addressed_party_ref') is None and (q.get('grounds_status')=='ACQUIRED_RECEIVED_COURSE_CONTINUATION')==ctl['typed']]
            need(len(choices)==1,('choice',aid,ctl,choices));return {'task':task,'practical_option_id':choices[0]['option_id']}
        if task=='development':
            if aid=='child':return {'task':task,'candidates':p.get('historically_possible_received_course_anticipations',[])}
            if aid=='a' and ctl['stage']=='witness':
                e=p['experience'];cues=[q for q in e.get('perceived_cues',[]) if q.get('kind')=='performed_rest' and q.get('source_actor')=='a'];seen.extend(deepcopy(cues))
                if cues and mode not in ('decline','no_prior'):
                    sign,=cues
                    return {'task':task,'candidates':[{'kind':'ADD_FORM','formation_basis':{'experience_ref':e['ref'],'cue_refs':['invented'] if mode=='forge' else [sign['id']],'prior_episode_refs':[ctl['prior']],'source_form_refs':[],'retain_named_prior_episode_witnesses':True,**({'retain_current_receipt_witness':True} if mode!='legacy' else {})},'form':{'id':'changed-care','kind':'MEDIATOR','content':'Allow a separate restorative interval.','cues':['rest'],'enables':['REST'],'scope':{'locations':['home']},'strength':.8},'new_undertaking':{'id':'new-care','object':'restorative interval','motive':'Allow room for rest','means':['REST'],'priority':.8}}]}
            return {'task':task,'candidates':[]}
        raise RuntimeError(task)
    svc=ValidatingSemanticService(CallbackLLMProvider(cb))
    with TemporaryDirectory() as d:
        db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=svc)
        def a():return r.ledger.actor('a')[1]
        def n():return r.ledger.actor('child')[1]
        def w():return r.ledger.world()[1]
        def step(aid,op,obj=None,typed=False):
            ctl.update(op=op,obj=obj,typed=typed);q=r.step(aid);need((q['attempt'],q['status'])==(op,'PERFORMED'),q);return q
        def orient():
            q,=[x for x in actor_ambient_access(w(),n(),'home') if x.get('material_sound_cue_ref')];return step('child','ORIENT',q['ambient_feature_ref'])
        def cycle(aid,obj):step(aid,'TURN_OBJECT',obj);orient()
        def recruits(aa,ww):return {f['id'] for f in compose(materialize(aa,ww),actor_access(aa,ww)).recruited}
        try:
            ww=habitat();ww['sites']['home']['ordinary_environment']['phases']=[{'ticks':1000,'light':'lit','sound_path':'audible'},{'ticks':1,'light':'dark','sound_path':'blocked'}];tile=ww['material_objects']['tile'];tile['ordinary_handling']['participants']=['a','child','b'];metal=deepcopy(tile);metal['id']='metal';metal['ordinary_handling']['source_ref']='metal-physical';metal['ordinary_sound']['source_ref']='physical-metal';metal['ordinary_sound']['operations']['TURN_OBJECT']['quality']='metallic rattle';ww['material_objects']['metal']=metal
            c=newborn('child','Nadia');c['age_days']=270;c['body']['motor']=.30;c['body']['comfort']=.1;mother=adult('a','A');mother['projects']=[{'id':'prior-care','object':'ordinary care','means':['CARE'],'addressed_party_ref':'child','status':'active'}];r.ledger.initialize(ww,[mother,adult('b','B'),c]);ctl['stage']='prior'
            if mode!='no_prior':
                q=r.step('a',requested_action='CARE',target='child') if mode=='requested_prior' else r.step('a');need((q['attempt'],q['status'])==('CARE','PERFORMED'),q);ctl['prior']=a()['lived_genesis_episodes'][-1]['id']
            ctl['stage']='ordinary';cycle('a','tile');cycle('child','tile');step('child','WAIT');cycle('child','tile');need(any(x.get('acquisition')==RECEIVED_COURSE for x in n()['expectations']),'child genesis');cycle('child','metal');step('child','WAIT',typed=True)
            if mode=='absent':need(r.step('a',requested_action='MOVE',object_ref='workshop')['status']=='PERFORMED','absence');step('child','REST');cycle('child','metal');step('child','WAIT',typed=True)
            ctl['stage']='witness';frozen=deepcopy((w(),r.ledger.actors(),r.ledger.events()))
            try:
                if mode=='requested_current':r.step('a',requested_action='REST')
                else:step('a','REST')
            except InvalidDevelopment as ex:
                if mode not in ('forge','requested_current'):raise
                need(('UNRECEIVED_SIGN' if mode=='forge' else 'UNDERTAKING_UNEXERCISED_MEANS') in str(ex),str(ex))
                need((w(),r.ledger.actors(),r.ledger.events())==frozen,'not atomic');return {'atomic_refusal':True,'reason':str(ex)}
            need(mode not in ('forge','requested_current'),'unqualified source accepted');formed=mode in ('accept','legacy');out.update(personally_received=bool(seen),formed='changed-care' in a()['forms']);need(out['formed']==formed,('formation',mode,seen,out))
            ctl['stage']='ordinary'
            if mode=='absent':need(r.step('a',requested_action='MOVE',object_ref='home')['status']=='PERFORMED','return')
            if formed:
                f=a()['forms']['changed-care'];need(historical_form_standing(a(),f),'standing');need('changed-care' in recruits(a(),w()),'current')
                h=f['historical_formation'];cuts={};ev=h['event']
                if mode=='accept':
                    witness=h['explicit_current_receipt_witness'];need(witness['kind']=='LIVED_EPISODE' and witness['witness']['own_status']=='PERFORMED','own exact receipt')
                else:need('explicit_current_receipt_witness' not in h,'legacy dependency')
                for cut in ('current_path','current_episode','current_participation','current_cues','prior_participation','current_witness'):
                    if mode=='legacy' and cut=='current_witness':continue
                    aa=deepcopy(a());ff=aa['forms']['changed-care'];current=next(p for p in aa['evidence_paths'] if p['event']==ev)
                    if cut=='current_path':aa['evidence_paths']=[p for p in aa['evidence_paths'] if p['event']!=ev]
                    elif cut=='current_episode':aa['lived_genesis_episodes']=[p for p in aa['lived_genesis_episodes'] if p['event_ref']!=ev]
                    elif cut=='current_participation':aa['participation_history']=[p for p in aa['participation_history'] if p['event_ref']!=ev]
                    elif cut=='current_cues':current['received_cue_refs']=[]
                    elif cut=='prior_participation':aa['participation_history']=[p for p in aa['participation_history'] if p['event_ref']!=h['prior_episodes'][0]['event']]
                    else:ff['historical_formation'].pop('explicit_current_receipt_witness')
                    standing=historical_form_standing(aa,ff);recruited='changed-care' in recruits(aa,w());cuts[cut]=[standing,recruited]
                    if mode=='accept' or cut=='prior_participation':need(not standing and not recruited,('cut',cut,cuts[cut]))
                out['cuts']=cuts
            frozen=deepcopy((w(),r.ledger.actors(),r.ledger.events()));r.close();r=ConstitutiveRuntime(db,semantic=svc);need((w(),r.ledger.actors(),r.ledger.events())==frozen,'cold continuity');ctl['stage']='later';q=r.step('a');out.update(later=q['attempt'],status=q['status']);need(q['attempt']==('REST' if formed else 'WAIT') and q['status']=='PERFORMED',q);need(r.verify()['valid'],'ledger');return out
        finally:r.close()
if __name__=='__main__':print(json.dumps({m:arm(m) for m in (sys.argv[1:] or ('accept','legacy','decline','no_prior','forge','requested_current'))},sort_keys=True,indent=2))
