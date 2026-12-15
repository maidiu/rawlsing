from copy import deepcopy as cp
from tempfile import TemporaryDirectory
from pathlib import Path
import json
from um_sorok_organism.types import adult,newborn,blank_world,digest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.material_objects import OPEN_EXPLORATION_POLICY,ordinary_object_state
from um_sorok_organism.originary_world import prepare_originary_world
from um_sorok_organism.material_investments import material_play_end_standing
from test_h137_originary_world import setting

def require(ok,why):
    if not ok:raise RuntimeError(why)

def arm(db,mode):
    state={'stage':'practice','offers':[],'trial':[],'end_offer':[]}
    def policy(task,p):
        if task=='expression':return {'task':task,'surface':'Ordinary life.'}
        who=p['actor']['id'];stage=state['stage']
        if task=='actor_attempt':
            if who=='nadia':
                op='PRACTICE' if stage=='practice' else 'TURN_OBJECT'
                rows=[q for q in p['practical_options'] if q['operation']==op and q.get('project_id') is None and q['world_request'].get('material_object_ref')==('tile' if op=='TURN_OBJECT' else None)]
                require(len(rows)==1,('child options',stage,rows))
                if stage=='later':
                    state['trial']=cp(p.get('possible_end_trials',[]));state['offers']=cp(rows)
                return {'task':task,'practical_option_id':rows[0]['option_id']}
            if who=='father' and stage=='other':
                rows=[q for q in p['practical_options'] if q['operation']=='TURN_OBJECT' and q.get('project_id') is None and q['world_request'].get('material_object_ref')=='tile']
                require(len(rows)==1,('other option',rows));return {'task':task,'practical_option_id':rows[0]['option_id']}
            return {'task':task,'action':'WAIT'}
        if task=='development':
            if who=='nadia' and stage=='other':
                rows=p.get('historically_possible_material_play_ends',[]);state['end_offer']=cp(rows)
                require(len(rows)==1,('end offer',rows))
                if mode=='admit':
                    b=rows[0];return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END','perceived_cue_ref':b['perceived_cue_ref'],'origin_material_object_ref':'tile','possible_object':'Turn this thing again.','possible_means':['TURN_OBJECT'],'cue_terms':['material_object'],'material_play_end_basis':b}]}
            return {'task':task,'candidates':[]}
        raise RuntimeError(task)
    s=setting();s['ordinary_objects']['tile']['ordinary_handling'].update(participants=[],handling_policy=OPEN_EXPLORATION_POLICY)
    initial=prepare_originary_world('w1',s,list(s['adult_locations']))
    world=blank_world();world['sites']['garden']=cp(initial['sites']['garden']);world['material_objects']=cp(initial['material_objects']);world['holdings']={'father':{'food':8}}
    people=[adult('father','Father','garden'),newborn('nadia','Nadia','garden')]
    r=ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
    try:
        r.ledger.initialize(world,people)
        for _ in range(4):
            q=r.step('nadia');require((q['attempt'],q['status'])==('PRACTICE','PERFORMED'),q)
        state['stage']='feed';q=r.step('father',requested_action='FEED',target='nadia');require(q['status']=='PERFORMED',q)
        state['stage']='first';q=r.step('nadia');require((q['attempt'],q['status'])==('TURN_OBJECT','PERFORMED'),q)
        state['stage']='other';q=r.step('father');require((q['attempt'],q['status'])==('TURN_OBJECT','PERFORMED'),q)
        a=r.ledger.actor('nadia')[1];w=r.ledger.world()[1]
        require(len(state['end_offer'])==1,('end offer count',state['end_offer']))
        require(len(a['possible_ends'])==int(mode=='admit'),('end admission',a['possible_ends']))
        if mode=='admit':
            e=a['possible_ends'][0];require(material_play_end_standing(a,e),'end not standing')
            cut=cp(a);b=e['material_play_end_basis'];cut['evidence_paths']=[p for p in cut['evidence_paths'] if p['event']!=b['earlier_own_encounter']['event_ref']];require(not material_play_end_standing(cut,e),'own source cut')
            cut=cp(a);cut['evidence_paths']=[p for p in cut['evidence_paths'] if p['event']!=b['later_other_encounter']['event_ref']];require(not material_play_end_standing(cut,e),'other source cut')
        before=(digest(w),a['body'])
        state['stage']='later';q=r.step('nadia');require((q['attempt'],q['status'])==('TURN_OBJECT','PERFORMED'),q)
        a=r.ledger.actor('nadia')[1];w=r.ledger.world()[1]
        require(a['body']['language']==0 and not a['projects'],'linguistic or project change')
        require(not w.get('public_notices') and not w.get('ordinary_occasion_charters'),'notice or charter exists')
        require(not state['trial'],('unexpected open trial',state['trial']))
        require(ordinary_object_state(w,w['material_objects']['tile'])['face']==1,'ordinary material change')
        require(r.verify()['valid'],'ledger not valid')
        final=(digest(w),a['body']);end_stands=bool(a['possible_ends'] and material_play_end_standing(a,a['possible_ends'][0]));require(end_stands==(mode=='admit'),'end afterlife')
        snap=(r.ledger.world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
        require((r.ledger.world(),r.ledger.actors())==snap and r.verify()['valid'],'cold restart')
        return {'mode':mode,'end_offer':len(state['end_offer']),'end_stands':end_stands,'open_option':len(state['offers']),'trial':len(state['trial']),'before_world':before[0],'after_world':final[0],'body':final[1],'events':r.verify()['events']}
    finally:r.close()
if __name__=='__main__':
    results=[]
    for mode in ('admit','decline'):
        with TemporaryDirectory() as tmp:results.append(arm(Path(tmp)/'life',mode))
    require(results[0]['before_world']==results[1]['before_world'] and results[0]['after_world']==results[1]['after_world'] and results[0]['body']==results[1]['body'],'material comparison')
    print(json.dumps(results,sort_keys=True,separators=(',',':')))
