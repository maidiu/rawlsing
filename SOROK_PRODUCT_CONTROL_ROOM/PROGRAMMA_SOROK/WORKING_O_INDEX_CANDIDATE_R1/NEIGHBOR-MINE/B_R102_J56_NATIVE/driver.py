"""C29 native household reproduction -> child's opposed care -> further actual independent response."""
from tempfile import TemporaryDirectory
from pathlib import Path
from copy import deepcopy
import json
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.types import digest
from test_h37_m2_food_production_household import household,wage_source

def require(ok,why):
    if not ok:raise RuntimeError(why)

def arm(db,mode):
    state={'phase':'buy','first':None,'second':None,'annotations':[],'offers':[]}
    def policy(task,p):
        if task=='expression':return {'task':task,'surface':'Ordinary life.'}
        who=p['actor']['id'];phase=state['phase']
        if task=='actor_attempt':
            if p.get('requesting_actor'):
                response='CARE' if who=='mother' and (phase=='call1' or (phase=='call2' and mode=='answered')) else 'REFUSE'
                return {'task':task,'action':response}
            if who=='nadia' and phase in ('call1','call2'):
                rows=[q for q in p['practical_options'] if q.get('grounds_status')=='HISTORICALLY_ACQUIRED_CO_REGULATION' and q['world_request'].get('addressed_party_ref')=='mother']
                require(len(rows)==1,('particular call option',phase,rows));q=rows[0]
                state['annotations'].append(deepcopy(q['particular_care_affective_currents_analytic_only']))
                if phase=='call2' and mode=='no_call':return {'task':task,'action':'WAIT'}
                return {'task':task,'practical_option_id':q['option_id']}
            if who=='mother':
                if phase=='buy':rows=[q for q in p['practical_options'] if q.get('operation')=='BUY_FOOD' and q.get('project_id')=='shopping']
                elif phase in ('feed','final_feed'):
                    rows=sorted([q for q in p['practical_options'] if q.get('operation')=='FEED' and q.get('project_id')=='care' and q['world_request'].get('addressed_party_ref')=='nadia'],key=lambda q:q.get('selected_feeding_source')!='GIVER_HELD_FOOD')
                else:rows=[]
                if rows:return {'task':task,'practical_option_id':rows[0]['option_id']}
            return {'task':task,'action':'WAIT'}
        require(task=='development',task)
        if who=='mother' and phase=='buy':
            for q in p.get('historically_possible_recurrent_routines',[]):
                if q['basis']['operation']=='BUY_FOOD':return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':30,'hours_per_active_day':1.,'provisional_exposure_fraction':1.,'food_units_per_active_day':1.}]}
        if who!='nadia':return {'task':task,'candidates':[]}
        if phase=='orient':
            from um_sorok_organism.plural_care_paths import choose_one_grounded_plural_acquisition
            return {'task':task,'candidates':choose_one_grounded_plural_acquisition(p.get('historically_possible_plural_care',[]))}
        kind={'final_feed':'RECEIVED_PARTICULAR_CARE','call1':'PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT','call2':'PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT' if mode=='answered' else 'PARTICULAR_CALL_NONRESPONSE_AFFECT'}.get(phase)
        if kind:
            rows=[q for q in p.get('historically_possible_lived_affects',[]) if q['source_kind']==kind]
            if phase=='call2':
                state['offers']=deepcopy(rows)
                rows=[q for q in rows if q.get('object_affect_ref')==state['first']]
                if mode=='no_call':require(not rows,'no actual call no receipt');return {'task':task,'candidates':[]}
                require(len(rows)==1,('exact deeper parent',mode,rows))
                if mode=='decline':return {'task':task,'candidates':[]}
            elif phase in ('final_feed','call1'):require(len(rows)==1,('actual initial offer',phase,rows))
            if rows:return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':rows[0],'affect_name':phase,'personal_sense':'This particular actual experience can acquire a distinct significance.','course_orientation':'WITHHOLD' if phase=='call1' else 'APPROACH'}]}
        return {'task':task,'candidates':[]}
    svc=ValidatingSemanticService(CallbackLLMProvider(policy));r=ConstitutiveRuntime(str(db),semantic=svc)
    def a():return r.ledger.actor('nadia')[1]
    def w():return r.ledger.world()[1]
    def op(actor,action,status='PERFORMED',**kw):
        x=r.step(actor,requested_action=action,**kw);require((x['attempt'],x['status'])==(action,status),(actor,action,x));return x
    try:
        world,people=household(inputs=3,initial_food=3);world['accounts']['mother']=2.;r.ledger.initialize(world,people)
        for _ in range(3):require(r.step('mother')['status']=='PERFORMED','actual purchase')
        require(len(acquired_routine_processes(w()))==1,'actual acquired routine')
        state['phase']='quiet';op('mother','REST');op('mother','MOVE',object_ref='home');state['phase']='feed'
        for _ in range(3):require(r.step('mother')['status']=='PERFORMED','actual initial feed');op('mother','REST')
        state['phase']='quiet';op('mother','MOVE',object_ref='workshop');start=w()['clock']
        workers=[wage_source(r,x,start,start+10,4) for x in ('father','neighbor')]
        ps=[{**q,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'} for q in [*workers,*acquired_routine_processes(w())]]
        r.background(2,ps);r.background(2,ps);require(w()['accounts']['father']==w()['accounts']['neighbor']==.5,'independent wages')
        op('mother','REST');op('mother','REST');op('mother','MOVE',object_ref='home')
        state['phase']='final_feed';pre=a()['body']['nutrition'];require(r.step('mother')['status']=='PERFORMED','actual provision');require(a()['body']['nutrition']>pre,'actual nourishment')
        root,=[f for f in a()['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('source_kind')=='RECEIVED_PARTICULAR_CARE']
        state['phase']='orient';op('nadia','ORIENT');state['phase']='call1';q=r.step('nadia');require((q['attempt'],q['status'])==('SIGNAL','PERFORMED'),'first own call independently answered')
        f,=[f for f in a()['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('source_kind')=='PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT'];state['first']=f['id']
        require(f['lived_affect']['depth']==2,'actual first descendant');require(f['lived_affect']['course_orientation']=='WITHHOLD','distinct orientation')
        prior=digest(w());prior_a=digest(a());state['phase']='call2';q=r.step('nadia')
        expected=('WAIT','PERFORMED') if mode=='no_call' else ('SIGNAL','PERFORMED' if mode=='answered' else 'PARTIAL')
        require((q['attempt'],q['status'])==expected,('second actual action',mode,q))
        require(state['annotations'][-1]['status']=='UNRESOLVED_PARTICULAR_CONTRADICTION','opposed currents present, no compulsory resolution')
        formed=mode in ('answered','refused');aa=a();ww=w()
        deep=[g for g in aa['forms'].values() if g.get('lived_affect',{}).get('depth')==3]
        require(len(deep)==int(formed),('third generation actual',mode,deep))
        if deep:
            g=deep[0];b=g['lived_affect']['basis'];require(b['object_affect_ref']==f['id'],'selected previous affect ancestor')
            require(lived_affect_standing(materialize(aa,ww),g),'actual descendant stands')
            cut=deepcopy(aa);ev=b['current_event_ref'];cut['co_regulation_orientations'][0]['response_history']=[x for x in cut['co_regulation_orientations'][0]['response_history'] if x.get('event_ref')!=ev]
            require(not lived_affect_standing(materialize(cut,ww),g),'second response cut defeats third generation')
            require(lived_affect_standing(materialize(cut,ww),f),'prior generation survives second response cut')
        require(aa['forms'][root['id']]==root and aa['forms'][f['id']]==f,'earlier forms preserved')
        require(r.verify()['valid'],'native ledger valid')
        print(json.dumps({'mode':mode,'prior_world':prior,'prior_actor':prior_a,'actual':expected,'deep':len(deep),'offers':len(state['offers']),'currents':len(state['annotations'][-1]['currents']),'actor':digest(aa),'world':digest(ww),'comfort':aa['body']['comfort']},sort_keys=True,separators=(',',':')),flush=True)
        return prior,prior_a
    finally:r.close()
with TemporaryDirectory() as d:
    pres=[arm(Path(d)/mode,mode) for mode in ('answered','refused','decline','no_call')]
    require(len(set(pres))==1,'matched exact pre-second-call histories')
