"""Independent R37 life court: experienced obstruction -> optional orientation -> later offer.
No model call, source modifications, or synthetic history injection.
"""
import json,tempfile
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.types import adult,blank_world,copy,digest
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.institutional_lifecycle import POLICY,phase_at
from um_sorok_organism.historical_self_organization import pre_cue_pressures

def ck(c,m):
    if not c:raise AssertionError(m)

def arm(mode):
    state={'third':False,'later':False,'offers':[],'attempt_packets':[]}
    def cb(task,p):
        if task=='expression':return {'task':task,'surface':'Ordinary activity.'}
        if task=='actor_attempt':
            if state['later']:
                state['attempt_packets'].append(copy(p))
                opts=[x for x in p['practical_options'] if x['operation']=='WORK' and x.get('project_id')=='work']
                if opts:return {'task':task,'practical_option_id':opts[0]['option_id']}
            return {'task':task,'action':'WAIT'}
        ck(task=='development',task)
        q=p.get('historically_possible_recurrent_livelihood_orientation',[])
        if p['experience'].get('own_action')=='WORK':state['offers'].append(copy(q))
        if not state['third'] or not q or mode=='ABSTAIN':return {'task':task,'candidates':[]}
        ck(len(q)==1,'duplicate orientation offer')
        return {'task':task,'candidates':[{'kind':'ACQUIRE_HISTORICAL_ORIENTATION','operation':'WORK','orientation_mode':mode,
            'perceived_cue_ref':q[0]['current_received_work_sign_ref'],'recurrent_work_practice':q[0]}]}
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'life.db';svc=ValidatingSemanticService(CallbackLLMProvider(cb));rt=ConstitutiveRuntime(str(path),semantic=svc)
        try:
            w=blank_world();w['accounts']['workshop_steward']=100.
            w['institutional_lifecycle_charters']={'workshop':{'id':'independent-suspension','policy':POLICY,'source_ref':'authored-world-obstruction',
                'controller':'workshop_steward','operations':['WORK'],'restrict_entry':False,'restrict_supply':False,
                'transitions':[{'id':'suspension','clock':1,'state':'SUSPENDED'},{'id':'reopen','clock':4,'state':'OPERATING'}]}}
            a=adult('worker','Worker','workshop');a['body']['rest']=.99
            a['projects']=[{'id':'work','object':'livelihood','means':['WORK'],'status':'active'}]
            rt.ledger.initialize(w,[a]);rt.step('worker',requested_action='REST')
            results=[]
            for i in range(3):
                state['third']=i==2;out=rt.step('worker',requested_action='WORK');results.append([out['attempt'],out['status']])
            ck(results==[['WORK','BLOCKED']]*3,results)
            state['third']=False
            a=rt.ledger.actor('worker')[1];w=rt.ledger.world()[1]
            ck(phase_at(w,'workshop')['phase']=='OPERATING','independent reopening absent')
            ck(len(a['labor_dependency_encounters'])==3,'missing personally experienced obstruction')
            ck([len(q) for q in state['offers']]==[0,0,1],state['offers'])
            ck(not w['material_claims'],'blocked work produced goods or wages')
            formed=a.get('historical_orientations',[])
            ck(len(formed)==int(mode!='ABSTAIN'),formed)
            if formed:
                ck(formed[0]['orientation_mode']==mode,formed)
                ck(len(formed[0]['recurrent_livelihood_ground']['previous_objective_attempt_refs'])==2,formed)
            rt.close();rt=ConstitutiveRuntime(str(path),semantic=svc)
            a=rt.ledger.actor('worker')[1];w=rt.ledger.world()[1]
            access=actor_access(a,w);access.cues=[]
            pressure=pre_cue_pressures(materialize(a,w),access)
            pol=sorted(x['polarity'] for x in pressure['currents'] if x['action']=='WORK')
            expected={'APPROACH':['APPROACH'],'WITHHOLD':['WITHHOLD'],'AMBIVALENT':['APPROACH','WITHHOLD'],'ABSTAIN':[]}[mode]
            ck(pol==expected,(mode,pol))
            sit=compose(materialize(a,w),actor_access(a,w))
            actual_options=[q for q in sit.candidate_actions if q.get('action')=='WORK']
            state['later']=True;out=rt.step('worker')
            ck(len(state['attempt_packets'])==1,'missing actual later callback')
            p=state['attempt_packets'][0]
            opts=[q for q in p['practical_options'] if q['operation']=='WORK' and q.get('project_id')=='work']
            ck(out['attempt']==('WORK' if opts else 'WAIT'),out)
            ck(out['status']=='PERFORMED',out)
            a2=rt.ledger.actor('worker')[1];w2=rt.ledger.world()[1]
            ck(len(w2['material_claims'])==int(out['attempt']=='WORK'),w2['material_claims'])
            ck(rt.verify()['valid'],'invalid ledger')
            return {'mode':mode,'experienced_statuses':results,'offer_counts':[len(q) for q in state['offers'][:3]],'reopened_phase':phase_at(w,'workshop')['phase'],
                'historical_ground':formed[0]['recurrent_livelihood_ground'] if formed else None,'uncued_polarities':pol,'reopened_world_digest':digest(w),
                'later_work_action_candidate_count':len(actual_options),'later_work_project_option_count':len(opts),
                'later_attempt':out['attempt'],'later_status':out['status'],'later_cash':w2['accounts'].get('worker',0.),'verified':True}
        finally:rt.close()

if __name__=='__main__':
    rows=[arm(m) for m in ('ABSTAIN','APPROACH','WITHHOLD','AMBIVALENT')]
    ck(len({r['reopened_world_digest'] for r in rows})==1,'material histories diverged before later action')
    ck([r['later_attempt'] for r in rows]==['WORK','WORK','WAIT','WORK'],rows)
    ck([r['later_cash'] for r in rows]==[.25,.25,0.,.25],rows)
    print(json.dumps(rows,indent=2,sort_keys=True))
