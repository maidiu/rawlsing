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
RELIEF_KIND='NEW_DIRECTION_AFTER_EXERCISED_ALTERNATIVE_PROVISION'
DIRECTION_KINDS=frozenset((KIND,RELIEF_KIND))


def is_direction_basis(b):
    return isinstance(b,dict) and b.get('relation_kind') in DIRECTION_KINDS
CHOSEN='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'


def _view(owner):
    if isinstance(owner,dict):return owner
    # The new direction reads the actual form and its prior native
    # work/care ancestry as well as the original H14 object history.
    return {**vars(owner),'id':owner.actor}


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


def _relief_uses(a,site,clock,*,expected=None):
    """A constituted relief-related form is actually exercised again.

    Mere receipt of money or recruitment of the form is insufficient.
    Use the incumbent explicitly elected project-free exercise reader.
    """
    from .historical_formation import historical_form_standing,project_free_formation_source_rows
    for fid,f in sorted(a.get('forms',{}).items()):
        if expected and fid!=expected.get('source_form_ref'):continue
        formation=f.get('historical_formation') or {}
        workcare=formation.get('work_care_basis') or {}
        if ('relief_source' not in workcare or 'DRAW_WAGE_RELIEF' not in formation.get('qualified_operations',[])
                or not historical_form_standing(a,f)):continue
        before=workcare['care']['clock']
        refs=[expected['episode_ref']] if expected else None
        for use in project_free_formation_source_rows(a,f,site,clock,refs):
            if use['operation']!='DRAW_WAGE_RELIEF' or (expected and use!=expected):continue
            ep=_one([e for e in a['lived_genesis_episodes'] if e.get('id')==use['episode_ref']])
            if not ep or ep['clock']<=before:continue
            if 'real_wage_relief_transferred' not in ep.get('received_sign_tags',[]):continue
            yield f,workcare,use,ep


def _relief_direction_standing(a,b):
    try:
        use=b['relief_use'];o=b['origin_inspection'];site=b['location']
        rows=list(_relief_uses(a,site,o['clock'],expected=use))
        if len(rows)!=1:return False
        f,workcare,actual,ep=rows[0]
        if (b['relief_formation_ref']!=f['id'] or b['relief_formation_digest']!=digest(f['historical_formation'])
                or b['relief_work_care_ref']!=workcare['id']
                or b['relief_exercise_clock']!=ep['clock'] or actual!=use
                or b.get('not_reallocated_time_or_compulsory_new_end') is not True
                or b.get('not_relief_purchase_or_transfer_of_competence') is not True):return False
        facility=_facility(a,site)
        if not facility or facility!=b['facility']:return False
        if max(q['clock'] for q in facility['sources'])>=ep['clock']:return False
        if b['world_material_object_ref'] in facility['objects']:return False
        return (_occurrence(a,o['event_ref'],o['experience_ref'],'INSPECT',b['world_material_object_ref'],o['sign_ref'])==o
                and o['location']==site and ep['clock']<o['clock']
                and b['origin_event_ref']==o['event_ref'] and b['source_cue_ref']==o['sign_ref'])
    except (KeyError,TypeError,ValueError,AttributeError):return False


