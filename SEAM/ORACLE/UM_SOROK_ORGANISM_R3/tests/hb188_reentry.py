"""Retained acquired course across independently settled absence and return."""
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,digest,stable_id
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ambient_sensory import actor_ambient_access
from um_sorok_organism.preproject_agency import RECEIVED_COURSE,COURSE_CHOICE_FIELD
from um_sorok_organism.modality_history import SURFACE_FIELD,qualified_oriented_material_surface
from um_sorok_organism.constitution import compose,materialize,actor_access
from test_h129_native_ordinary_material_sense import habitat
import json,sys

def need(q,msg):
    if not q:raise RuntimeError(msg)

def arm(mode):
    ctl={'op':'WAIT','object':None,'typed':False,'acquire':True};out={}
    def cb(task,p):
        if task=='expression':return {'task':task,'surface':'Ordinary life.'}
        if task=='development':return {'task':task,'candidates':p.get('historically_possible_received_course_anticipations',[]) if ctl['acquire'] else []}
        if task=='actor_attempt':
            rows=[q for q in p.get('practical_options',[]) if q.get('operation')==ctl['op'] and q.get('world_request',{}).get('material_object_ref')==ctl['object'] and q.get('world_request',{}).get('addressed_party_ref') is None and (q.get('grounds_status')=='ACQUIRED_RECEIVED_COURSE_CONTINUATION')==ctl['typed']]
            need(len(rows)==1,('actual option',ctl,rows));return {'task':task,'practical_option_id':rows[0]['option_id']}
        raise RuntimeError(task)
    svc=ValidatingSemanticService(CallbackLLMProvider(cb))
    with TemporaryDirectory() as d:
        db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=svc)
        def a():return r.ledger.actor('child')[1]
        def w():return r.ledger.world()[1]
        def rows(aa=None,ww=None):
            aa=a() if aa is None else aa;ww=w() if ww is None else ww
            return [x for z in compose(materialize(aa,ww),actor_access(aa,ww)).candidate_actions for x in z.get('practical_alternatives',[])]
        def reentry(aa=None,ww=None):return [x for x in rows(aa,ww) if x.get('received_course_continuation',{}).get('reentry_basis')]
        def step(aid,op,obj=None,typed=False):
            ctl.update(op=op,object=obj,typed=typed);q=r.step(aid);need((q['attempt'],q['status'])==(op,'PERFORMED'),q);return q
        def orient(kind,obj=None,requested=False):
            ss=[q for q in actor_ambient_access(w(),a(),'home') if q.get('material_sound_cue_ref') if kind=='sound'] if kind=='sound' else [q for q in actor_ambient_access(w(),a(),'home') if q.get('ordinary_surface_object_ref')==obj];need(len(ss)==1,('orientation',kind,obj,ss));ref=ss[0]['ambient_feature_ref'];return r.step('child',requested_action='ORIENT',object_ref=ref) if requested else step('child','ORIENT',ref)
        def cycle(aid,obj):step(aid,'TURN_OBJECT',obj);return orient('sound')
        def carry(target):
            q=r.step('b',requested_action='CARRY_OBJECT',object_ref='metal',target=target);need(q['status']=='PERFORMED',q)
        try:
            ww=habitat();ww['sites']['home']['ordinary_environment']['phases']=[{'ticks':1000,'light':'lit','sound_path':'audible'},{'ticks':1,'light':'dark','sound_path':'blocked'}];ww['sites']['workshop']['ordinary_surfaces']=['table'];tile=ww['material_objects']['tile'];tile['ordinary_handling']['participants']=['a','child','b'];metal=deepcopy(tile);metal['id']='metal';metal['ordinary_handling']['source_ref']='metal-physical';metal['ordinary_handling']['destinations']=['home','workshop'];metal['ordinary_sound']['source_ref']='physical-metal';metal['ordinary_sound']['operations']['TURN_OBJECT']['quality']='metallic rattle';ww['material_objects']['metal']=metal
            c=newborn('child','Nadia');c['age_days']=270;c['body']['motor']=.30;r.ledger.initialize(ww,[adult('a','A'),adult('b','B'),c])
            cycle('a','tile');cycle('child','tile');step('child','WAIT');cycle('child','tile');record,=[x for x in a()['expectations'] if x.get('acquisition')==RECEIVED_COURSE];ctl['acquire']=False
            cycle('child','metal');step('child','WAIT',typed=mode!='plain_wait');start=w()['clock'];need(not reentry(),'immediate course misread as reentry')
            if mode!='no_removal':carry('workshop')
            else:need(r.step('b',requested_action='WAIT')['status']=='PERFORMED','other wait')
            need(not reentry(),'no fresh receipt')
            if mode=='intervening_turn':step('child','TURN_OBJECT','tile')
            if mode!='no_absent_interval':step('child','REST');step('child','REST')
            r.background(3,[]);need(not reentry(),'mere elapsed time reentered');need(any(x['id']==record['id'] for x in a()['expectations']),'history lost')
            if mode not in ('no_restore','no_removal'):carry('home')
            need(not reentry(),'mere restoration reentered')
            if mode=='no_orientation':step('child','WAIT')
            else:
                object_ref='tile' if mode in ('wrong_object','no_restore') else 'metal';q=orient('surface',object_ref,mode=='requested');need(q['status']=='PERFORMED',q)
            out['gap_ticks']=w()['clock']-start;out['history_retained']=any(x['id']==record['id'] for x in a()['expectations']);out['surface_receipt']=SURFACE_FIELD in a()['evidence_paths'][-1];out['fresh_reentry']=bool(reentry());expected=mode in ('resume','decline_use','renewed');need(bool(reentry())==expected,('reentry',mode,reentry()))
            if expected:
                alt,=reentry();choice=alt['received_course_continuation'];b=choice['reentry_basis'];need(choice['object_ref']=='metal','wrong original');need(len(b['intervening_intervals'])>=1,'absent interval lost');before=deepcopy((w(),a(),r.ledger.events()));r.close();r=ConstitutiveRuntime(db,semantic=svc);need(reentry()==[alt] and (w(),a(),r.ledger.events())==before,'cold reentry');out['cold']=True
                cuts=[]
                for cut in ('prior_wait','absent_interval','prior_sound','fresh_receipt','fresh_selection','fresh_participation','removal','return','parent','body'):
                    aa=deepcopy(a());world=deepcopy(w())
                    if cut in ('prior_wait','absent_interval','prior_sound'):
                        ev={'prior_wait':b['elected_interval']['event_ref'],'absent_interval':b['intervening_intervals'][0]['event_ref'],'prior_sound':b['earlier_own_course']['orientation']['event_ref']}[cut];aa['evidence_paths']=[x for x in aa['evidence_paths'] if x['event']!=ev]
                    elif cut=='fresh_receipt':aa['evidence_paths'][-1].pop(SURFACE_FIELD)
                    elif cut=='fresh_selection':aa['lived_genesis_episodes'][-1]['selection_source']='EXTERNAL_RESEARCH_PLAN'
                    elif cut=='fresh_participation':next(p for p in aa['participation_history'] if p['event_ref']==b['fresh_orientation']['event_ref'])['received_cue_refs'].remove(b['fresh_orientation']['sign_ref'])
                    elif cut in ('removal','return'):ref=b['removed_act_ref_analytic_only' if cut=='removal' else 'returned_act_ref_analytic_only'];world['public_history']=[x for x in world['public_history'] if x.get('ordinary_object_act_ref')!=ref]
                    elif cut=='parent':aa['expectations']=[]
                    else:aa['body']['rest']=.001
                    try:valid=not reentry(aa,world)
                    except ValueError as e:valid=cut in ('removal','return') and 'ORDINARY_OBJECT_ACTUAL_SOURCE_MISSING' in str(e)
                    need(valid,('cut',cut));cuts.append(cut)
                out['cuts']=cuts
                if mode=='decline_use':step('child','REST');need(not reentry(),'old reentry still active');out['later']='REST'
                else:
                    receipt=deepcopy(a()['evidence_paths'][-1]);prior_surface=qualified_oriented_material_surface(w(),a(),receipt);need(prior_surface is not None,'exact visual receipt');step('child','TURN_OBJECT','metal',typed=True);out['later']='TURN_OBJECT';out['actual_object']=w()['public_history'][-1]['object_ref'];need(out['actual_object']=='metal','wrong return');need(qualified_oriented_material_surface(w(),a(),receipt)==prior_surface,'old surface replaced by new face');out['historical_surface_survives_new_face']=True;orient('sound');need(any(x.get('received_course_continuation',{}).get('operation')=='WAIT' for x in rows()),'renewed course missing');out['new_current']=True
                    aa=deepcopy(a());next(p for p in aa['evidence_paths'] if p['event']==receipt['event']).pop(SURFACE_FIELD);need(not any(x.get('received_course_continuation',{}).get('operation')=='WAIT' for x in rows(aa,w())),'renewed source laundered absent reentry');out['renewed_source_cut']=True
                    if mode=='renewed':step('child','WAIT',typed=True);step('child','TURN_OBJECT','metal',typed=True);orient('sound');need(any(x.get('received_course_continuation',{}).get('operation')=='WAIT' for x in rows()),'repeated ancestry lost');out['further_use']=True
            need(r.verify()['valid'],'ledger');return out
        finally:r.close()
if __name__=='__main__':print(json.dumps({m:arm(m) for m in (sys.argv[1:] or ('resume','decline_use','renewed','wrong_object','requested','no_orientation','no_removal','no_restore','no_absent_interval','plain_wait','intervening_turn'))},sort_keys=True,indent=2))
