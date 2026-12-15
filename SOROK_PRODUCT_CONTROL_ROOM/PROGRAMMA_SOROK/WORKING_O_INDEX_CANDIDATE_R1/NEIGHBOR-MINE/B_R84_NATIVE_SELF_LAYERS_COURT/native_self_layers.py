"""R37 actual elected work -> orientation -> exercised self -> independent revision.
The generic legacy revision path is used, not a typed private/relief reconstitution.
"""
import json,tempfile
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.types import adult,blank_world,copy,digest
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.historical_self_organization import pre_cue_pressures

def ck(c,m):
    if not c:raise AssertionError(m)

def arm(mode):
    state={'stage':'rest','parent':None,'self':None,'observed':[],'offers':[]}
    def cb(task,p):
        if task=='expression':return {'task':task,'surface':'Ordinary activity.'}
        stage=state['stage']
        if task=='actor_attempt':
            opts=[x for x in p['practical_options'] if x['operation']=='WORK' and x.get('project_id')=='work']
            if stage=='final':state['observed'].append(len(opts))
            if stage!='rest' and opts:return {'task':task,'practical_option_id':opts[0]['option_id']}
            return {'task':task,'action':'WAIT'}
        ck(task=='development',task)
        if stage=='origin':
            q,=p['historically_possible_recurrent_livelihood_orientation']
            return {'task':task,'candidates':[{'kind':'ACQUIRE_HISTORICAL_ORIENTATION','operation':'WORK','orientation_mode':'APPROACH','perceived_cue_ref':q['current_received_work_sign_ref'],'recurrent_work_practice':q}]}
        if stage=='self':
            return {'task':task,'candidates':[{'kind':'ACTOR_SELF_MODEL','source_orientation_ref':state['parent'],'operative_action':'WORK','orientation_mode':'WITHHOLD','claim':'I want to stop repeating this work for now.'}]}
        if stage=='revision':
            cs=[]
            if mode in ('parent','both'):cs.append({'kind':'REVISE_HISTORICAL_ORIENTATION','orientation_ref':state['parent'],'revision_mode':'INHIBIT'})
            if mode in ('child','both'):cs.append({'kind':'REVISE_OPERATIVE_SELF_ORGANIZATION','self_organization_ref':state['self'],'revision_mode':'INHIBIT'})
            return {'task':task,'candidates':cs}
        return {'task':task,'candidates':[]}
    def pressure(rt):
        a=rt.ledger.actor('worker')[1];w=rt.ledger.world()[1];e=actor_access(a,w);e.cues=[]
        return sorted((q['source_family'],q['polarity']) for q in pre_cue_pressures(materialize(a,w),e)['currents'] if q['action']=='WORK')
    def work(rt,stage):
        state['stage']='rest'
        for _ in range(3):rt.step('worker',requested_action='REST')
        state['stage']=stage;r=rt.step('worker');ck((r['attempt'],r['status'])==('WORK','PERFORMED'),r)
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'life.db';svc=ValidatingSemanticService(CallbackLLMProvider(cb));rt=ConstitutiveRuntime(str(path),semantic=svc)
        try:
            w=blank_world();w['accounts']['workshop_steward']=100.
            a=adult('worker','Worker','workshop');a['body']['rest']=.99;a['projects']=[{'id':'work','object':'livelihood','means':['WORK'],'status':'active'}]
            rt.ledger.initialize(w,[a]);work(rt,'ordinary');work(rt,'ordinary');work(rt,'origin')
            a=rt.ledger.actor('worker')[1];parent,=a['historical_orientations'];state['parent']=parent['id']
            ck(pressure(rt)==[('NONDECLARATIVE_PRACTICE','APPROACH')],'initial orientation')
            work(rt,'self');a=rt.ledger.actor('worker')[1];sf,=a['self_model']['operative'];state['self']=sf['id']
            ck(sf['source_orientation_ref']==parent['id'],'derived origin missing')
            before=pressure(rt);ck(before==[('ACQUIRED_SELF_ORGANIZATION','WITHHOLD'),('NONDECLARATIVE_PRACTICE','APPROACH')],before)
            work(rt,'revision')
            a=rt.ledger.actor('worker')[1];w=rt.ledger.world()[1];preworld=digest(w)
            p,=a['historical_orientations'];s,=a['self_model']['operative']
            ck({k:v for k,v in p.items() if k!='revisions'}=={k:v for k,v in parent.items() if k!='revisions'},'origin altered')
            ck({k:v for k,v in s.items() if k!='revisions'}=={k:v for k,v in sf.items() if k!='revisions'},'child altered')
            ck(len(p['revisions'])==int(mode in ('parent','both')),p)
            ck(len(s['revisions'])==int(mode in ('child','both')),s)
            rt.close();rt=ConstitutiveRuntime(str(path),semantic=svc)
            after=pressure(rt)
            expected={'none':before,'parent':[('ACQUIRED_SELF_ORGANIZATION','WITHHOLD')],'child':[('NONDECLARATIVE_PRACTICE','APPROACH')],'both':[]}[mode]
            ck(after==expected,(mode,after))
            state['stage']='rest'
            for _ in range(3):rt.step('worker',requested_action='REST')
            state['stage']='final';out=rt.step('worker')
            ck(len(state['observed'])==1,'missing actual selection');ck(out['attempt']==('WAIT' if mode=='parent' else 'WORK'),out)
            w2=rt.ledger.world()[1];ck(w2['accounts']['worker']==(1.25 if mode=='parent' else 1.5),w2['accounts'])
            ck(rt.verify()['valid'],'invalid ledger')
            return {'mode':mode,'preworld_digest':preworld,'before':before,'after':after,'parent_revision_count':len(p['revisions']),'child_revision_count':len(s['revisions']),
                'later_work_option_count':state['observed'][0],'later_attempt':out['attempt'],'later_cash':w2['accounts']['worker'],'verified':True}
        finally:rt.close()

if __name__=='__main__':
    rows=[arm(m) for m in ('none','parent','child','both')]
    ck(len({r['preworld_digest'] for r in rows})==1,'material divergence at revision')
    print(json.dumps(rows,indent=2,sort_keys=True))
