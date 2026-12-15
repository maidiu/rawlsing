"""Native local M1 exploration-only sourcewise candidate, and exact C baseline.
The physical world is a finite initialized test fixture, not birth entrance.
"""
import sys,json
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
from um_sorok_organism.types import adult,newborn,blank_world,GRADE,digest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.originary_world import POLICY,prepare_originary_world
from um_sorok_organism.ordinary_mobility import POLICY as ROUTE
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY
from um_sorok_organism.material_objects import OPEN_EXPLORATION_POLICY,ordinary_object_state
from um_sorok_organism.organism import eligible
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism import mediated_efficacy

def require(test,label):
    if not test:raise RuntimeError(label)

def setting():
    return {'policy':POLICY,'source_ref':'fictional-town-origins',
        'sites':{
            'home':{'source_ref':'household-start','historical_premise':'A constrained opening household.',
                'opening':{'food':2,'stock':1,'access':'public','ordinary_lived_course':LIVED_COURSE_POLICY}},
            'garden':{'source_ref':'community-garden','historical_premise':'A public material setting founded before entry.',
                'opening':{'food':7,'stock':1,'access':'public','ordinary_surfaces':['bench'],'ordinary_lived_course':LIVED_COURSE_POLICY}}},
        'adult_locations':{'mother':'home','father':'garden','nurse':'workshop'},
        'opening_accounts':{'mother':1.0,'father':3.0},
        'ordinary_route_network':{'policy':ROUTE,'source_ref':'actual-road-premise','edges':[
            {'id':'out','origin':'home','destination':'garden','first_clock':0,'last_clock':20,'modes':['ACTOR']},
            {'id':'back','origin':'garden','destination':'home','first_clock':0,'last_clock':20,'modes':['ACTOR']}]},
        'ordinary_objects':{'tile':{'id':'tile','kind':'ORDINARY_MATERIAL_OBJECT','location':'garden',
            'visible':True,'grade':GRADE,'condition':.9,'owner':'community',
            'ordinary_handling':{'source_ref':'garden-tile','initial':{'location':'garden','surface':'bench','face':0},
                'faces':[{'hue':'red','contour':'round','pattern':'plain'},{'hue':'blue','contour':'round','pattern':'plain'}],
                'participants':['mother','father'],'destinations':['garden']}}}}

