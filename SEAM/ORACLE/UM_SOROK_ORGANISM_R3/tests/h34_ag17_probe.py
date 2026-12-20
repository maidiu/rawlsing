"""Two actor-owned memories become constituents of one private activity.
Actual NEIGHBOR ingress; synthetic authored participant, not human acceptance.
"""
from pathlib import Path
import tempfile, shutil, json
from copy import deepcopy
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult, blank_world, canonical
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.constitution import materialize, actor_access, compose
from um_sorok_organism.reflective_regulation import private_end_ground
from neighbor_runtime import NeighborEncounter

# Controlled hypotheses, intentionally neither a psychological law nor claim about user.
WORK='After the shift I wanted time not organized by the job.'
ORDINARY='A quiet pause felt enjoyable without an audience or a task.'
HUMAN='Someone asked whether there was room for an ordinary moment together.'
MEANINGS={'work':'Could I keep a quiet moment of my own after work?','ordinary':'Could I attend to the ordinary room without having to achieve anything?'}

def require(x,*detail):
    if not x:raise AssertionError(detail)

def run():
    ctl={'phase':'quiet','mode':'work','offers':[],'expressions':[],'ends':[]}
    def policy(task,p):
        aid=p.get('actor',{}).get('id');phase=ctl['phase'];mode=ctl['mode']
        if task=='expression':
            for secret in (WORK,ORDINARY,HUMAN,*MEANINGS.values()):require(secret not in canonical(p),'private expression leak',secret)
            ctl['expressions'].append(p);return {'task':task,'surface':'Ordinary activity.'}
        if aid!='worker':return {'task':task,'action':'WAIT'} if task=='actor_attempt' else {'task':task,'candidates':[]}
        if task=='actor_attempt':
            if phase=='work':return {'task':task,'action':'WORK','project_id':'livelihood'}
            if phase=='ordinary':return {'task':task,'action':'REST'}
            if phase=='receive':
                rows=[q for q in p.get('focal_encounter_options',[]) if q.get('encounter_kind')=='DIRECTED_VISITOR_SPEECH']
                require(len(rows)==1,'human opportunity',rows)
                return {'task':task,'action':'ORIENT','focal_encounter_id':rows[0]['attention_id']}
            if phase=='compare':
                rows=p.get('private_comparison_options',[]);ctl['offers']=deepcopy(rows)
                if mode=='abstain':return {'task':task,'action':'WAIT'}
                prim=[q for q in rows if q['remembered_content_hypothesis']==HUMAN and q['affect_ref'] is None]
                companion=[q for q in rows if q['remembered_content_hypothesis']==(ORDINARY if mode=='ordinary' else WORK) and q['affect_ref'] is None]
                require(len(prim)==len(companion)==1,'missing actual sources',rows)
                b=companion[0]['rehearsal_id']
                if mode=='forge':b='forged-other-history'
                if mode=='duplicate':b=prim[0]['rehearsal_id']
                return {'task':task,'action':'WAIT','private_rehearsal_id':prim[0]['rehearsal_id'],'private_rehearsal_companion_id':b,'private_rehearsal_content':MEANINGS['ordinary' if mode=='ordinary' else 'work']}
            if phase=='trial':
                rows=p.get('possible_end_trials',[])
                if rows:
                    require(len(rows)==1,'trial ambiguity',rows)
                    return {'task':task,'action':rows[0]['operation'],'possible_end_trial_id':rows[0]['trial_id']}
            if phase=='takeup':return {'task':task,'action':'ORIENT' if mode=='ordinary' else 'REST'}
            if phase=='future':
                rows=[q for q in p['practical_options'] if str(q.get('project_id','')).startswith('emergent_project_')]
                if rows:
                    require(len(rows)==1,'new purpose ambiguity',rows)
                    return {'task':task,'practical_option_id':rows[0]['option_id']}
            return {'task':task,'action':'WAIT'}
        if task=='development':
            ex=p['experience'];cs=[]
            if phase in ('work','ordinary') and ex.get('status')=='PERFORMED':
                require(ex.get('own_action')==('REST' if phase=='ordinary' else 'WORK'),'wrong work/ordinary',ex.get('own_action'))
                cs=[{'kind':'MEMORY','content':WORK if phase=='work' else ORDINARY,'cue_terms':[phase]}]
            if phase=='receive':
                q=p.get('historically_possible_focal_encounter_memory');require(q,'no received address')
                cs=[{'kind':'MEMORY','focal_encounter_ref':q['focal_encounter_ref'],'content':HUMAN,'cue_terms':['speech']}]
            if phase=='compare' and mode not in ('no_end','abstain'):
                rec=p.get('actual_private_rehearsal_analyst_only');require(rec and len(rec.get('comparison_sources',[]))==2,'no actual comparison',rec)
                cs=[{'kind':'NOTICE_PRIVATE_POSSIBLE_END','rehearsal_ref':rec['id'],'possible_object':MEANINGS['ordinary' if mode=='ordinary' else 'work'],'possible_means':['ORIENT' if mode=='ordinary' else 'REST']}]
            if phase=='takeup' and mode not in ('no_end','abstain','no_trial','no_takeup'):
                rows=[e for e in p.get('actor_possible_ends',[]) if e.get('private_comparison_sources') and e.get('status')=='POSSIBLE_NOT_ACQUIRED_MOTIVE']
                require(len(rows)==1,'missing takeup end',rows)
                cs=[{'kind':'TAKE_UP_POSSIBLE_END','possible_end_ref':rows[0]['id'],'means':['ORIENT' if mode=='ordinary' else 'REST']}]
            return {'task':task,'candidates':cs}
        raise AssertionError(task)
    svc=ValidatingSemanticService(CallbackLLMProvider(policy))
    def openrt(db):return ConstitutiveRuntime(str(db),semantic=svc)
    with tempfile.TemporaryDirectory() as d:
        seed=Path(d)/'seed.db';r=openrt(seed)
        try:
            w=blank_world();a=adult('worker','Mara',location='workshop');a['body'].update(rest=.99,nutrition=.95)
            a['projects']=[{'id':'livelihood','object':'earn a living','means':['WORK'],'status':'active','priority':.5}]
            r.ledger.initialize(w,[a,adult('other','Other')])
            ctl['phase']='work';out=r.step('worker');require(out['status']=='PERFORMED','work',out)
            ctl['phase']='quiet';require(r.step('worker',requested_action='MOVE',object_ref='home')['status']=='PERFORMED','move')
            r.step('worker',requested_action='REST')
            ctl['phase']='ordinary';out=r.step('worker');require((out['attempt'],out['status'])==('REST','PERFORMED'),'ordinary rest',out)
            ctl['phase']='quiet';n=NeighborEncounter(r,'visitor')
            n.install_sourcefree_conditions({'grade':'SOURCEFREE_TEST_ONLY','user_conditions':{'home':{'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible','legibility':'readable'}},'actor_conditions':{aid:{'facing':'entrance','visual':True,'light':'lit','sightline':'unobstructed','hearing':True,'sound_path':'audible'} for aid in ('worker','other')}},request_id='geometry')
            require(n.contribute('arrive','MOVE',destination='home')['status']=='PERFORMED','arrive')
            before=r.ledger.actors();res=n.contribute('speak','SAY',text='Would you like to spend an ordinary moment together?',target_actor_ref='worker');require(res['status']=='PERFORMED','speech');require(before==r.ledger.actors(),'human directly edited psyche')
            ctl['phase']='receive';res=n.independent_actor_beat('worker');require(res['attempt']=='ORIENT','orient')
            ctl['phase']='quiet';n.contribute('leave','LEAVE');r.step('worker',requested_action='REST')
            a=r.ledger.actor('worker')[1];require(len(a['memories'])==3,'memory count',a['memories']);require(a['memories'][-1].get('focal_encounter'),'actual human receipt')
            require(r.verify()['valid'],'seed verify');snap=(r.ledger.world(),r.ledger.actors());print('SEED',len(a['memories']),[m['content'] for m in a['memories']],flush=True)
        finally:r.close()
        for mode in ('work','ordinary','abstain','no_end','no_trial','no_takeup','forge','duplicate'):
            db=Path(d)/(mode+'.db');shutil.copyfile(seed,db);r=openrt(db);ctl.update(mode=mode,phase='compare',offers=[])
            try:
                require(snap==(r.ledger.world(),r.ledger.actors()),'matched initial history')
                if mode in ('forge','duplicate'):
                    before=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
                    try:r.step('worker')
                    except ValueError as exc:require('PRIVATE_COMPARISON' in str(exc),exc)
                    else:raise AssertionError('forgery accepted')
                    require(before==(r.ledger.world(),r.ledger.actors(),r.verify()['events']),'atomic')
                    print('NEGATIVE',mode,'REFUSED',flush=True);continue
                out=r.step('worker');require(out['attempt']=='WAIT','private carrier');a=r.ledger.actor('worker')[1]
                recs=[q for m in a['memories'] for q in m.get('private_rehearsals',[])];require(len(recs)==int(mode!='abstain'),'private count',recs)
                endformed=mode not in ('abstain','no_end');require(len(a['possible_ends'])==int(endformed),'end count',a['possible_ends'])
                if recs:
                    rec=recs[0];require(len(rec['comparison_sources'])==2,'not compared');require(rec['comparison_sources'][0]['option']['focal_encounter'],'human provenance lost');require(rec['comparison_sources'][1]['option']['comparison_source_location']==('home' if mode=='ordinary' else 'workshop'),'source setting')
                    if endformed:
                        e=a['possible_ends'][0];clock=r.ledger.world()[1]['clock'];require(private_end_ground(a['memories'],e,'worker','home',clock,history=a),'end standing')
                        for src in rec['comparison_sources']:
                            for field,key in [('evidence_paths','event'),('lived_genesis_episodes','event_ref')]:
                                bad=deepcopy(a);bad[field]=[x for x in bad[field] if x.get(key)!=src['option']['memory_event_ref']];require(not private_end_ground(bad['memories'],e,'worker','home',clock,history=bad),'severed source accepted',field)
                r.close();r=openrt(db);ctl['phase']='trial' if mode!='no_trial' else 'quiet';result=r.step('worker');tried=endformed and mode!='no_trial';require(result['attempt']==(('ORIENT' if mode=='ordinary' else 'REST') if tried else 'WAIT'),'trial',mode,result['attempt'])
                # Independent later attempt is not the earlier trial.
                ctl['phase']='takeup' if tried else 'quiet';r.step('worker');a=r.ledger.actor('worker')[1];projects=[p for p in a['projects'] if p.get('possible_end_ref')];taken=tried and mode!='no_takeup';require(len(projects)==int(taken),'takeup',mode,projects)
                if taken:
                    proj=projects[0];w=r.ledger.world()[1];
                    def options(aa):return [q for op in compose(materialize(aa,w),actor_access(aa,w)).candidate_actions for q in op.get('practical_alternatives',[]) if q.get('project_id')==proj['id']]
                    require(options(a),'actual project consumer absent')
                    for src in rec['comparison_sources']:
                        bad=deepcopy(a);bad['memories']=[m for m in bad['memories'] if m['id']!=src['option']['memory_ref']];require(not options(bad),'severed memory project still recruited')
                r.close();r=openrt(db);ctl['phase']='future';prior=r.ledger.actor('worker')[1]['body'];stock=r.ledger.world()[1]['sites']['home']['food'];future=r.step('worker');after=r.ledger.actor('worker')[1]['body'];require(future['attempt']==(('ORIENT' if mode=='ordinary' else 'REST') if taken else 'WAIT'),'future',mode,future['attempt'])
                require(r.verify()['valid'],'verify')
                print('RESULT',json.dumps({'arm':mode,'offered_sources':len(ctl['offers']),'private':len(recs),'end':endformed,'trial':result['attempt'],'project':taken,'future':future['attempt'],'food_delta':r.ledger.world()[1]['sites']['home']['food']-stock,'rest_delta':round(after['rest']-prior['rest'],5),'nutrition_delta':round(after['nutrition']-prior['nutrition'],5)},sort_keys=True),flush=True)
            finally:r.close()
if __name__=='__main__':run()
