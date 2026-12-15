"""Native acquisition of particular commitment through chosen project-free care."""
import json
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from um_sorok_organism.types import newborn,digest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import materialize,actor_access,compose
from test_h39_m2_dependent_mobility import mobility_world

def require(test,label):
    if not test:raise RuntimeError(label)

def arm(mode):
    phase='first';offers=[];elections=[];acquisitions=[]
    def policy(t,p):
        if t=='expression':return {'task':t,'surface':'Ordinary life.'}
        if t=='development':
            if p['actor']['id']=='mother':
                candidates=p.get('historically_possible_care_practices',[])
                acquisitions.append([phase,deepcopy(candidates)])
                if phase=='second' and mode in ('acquire','forged','absent'):
                    require(len(candidates)==1,'candidate from exact two costs');q=deepcopy(candidates[0])
                    if mode=='forged':q['recipient_ref']='nadia'
                    return {'task':t,'candidates':[q]}
            return {'task':t,'candidates':[]}
        require(t=='actor_attempt',t)
        if p['actor']['id']!='mother':return {'task':t,'action':'WAIT'}
        rows=[q for q in p['practical_options'] if q['operation']=='CARE']
        if phase=='first' and p.get('requesting_actor')=='nadia':
            q,=[q for q in rows if q.get('project_id')=='care' and q['world_request']['addressed_party_ref']=='nadia'];return {'task':t,'practical_option_id':q['option_id']}
        if phase in ('one','second'):
            q,=[q for q in rows if q.get('project_id') is None and q.get('binding_status')=='UNATTRIBUTED_OPERATION'];elections.append(deepcopy(q));return {'task':t,'practical_option_id':q['option_id']}
        if phase=='later':
            selected=[q for q in rows if q.get('grounds_status')=='HISTORICALLY_PRACTICED_PARTICULAR_CARE' and q['world_request']['addressed_party_ref']=='other'];offers.extend(deepcopy(selected))
            require(len(selected)==int(mode=='acquire'),('particular practice offer',mode,selected))
            if selected:return {'task':t,'practical_option_id':selected[0]['option_id']}
        return {'task':t,'action':'WAIT'}
    svc=ValidatingSemanticService(CallbackLLMProvider(policy))
    with TemporaryDirectory() as d:
        db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=svc);w,people=mobility_world();next(q for q in people if q['id']=='nadia')['body']['comfort']=.10
        for ref in ('other','third'):
            o=newborn(ref,ref,'home');o['body']['comfort']=.10;people.append(o)
        # Independent existing mobility authority, not a generated caregiver relation.
        w['dependent_mobility_authorities']['other']={**w['dependent_mobility_authorities']['nadia'],'id':'other-care','source_ref':'authored-other-care-arrangement'}
        for site in ('home','workshop'):w['sites'][site]['ordinary_environment']={'source_ref':'care visibility '+site,'origin_clock':0,'phases':[{'ticks':24,'light':'lit','sound_path':'audible'},{'ticks':24,'light':'dark','sound_path':'audible'}]}
        r.ledger.initialize(w,people)
        def snap():return deepcopy((r.ledger.world()[1],r.ledger.actors(),r.ledger.events()))
        def own(a='mother'):return r.ledger.actor(a)[1]
        require(r.step('nadia',requested_action='SIGNAL',target='mother')['status']=='PERFORMED','first care')
        phase='travel';require(r.step('father',requested_action='MOVE',object_ref='home')['status']=='PERFORMED','father arrives');require(r.step('father',requested_action='CARRY_CHILD',target='nadia',object_ref='workshop')['status']=='PERFORMED','relocate Nadia')
        phase='one';require(r.step('other',requested_action='SIGNAL',target='mother')['status']=='PERFORMED','first project-free care');require(not own().get('care_practical_commitments'),'not acquired after one')
        phase='second';before=snap();error=None
        try:x=r.step('third' if mode=='split' else 'other',requested_action='SIGNAL',target='mother');require(x['status']=='PERFORMED','second care')
        except ValueError as e:error=str(e)
        if mode=='forged':
            require(error=='CARE_COMMITMENT_FORGED_recipient_ref' and snap()==before,('forged atomic',error));require(r.verify()['valid'],'ledger');r.close();return {'mode':mode,'error':error,'acquisitions':acquisitions,'atomic':True}
        require(error is None,('unexpected',error));after_second=snap();a=own();rows=a.get('care_contribution_episodes',[]);practices=a.get('care_practical_commitments',[])
        require([q['recipient_ref'] for q in rows]==['nadia','other','third' if mode=='split' else 'other'],'exact actual cost recipients')
        require(all(q['bodily_cost_rest_delta']>0 for q in rows),'actual costs');require(len(practices)==int(mode in ('acquire','absent')),'optional particular formation')
        require(not any(p.get('addressed_party_ref')=='other' for p in a['projects']),'no preinstalled other project')
        if practices:require(practices[0]['source_contribution_refs']==[q['id'] for q in rows[1:]] and practices[0]['recipient_ref']=='other','two distinct sources')
        if mode=='split':require(not acquisitions[-1][1],'split recipients no candidate')
        if mode=='absent':
            phase='travel';require(r.step('father',requested_action='MOVE',object_ref='home')['status']=='PERFORMED','return father');require(r.step('father',requested_action='CARRY_CHILD',target='other',object_ref='workshop')['status']=='PERFORMED','relocate other')
        phase='later';x=r.step('mother');require(x['status']=='PERFORMED' and x['attempt']==('CARE' if mode=='acquire' else 'WAIT'),'later actual choice')
        end=snap();require(r.verify()['valid'],'ledger');r.close();r=ConstitutiveRuntime(db,semantic=svc);require(snap()==end and r.verify()['valid'],'cold');r.close()
        return {'mode':mode,'error':error,'acquisitions':acquisitions,'elections':elections,'costs':rows,'practices':practices,'offers':offers,'after_second_world':digest(after_second[0]),'after_second_other':after_second[1]['other']['body'],'later_action':x['attempt'],'later_other_body':end[1]['other']['body'],'last_public':end[0]['public_history'][-1],'last_mother_path':end[1]['mother']['evidence_paths'][-1]}

if __name__=='__main__':
    arms=[arm(m) for m in ('acquire','decline','split','forged','absent')]
    require(arms[0]['after_second_world']==arms[1]['after_second_world'] and arms[0]['after_second_other']==arms[1]['after_second_other'],'matched actual origin')
    print(json.dumps({'arms':arms,'native_arms':len(arms)},sort_keys=True,separators=(',',':')))