def arm(mode,patched):
    s=setting();s['ordinary_objects']['tile']['ordinary_handling'].update(participants=[],handling_policy=OPEN_EXPLORATION_POLICY)
    initial=prepare_originary_world('w1',s,list(s['adult_locations']));w=blank_world();w['sites']['garden']=deepcopy(initial['sites']['garden']);w['material_objects']=deepcopy(initial['material_objects'])
    people=[adult(a,a.title(),s['adult_locations'][a]) for a in s['adult_locations']]+[newborn('nadia','Nadia','garden')]
    stage='PRACTICE';packets=[]
    def policy(task,p):
        if task=='expression':return {'task':task,'surface':'Ordinary activity.'}
        if task=='development':return {'task':task,'candidates':[]}
        if task!='actor_attempt':raise RuntimeError(task)
        if p['actor']['id']!='nadia':return {'task':task,'action':'WAIT'}
        rows=[q for q in p['practical_options'] if q['operation']==stage and q.get('project_id') is None]
        if stage=='TURN_OBJECT':rows=[q for q in rows if q['world_request'].get('material_object_ref')=='tile']
        elif stage=='PRACTICE':rows=[q for q in rows if not q['world_request'].get('material_object_ref')]
        packets.append({'stage':stage,'offered':len(rows),'practice':[deepcopy(o) for o in p['options'] if o['action']=='PRACTICE']})
        if len(rows)==1 and mode!='decline':return {'task':task,'practical_option_id':rows[0]['option_id']}
        if mode=='decline' and len(packets)==1 and len(rows)==1:return {'task':task,'practical_option_id':rows[0]['option_id']}
        return {'task':task,'action':'WAIT'}
    svc=ValidatingSemanticService(CallbackLLMProvider(policy))
    with TemporaryDirectory() as d:
        db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=svc);r.ledger.initialize(w,people)
        def own():return r.ledger.actor('nadia')[1],r.ledger.world()[1]
        require(not eligible(own()[0]['body'],'TURN_OBJECT')[0],'opening motor ineligible')
        events=[]
        def step(requested=None):
            x=r.step('nadia',requested_action=requested);a,w=own();events.append({'status':x['status'],'motor':a['body']['motor'],'body':deepcopy(a['body']),'action':w['public_history'][-1]['action']})
            require(x['status']=='PERFORMED',('operation',x['status']))
        step('PRACTICE' if mode=='external' else None)
        a,w=own();c=materialize(a,w);access=actor_access(a,w);o=compose(c,access).candidate_actions
        later=[x for x in o if x['action']=='PRACTICE']
        require(len(later)==1 and later[0]['opportunity']=='HISTORICALLY_EXERCISED_POSSIBILITY',('incumbent recurrence',mode,patched,later))
        cuts={}
        if patched:
            f=mediated_efficacy.prior_unpurposed_bodily_exploration
            require(bool(f(a,'garden',w['clock']))==(mode!='external'),'prior own exercise')
            for k in ('power_exercises','evidence_paths','lived_genesis_episodes','participation_history'):
                cut=deepcopy(a);cut[k]=[];source=bool(f(cut,'garden',w['clock']));options=compose(materialize(cut,w),actor_access(cut,w)).candidate_actions
                # power_exercises absence also revives the independent *first*
                # exploration route, so only require the renewed basis absent.
                renewed=any(q.get('opportunity')=='RENEWED_EXPLORATION_NOT_ACQUIRED_PURPOSE' for q in options)
                require(not source and not renewed,('historical cut',k,source,renewed));cuts[k]=[source,renewed,[q.get('opportunity') for q in options if q['action']=='PRACTICE']]
            cut=deepcopy(a);cut['body']['rest']=.01
            require(not any(q['action']=='PRACTICE' for q in compose(materialize(cut,w),actor_access(cut,w)).candidate_actions),'bodily limit')
            require(f(a,'home',w['clock']) is None,'wrong site')
        if mode!='decline':
            for _ in range(3):step()
            a,w=own();require(eligible(a['body'],'TURN_OBJECT')[0],'actual bodily development');require(not a['forms'] and not a['projects'] and not a['possible_ends'],'lawful nonformation');require(all(q['practice'][0]['opportunity']=='HISTORICALLY_EXERCISED_POSSIBILITY' for q in packets if q['practice'] and q['stage']=='PRACTICE' and q['practice'][0].get('opportunity')!='FIRST_EXERCISE_NOT_ACQUIRED_PURPOSE'),'actual incumbent packet')
            r.close();r=ConstitutiveRuntime(db,semantic=svc);stage='TURN_OBJECT';step();a,w=own();obj=w['material_objects']['tile'];require(ordinary_object_state(w,obj)['face']==1 and obj['ordinary_handling_history'][0]['participant']=='nadia','actual material consequence');require(not a['forms'] and not a['projects'],'no motive imposed')
        else:
            step();a,w=own();require(w['public_history'][-1]['action']=='WAIT','no forced repetition')
        require(r.verify()['valid'],'ledger');end=deepcopy((a,w));r.close();r=ConstitutiveRuntime(db,semantic=svc);require(own()==end and r.verify()['valid'],'cold reopen');r.close()
        return {'mode':mode,'patched':patched,'renewal_after_first':later[0]['opportunity'],'cuts':cuts,'actual':events,'packets':packets,'final_face':ordinary_object_state(w,w['material_objects']['tile'])['face'],'final_forms':len(a['forms']),'world_digest':digest(w)}

if __name__=='__main__':
    patched=hasattr(mediated_efficacy,'prior_unpurposed_bodily_exploration')
    print(json.dumps({'arms':[arm(m,patched) for m in ('selected','external','decline')],'patched':patched},sort_keys=True,separators=(',',':')))