def _standing(owner,b):
    a=_view(owner)
    if not is_direction_basis(b) or b.get('actor')!=a['id']:return False
    if b.get('id')!=stable_id('independent_direction_basis',{k:v for k,v in b.items() if k!='id'}):return False
    if b['relation_kind']==RELIEF_KIND:return _relief_direction_standing(a,b)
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
    if any(e.get('origin_material_object_ref')==obj and is_direction_basis(e.get('incidental_object_end_basis')) for e in actor['possible_ends']):return []
    out=[]
    for p in reversed(actor['evidence_paths']):
        w=p.get('witnessed_autonomy_basis_analytic_only')
        if not w or w['location']!=o['location'] or not max(x['clock'] for x in f['sources'])<w['clock']<o['clock']:continue
        ops=[w['prior_care_sources'][0]['operation']]
        b={'relation_kind':KIND,'actor':actor['id'],'location':o['location'],
            'facility':f,'care_witness_ref':w['id'],'care_witness_digest':digest(w),'care_operations':ops,
            'origin_inspection':o,'origin_event_ref':event_ref,'source_cue_ref':s['id'],'world_material_object_ref':obj,
            'not_reallocated_time_or_compulsory_new_end':True,'grade':GRADE}
        b['id']=stable_id('independent_direction_basis',b)
        if _standing(actor,b):
            out.append({'incidental_object_end_basis':b,'source_cue_ref':s['id'],
                'world_material_object_ref':obj,'candidate_future_activities':['INSPECT','REPAIR'],
                'optional_distinct_personal_object_not_maintenance_of_care':True,'source_grade':GRADE})
            break
    # A genuinely different historical entrance to the same prospective
    # machinery, not a reinterpretation of the old care-change receipt.
    for form,workcare,use,ep in _relief_uses(actor,o['location'],o['clock']):
        if max(x['clock'] for x in f['sources'])>=ep['clock']:continue
        b={'relation_kind':RELIEF_KIND,'actor':actor['id'],'location':o['location'],
            'facility':f,'relief_formation_ref':form['id'],
            'relief_formation_digest':digest(form['historical_formation']),
            'relief_work_care_ref':workcare['id'],'relief_use':use,
            'relief_exercise_clock':ep['clock'],'origin_inspection':o,
            'origin_event_ref':event_ref,'source_cue_ref':s['id'],'world_material_object_ref':obj,
            'not_reallocated_time_or_compulsory_new_end':True,
            'not_relief_purchase_or_transfer_of_competence':True,'grade':GRADE}
        b['id']=stable_id('independent_direction_basis',b)
        if not _standing(actor,b):continue
        out.append({'incidental_object_end_basis':b,'source_cue_ref':s['id'],
                    'world_material_object_ref':obj,'candidate_future_activities':['INSPECT','REPAIR'],
                    'optional_distinct_personal_object_not_maintenance_of_care':True,
                    'source_grade':GRADE})
        if len(out)>=4:break
    return out


def _world_direction_material_standing(world,actor,b):
    """Qualify the material facility and the separately enacted object encounter.

    Existing practice ownership settles the modeled dose. Personally retained
    repair and inspection receipts must each join their own public occurrence.
    Neither a ledger object label nor the relief transfer grants competence.
    """
    from .mediated_efficacy import settled_aggregate_practice_witness
    try:
        aid=actor['id'];site=b['location'];f=b['facility']
        actual=active_repair_technique(actor,site)
        if not actual or actual['id']!=f['facility_ref'] or digest(actual)!=f['facility_digest']:return False
        refs=actual['basis']['aggregate_practice_refs']
        if (not refs or len(refs)!=len(set(refs))
                or any(settled_aggregate_practice_witness(world,actor,ref) is None for ref in refs)):return False
        sources=f['sources'];objects=f['objects']
        if len(sources)!=2 or len(objects)!=2 or len(set(objects))!=2:return False
        pairs=[(src,obj,'REPAIR','worked_material_object_ref') for src,obj in zip(sources,objects)]
        pairs.append((b['origin_inspection'],b['world_material_object_ref'],'INSPECT','inspected_material_object_ref'))
        for src,obj,op,field in pairs:
            occurrence=_one([q for q in world.get('public_history',[]) if q.get('primary_occurrence_cue_ref')==src['sign_ref']])
            sign=_one([q for q in world.get('cues',[]) if q.get('id')==src['sign_ref']])
            if (not occurrence or not sign or src['location']!=site
                    or (occurrence.get('actor'),occurrence.get('action'),occurrence.get('status'),occurrence.get('clock'),occurrence.get(field))!=(aid,op,'PERFORMED',src['clock'],obj)
                    or (sign.get('source_actor'),sign.get('kind'),sign.get('location'),sign.get('clock'),sign.get('material_object_ref'))!=(aid,'performed_'+op.lower(),site,src['clock'],obj)):return False
        return True
    except (KeyError,TypeError,ValueError,AttributeError):return False


