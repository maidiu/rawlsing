"""H14: existing acquired powers may become means of an independently new end.

A received change in a care relationship is historical context, not evidence
of freed hours or a reason the actor must adopt. An actually selected encounter
with a different object and retained facility support optional generability via
the incumbent incidental-end / prospective trial / distinct later uptake owner.
No automatic motive, general transfer, material right or new scheduler.
"""
from .types import stable_id, copy, digest, GRADE
from .historical_witnessed_autonomy import historical_autonomy_basis_available
from .practical_powers import active_repair_technique
from .historical_symbolic_means import performed_episode

KIND='NEW_DIRECTION_AFTER_RECEIVED_CHANGE_IN_CARE'
CHOSEN='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'


def _view(owner):
    if isinstance(owner,dict):return owner
    return {'id':owner.actor,**{k:getattr(owner,k,[]) for k in (
        'evidence_paths','lived_genesis_episodes','participation_history','power_exercises',
        'practice_exposures','object_encounters','possible_ends','projects')}}


def _one(rows):return rows[0] if len(rows)==1 else None


def _occurrence(actor,event,experience,operation,obj,sign,trial=None):
    e=_one([e for e in actor['lived_genesis_episodes'] if e.get('actor')==actor['id']
        and e.get('event_ref')==event and e.get('experience_ref')==experience
        and e.get('actor_felt_attempt')==operation and e.get('selection_source')==CHOSEN
        and e.get('selected_possible_end_trial_ref')==trial
        and e.get('selected_project_refs')==[] and isinstance(e.get('selected_practical_option_ref'),str)
        and sign in e.get('received_sign_refs',[])])
    if (not e or type(e.get('clock')) is not int or not isinstance(e.get('location'),str)
            or e.get('id')!=stable_id('personally_lived_genesis_episode',{'actor':actor['id'],'event':event,'experience':experience})
            or not performed_episode(actor,e)):return None
    p=_one([p for p in actor['evidence_paths'] if p.get('event')==event and p.get('experience_ref')==experience
        and p.get('practical_option_ref')==e['selected_practical_option_ref'] and sign in p.get('received_cue_refs',[])])
    o=_one([o for o in actor['object_encounters'] if o.get('actor')==actor['id'] and o.get('event_ref')==event
        and o.get('experience_ref')==experience and o.get('material_object_ref')==obj
        and o.get('perceived_cue_ref')==sign and o.get('source_kind')=='performed_'+operation.lower()
        and o.get('personally_attempted_operation')==operation])
    if (not p or not o or o.get('id')!=stable_id('object_experience',
            {'actor':actor['id'],'event':event,'cue':sign,'object':obj})):return None
    return {'episode_ref':e['id'],'clock':e['clock'],'location':e['location'],'encounter_ref':o['id'],
            'event_ref':event,'experience_ref':experience,'sign_ref':sign,'operation':operation,
            'trial_ref':trial,'option_ref':e['selected_practical_option_ref']}


def _facility(actor,site):
    facility=active_repair_technique(actor,site)
    if not facility:return None
    sources=[]
    for ref in (facility['basis']['earlier_exercise_ref'],facility['basis']['later_exercise_ref']):
        r=_one([r for r in actor['power_exercises'] if r.get('id')==ref])
        if not r:return None
        own=_occurrence(actor,r['event_ref'],r['experience_ref'],'REPAIR',r['worked_object_ref'],r['own_selected_repair_sign_ref'])
        if not own:return None
        sources.append(own)
    return {'facility_ref':facility['id'],'facility_digest':digest(facility),'sources':sources,
            'objects':copy(facility['basis']['distinct_worked_objects'])}


def _standing(owner,b):
    a=_view(owner)
    if not isinstance(b,dict) or b.get('relation_kind')!=KIND or b.get('actor')!=a['id']:return False
    if b.get('id')!=stable_id('independent_direction_basis',{k:v for k,v in b.items() if k!='id'}):return False
    f=_facility(a,b['location'])
    if f!=b.get('facility'):return False
    w=_one([p['witnessed_autonomy_basis_analytic_only'] for p in a['evidence_paths']
        if (p.get('witnessed_autonomy_basis_analytic_only') or {}).get('id')==b['care_witness_ref']])
    if not w or digest(w)!=b['care_witness_digest'] or not historical_autonomy_basis_available(a,w,b['care_operations']):return False
    o=b['origin_inspection']
    actual=_occurrence(a,o['event_ref'],o['experience_ref'],'INSPECT',b['world_material_object_ref'],o['sign_ref'])
    return (actual==o and o['location']==b['location']==w['location']
        and max(x['clock'] for x in f['sources'])<w['clock']<o['clock']
        and b['world_material_object_ref'] not in f['objects']
        and b['origin_event_ref']==o['event_ref'] and b['source_cue_ref']==o['sign_ref'])


