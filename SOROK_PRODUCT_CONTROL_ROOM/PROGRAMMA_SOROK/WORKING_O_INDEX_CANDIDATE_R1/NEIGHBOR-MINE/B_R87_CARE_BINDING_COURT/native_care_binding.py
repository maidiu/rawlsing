"""Native recipient binding court, exact detached C final; no owner code edits."""
import json
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from um_sorok_organism.types import newborn,digest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.inference_handoffs import expand_development_decisions
from test_h39_m2_dependent_mobility import mobility_world

def require(test,label):
    if not test:raise RuntimeError(label)

def arm(mode):
    phase='first';offers=[];choice=[];old=[]
    def policy(t,p):
        if t=='expression':return {'task':t,'surface':'Ordinary life.'}
        if t=='development':
            if phase=='first' and p['actor']['id']=='mother':
                rows=[(i,b) for i,b in enumerate(p.get('historically_possible_lived_affects',[])) if b['source_kind']=='RECEIVED_SIGN' and 'performed_signal' in b['cue_terms']]
                require(len(rows)==1,'origin signal');i,b=rows[0]
                return expand_development_decisions(p,{'task':t,'decisions':[{'offer':'historically_possible_lived_affects','index':i,'construct':'LIVED_FORM_AFFECT','augment':{'affect_name':'concern','personal_sense':'A call matters here.','course_orientation':'APPROACH'}}]})
            return {'task':t,'candidates':[]}
        require(t=='actor_attempt',t)
        if p['actor']['id']!='mother':return {'task':t,'action':'WAIT'}
        rows=[q for q in p['practical_options'] if q['operation']=='CARE']
        if phase=='first' and p.get('requesting_actor')=='nadia':
            q,=[q for q in rows if q.get('project_id')=='care' and q['world_request']['addressed_party_ref']=='nadia'];old.append(q['option_id']);return {'task':t,'practical_option_id':q['option_id']}
        if phase=='test':
            offers.extend(deepcopy(rows))
            pid={'own_absent':'care','caller_rebind':None,'own_generic':None,'response_absent':'care','response_generic':None,'response_bound':'care-other'}[mode]
            match=[q for q in rows if q.get('project_id')==pid]
            if mode=='response_absent':
                require(not match,'absent project offered as response');return {'task':t,'practical_option_id':old[0]}
            require(len(match)==1,('one matching offer',mode,match));choice.append(deepcopy(match[0]));return {'task':t,'practical_option_id':match[0]['option_id']}
        return {'task':t,'action':'WAIT'}
    svc=ValidatingSemanticService(CallbackLLMProvider(policy))
    with TemporaryDirectory() as d:
        db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=svc);w,people=mobility_world();n=next(q for q in people if q['id']=='nadia');n['body']['comfort']=.10
        o=newborn('other','Other','home');o['body']['comfort']=.10;people.append(o)
        if mode=='response_bound':next(q for q in people if q['id']=='mother')['projects'].append({'id':'care-other','object':'care for other child','means':['CARE'],'addressed_party_ref':'other','status':'active'})
        for site in ('home','workshop'):w['sites'][site]['ordinary_environment']={'source_ref':'care visibility '+site,'origin_clock':0,'phases':[{'ticks':24,'light':'lit','sound_path':'audible'},{'ticks':24,'light':'dark','sound_path':'audible'}]}
        r.ledger.initialize(w,people)
        def snap():return deepcopy((r.ledger.world()[1],r.ledger.actors(),r.ledger.events()))
        require(r.step('nadia',requested_action='SIGNAL',target='mother')['status']=='PERFORMED','first care')
        phase='travel';require(r.step('father',requested_action='MOVE',object_ref='home')['status']=='PERFORMED','father arrives');require(r.step('father',requested_action='CARRY_CHILD',target='nadia',object_ref='workshop')['status']=='PERFORMED','relocate')
        if mode.startswith('own') or mode=='caller_rebind':phase='unanswered';require(r.step('other',requested_action='SIGNAL',target='mother')['status']=='PARTIAL','unanswered')
        phase='test';before=snap();error=None;res=None
        try:
            if mode.startswith('response'):res=r.step('other',requested_action='SIGNAL',target='mother')
            else:res=r.step('mother',**({'target':'other'} if mode=='caller_rebind' else {}))
        except ValueError as e:error=str(e)
        after=snap();unchanged=before==after
        if error:require(unchanged,'atomic refusal')
        expected={'own_absent':('ACTOR_SELECTED_UNAVAILABLE_ADDRESSED_PARTY',None),'caller_rebind':('CARE_CALLER_CANNOT_SUPPLY_UNSELECTED_RECIPIENT',None),'own_generic':(None,'BLOCKED'),'response_absent':('UNKNOWN_OR_AMBIGUOUS_PRACTICAL_OPTION_ID',None),'response_generic':(None,'PERFORMED'),'response_bound':(None,'PERFORMED')}
        require((error,res.get('status') if res else None)==expected[mode],('outcome',mode,error,res))
        tail=after[1]['mother']['evidence_paths'][-1]
        if mode in ('response_generic','response_bound'):
            require(tail['selected_project_refs']==([] if mode=='response_generic' else ['care-other']),'no absent undertaking attribution')
            require(after[0]['public_history'][-1]['coactor_action']=='CARE' and after[1]['other']['body']['comfort']>before[1]['other']['body']['comfort'],'actual recipient relief')
        elif mode=='own_generic':
            require(after[0]['public_history'][-1]['social_reproductive_labor_ref'] is None and after[1]['other']['body']['comfort']==before[1]['other']['body']['comfort'],'no silent care')
        require(r.verify()['valid'],'ledger valid');r.close();r=ConstitutiveRuntime(db,semantic=svc);require(snap()==after and r.verify()['valid'],'cold');r.close()
        return {'mode':mode,'error':error,'status':res.get('status') if res else None,'unchanged':unchanged,'choice':choice,'offers':[(q.get('project_id'),q.get('binding_status'),q['world_request'].get('addressed_party_ref')) for q in offers],'new_public':after[0]['public_history'][len(before[0]['public_history']):],'new_care':after[0].get('care_labor_records',[])[len(before[0].get('care_labor_records',[])):],'other_before':before[1]['other']['body'],'other_after':after[1]['other']['body'],'mother_tail':after[1]['mother']['evidence_paths'][-1]}

if __name__=='__main__':
    arms=[arm(m) for m in ('own_absent','caller_rebind','own_generic','response_absent','response_generic','response_bound')]
    require(arms[-2]['new_public']==arms[-1]['new_public'] and arms[-2]['other_after']==arms[-1]['other_after'],'matched material response despite different practical attribution')
    print(json.dumps({'arms':arms,'native_arms':len(arms)},sort_keys=True,separators=(',',':')))