def world_relief_direction_standing(world,actor,b):
    """World-side source guard, separate from the semantic meaning.

    The original work-care basis retains its exact H264 and material
    ancestry. The later elected draw must also have an actual public
    occurrence and exact native transfer. Not a claim that it paid for the
    newly encountered object or changed the person's hours.
    """
    from .historical_work_care import qualified_recurrent_work_care_refs
    from .historical_formation import qualified_exercised_occurrence
    from .labor_dependency import RELIEF_UNIT
    try:
        refs=qualified_recurrent_work_care_refs(world,actor)
        if b.get('relief_work_care_ref') not in refs:return False
        a={**actor,'qualified_recurrent_work_care_refs':refs}
        if not _standing(a,b) or not _world_direction_material_standing(world,a,b):return False
        use=b['relief_use'];sign=qualified_exercised_occurrence(world,a,use)
        if not sign:return False
        clock=sign['occurrence_clock'];aid=actor['id'];site=b['location']
        event=_one([e for e in world['public_history'] if e.get('primary_occurrence_cue_ref')==sign['own_sign_ref']])
        regime=world['work_regimes'][site];pool=regime['relief_pool_ref']
        ref=stable_id('sourcefree_labor_account_transfer',{'payer':pool,'receiver':aid,'clock':clock,
                        'amount':RELIEF_UNIT,'kind':'TEMPORARY_WORKER_RELIEF_DRAW'})
        claim=_one([q for q in world['material_claims'] if q.get('kind')=='TEMPORARY_WORKER_RELIEF_DRAW'
                    and q.get('recipient')==aid and q.get('clock')==clock])
        return bool(event and event.get('outcome')=='REAL_WAGE_RELIEF_TRANSFERRED'
            and event.get('institutional_policy_ref')==ref and claim
            and claim.get('payer')==pool and claim.get('source_ref')==regime['id']
            and claim.get('amount')==RELIEF_UNIT and claim.get('actor_selection_source')==CHOSEN
            and any(s.get('worker')==aid and s['start_clock']<=clock-1<=s['through_clock']
                    for s in regime['suspensions']))
    except (KeyError,TypeError,ValueError,AttributeError):return False


def qualified_relief_direction_refs(world,actor):
    return sorted({b['id'] for e in actor.get('possible_ends',[])
        if (b:=e.get('incidental_object_end_basis')) and b.get('relation_kind')==RELIEF_KIND
        and world_relief_direction_standing(world,actor,b)})


def world_qualified_independent_directions(world,actor,experience,event_ref):
    return [q for q in possible_independent_directions(actor,experience,event_ref)
            if q['incidental_object_end_basis']['relation_kind']!=RELIEF_KIND
            or world_relief_direction_standing(world,actor,q['incidental_object_end_basis'])]


def require_world_direction_candidates(world,actor,candidates,issued,trial=None):
    """Only actual issued new-direction offers can enter native admission."""
    for q in candidates:
        b=q.get('incidental_object_end_basis') or {}
        if q.get('kind')=='NOTICE_POSSIBLE_END' and b.get('relation_kind')==RELIEF_KIND:
            if not any(row['incidental_object_end_basis']==b for row in issued) or not world_relief_direction_standing(world,actor,b):
                raise ValueError('UNISSUED_WORLD_BACKED_RELIEF_DIRECTION')
    ends={e['id']:e for e in actor.get('possible_ends',[])}
    refs=[q.get('possible_end_ref') for q in candidates if q.get('kind')=='TAKE_UP_POSSIBLE_END']
    if trial:refs.append(trial.get('possible_end_ref'))
    for ref in refs:
        b=(ends.get(ref) or {}).get('incidental_object_end_basis') or {}
        if b.get('relation_kind')==RELIEF_KIND and not world_relief_direction_standing(world,actor,b):
            raise ValueError('RELIEF_DIRECTION_WORLD_ANCESTRY_SEVERED')


def direction_basis_available(owner,b,location):
    if not is_direction_basis(b):return True
    refs=_view(owner).get('qualified_relief_direction_refs')
    if b['relation_kind']==RELIEF_KIND and refs is not None and b['id'] not in refs:return False
    return b['location']==location and _standing(owner,b)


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
        return not (end and is_direction_basis(b))
    if not end:return False
    b=end.get('incidental_object_end_basis') or {}
    if b.get('id')!=t['historical_direction_basis_ref'] or not direction_basis_available(a,b,location) or project.get('means')!=['REPAIR'] or project.get('material_object_ref')!=b['world_material_object_ref']:return False
    tr=_one([r for r in end['trial_history'] if r['id']==t['source_trial_ref']])
    if not tr or _trial_occurrence(a,end,tr)!=t['prior_trial_occurrence']:return False
    o=t['later_repair_occurrence'];actual=_occurrence(a,o['event_ref'],o['experience_ref'],'REPAIR',b['world_material_object_ref'],o['sign_ref'])
    return bool(actual==o and o['clock']>t['prior_trial_occurrence']['clock'] and o['location']==location
        and _one([r for r in end.get('subsequent_takeup',[]) if r['project_ref']==project['id'] and r['event']==o['event_ref'] and r['takeup_evidence'].get('incidental_takeup_basis')==t]))