def possible_independent_directions(actor,experience,event_ref):
    if experience.get('actor')!=actor['id'] or experience.get('own_action')!='INSPECT' or experience.get('status')!='PERFORMED':return []
    sel=experience.get('own_practical_selection') or {};obj=(sel.get('world_request') or {}).get('material_object_ref')
    if not isinstance(obj,str) or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT' or sel.get('possible_end_trial') is not None or sel.get('selected_project_refs')!=[]:return []
    s=_one([c for c in experience.get('perceived_cues',[]) if c.get('kind')=='performed_inspect' and c.get('source_actor')==actor['id'] and c.get('material_object_ref')==obj])
    if not s:return []
    o=_occurrence(actor,event_ref,experience['ref'],'INSPECT',obj,s['id'])
    if not o:return []
    f=_facility(actor,o['location'])
    if not f or obj in f['objects']:return []
    if any(e.get('origin_material_object_ref')==obj and (e.get('incidental_object_end_basis') or {}).get('relation_kind')==KIND for e in actor['possible_ends']):return []
    for p in reversed(actor['evidence_paths']):
        w=p.get('witnessed_autonomy_basis_analytic_only')
        if not w or w['location']!=o['location'] or not max(x['clock'] for x in f['sources'])<w['clock']<o['clock']:continue
        ops=[w['prior_care_sources'][0]['operation']]
        b={'relation_kind':KIND,'actor':actor['id'],'location':o['location'],
            'facility':f,'care_witness_ref':w['id'],'care_witness_digest':digest(w),'care_operations':ops,
            'origin_inspection':o,'origin_event_ref':event_ref,'source_cue_ref':s['id'],'world_material_object_ref':obj,
            'not_reallocated_time_or_compulsory_new_end':True,'grade':GRADE}
        b['id']=stable_id('independent_direction_basis',b)
        if _standing(actor,b):return [{'incidental_object_end_basis':b,'source_cue_ref':s['id'],
            'world_material_object_ref':obj,'candidate_future_activities':['INSPECT','REPAIR'],
            'optional_distinct_personal_object_not_maintenance_of_care':True,'source_grade':GRADE}]
    return []


def direction_basis_available(owner,b,location):
    return not b or b.get('relation_kind')!=KIND or (b['location']==location and _standing(owner,b))


def _trial_occurrence(actor,end,t):
    b=end['incidental_object_end_basis'];obj=b['world_material_object_ref']
    if t.get('operation')!='INSPECT' or t.get('source_material_object_ref')!=obj or t.get('actor_experienced_status')!='PERFORMED' or t.get('eliciting_possible_end_ref')!=end['id']:return None
    rows=[_occurrence(actor,t['event_ref'],t['experience_ref'],'INSPECT',obj,s,t['original_situated_trial_ref']) for s in t['received_sign_refs']]
    return _one([r for r in rows if r and r['location']==b['location'] and r['clock']>b['origin_inspection']['clock']])


def qualify_direction_takeup(actor,experience,event_ref,end):
    b=end['incidental_object_end_basis'];obj=b['world_material_object_ref'];sel=experience.get('own_practical_selection') or {}
    if not direction_basis_available(actor,b,experience.get('location')) or experience.get('own_action')!='REPAIR' or experience.get('status')!='PERFORMED' or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT' or sel.get('selected_project_refs')!=[] or sel.get('possible_end_trial') is not None:return None
    sign=_one([c for c in experience.get('perceived_cues',[]) if c.get('kind')=='performed_repair' and c.get('source_actor')==actor['id'] and c.get('material_object_ref')==obj])
    if not sign:return None
    later=_occurrence(actor,event_ref,experience['ref'],'REPAIR',obj,sign['id'])
    if not later:return None
    for t in reversed(end.get('trial_history',[])):
        prior=_trial_occurrence(actor,end,t)
        if prior and prior['clock']<later['clock'] and prior['event_ref']!=event_ref:
            return {'possible_end_ref':end['id'],'later_perceived_cue_ref':sign['id'],'source_trial_ref':t['id'],
                'source_object_ref':obj,'origin_incidental_good_ref':b['id'],'historical_direction_basis_ref':b['id'],
                'prior_trial_occurrence':prior,'later_repair_occurrence':later}
    return None


def direction_project_available(owner,project,location):
    t=project.get('incidental_takeup_basis') or {}
    a=_view(owner)
    end=_one([e for e in a['possible_ends'] if e.get('id')==project.get('possible_end_ref') and e.get('status')=='TAKEN_UP_AS_PRACTICAL_PROJECT'])
    if 'historical_direction_basis_ref' not in t:
        b=(end or {}).get('incidental_object_end_basis') or {}
        use=b.get('selected_attention_use')
        if use is not None or 'selected_attention_use_ref' in t:
            from .unintended_goods import selected_attention_end_standing
            return bool(end and use and t.get('selected_attention_use_ref')==use.get('id')
                        and t.get('origin_incidental_good_ref')==b.get('id')
                        and project.get('material_object_ref')==b.get('world_material_object_ref')
                        and selected_attention_end_standing(owner,end))
        return not (end and b.get('relation_kind')==KIND)
    if not end:return False
    b=end.get('incidental_object_end_basis') or {}
    if b.get('id')!=t['historical_direction_basis_ref'] or not direction_basis_available(a,b,location) or project.get('means')!=['REPAIR'] or project.get('material_object_ref')!=b['world_material_object_ref']:return False
    tr=_one([r for r in end['trial_history'] if r['id']==t['source_trial_ref']])
    if not tr or _trial_occurrence(a,end,tr)!=t['prior_trial_occurrence']:return False
    o=t['later_repair_occurrence'];actual=_occurrence(a,o['event_ref'],o['experience_ref'],'REPAIR',b['world_material_object_ref'],o['sign_ref'])
    return bool(actual==o and o['clock']>t['prior_trial_occurrence']['clock'] and o['location']==location
        and _one([r for r in end.get('subsequent_takeup',[]) if r['project_ref']==project['id'] and r['event']==o['event_ref'] and r['takeup_evidence'].get('incidental_takeup_basis')==t]))
