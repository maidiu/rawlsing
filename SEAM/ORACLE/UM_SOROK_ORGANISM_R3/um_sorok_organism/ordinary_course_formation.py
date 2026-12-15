"""A bounded ordinary-course to focal-activity bridge, not another psyche.
The existing developmental owner may notice a possible end, or decline.
No compressed event is made into an experience; neither dose nor a focal act
establishes pleasure, preference, mastery or a durable motive.
"""
from .types import copy,digest,stable_id,GRADE
from .mediated_efficacy import settled_aggregate_practice_witness

OPERATIONS=('PRACTICE','SING')
FORMED_SOURCE='ACTUALLY_EXERCISED_HISTORICAL_FORM'

def _get(owner,key,default=None):
    return owner.get(key,default) if isinstance(owner,dict) else getattr(owner,key,default)

def _aid(owner):
    return _get(owner,'id') if isinstance(owner,dict) else _get(owner,'actor')

def _practice_source_from_witness(receipt,witness):
    """Project the incumbent wire from one already qualified exact receipt."""
    return {'period_ref':witness['period_ref'],'course_ref':witness.get('actor_lived_course_ref'),
            'practice_ref':receipt['id'],'practice_digest':digest(receipt),
            'supported_practice_ref':witness['dose_ref'],'location':receipt['location'],
            'operation':receipt['operation'],'end_clock':receipt['end_clock'],
            'not_daily_occurrence_or_motive':True}


def supported_own_practice_sources(world,actor,period_ref,operation):
    if operation not in OPERATIONS:return []
    periods=[p for p in world.get('historical_periods',[]) if p.get('id')==period_ref]
    if len(periods)!=1:return []
    refs=set(periods[0].get('qualified_aggregate_practice_refs',[]))
    out=[]
    for receipt in actor.get('practice_exposures',[]):
        if receipt.get('operation')!=operation or receipt.get('id') not in refs:continue
        witness=settled_aggregate_practice_witness(world,actor,receipt['id'])
        if not witness or witness['period_ref']!=period_ref:continue
        out.append(_practice_source_from_witness(receipt,witness))
    return sorted(out,key=lambda q:q['practice_ref'])

def supported_own_cultural_sources(world,actor,operation):
    """Personally lived performances, not advertised or inferred attendance."""
    from .ordinary_occasions import charters,personally_lived_drop_in_participation,DROP_IN_POLICIES
    if operation not in OPERATIONS:return []
    out=[]
    for p in charters(world).values():
        if p['policy'] not in DROP_IN_POLICIES or p['activity']!=operation:continue
        for q in personally_lived_drop_in_participation(world,actor,p['id']):
            out.append({'source_kind':'PERSONALLY_LIVED_DROP_IN',
                'lived_occasion_ref':q['id'],'program_ref':p['id'],
                'participation_ref':q['participation_ref'],'participation_digest':q['participation_digest'],
                'episode_ref':q['episode_ref'],'episode_digest':q['episode_digest'],
                'event_ref':q['event_ref'],'experience_ref':q['experience_ref'],
                'perceived_cue_ref':q['perceived_cue_ref'],
                'location':q['site'],'operation':operation,'end_clock':q['clock'],
                'not_preexisting_motive_or_shared_affiliation':True})
    return sorted(out,key=lambda q:(q['end_clock'],q['lived_occasion_ref']))


def _formed_source(owner,use,occurrence):
    """One exact elected acquired-form exercise, also settled in the world."""
    return {'source_kind':FORMED_SOURCE,'source_form_ref':use['source_form_ref'],
            'exercise_use':copy(use),'world_occurrence':copy(occurrence),
            'operation':use['operation'],'location':use['location'],
            'end_clock':occurrence['occurrence_clock'],
            'not_preexisting_end_or_transferred_means':True}


def supported_own_formed_sources(world,actor,operation,location,before_clock):
    from .historical_formation import (historical_form_standing_reader,
        project_free_formation_source_rows,qualified_exercised_occurrence)
    if operation not in OPERATIONS:return []
    stands=historical_form_standing_reader(actor);out=[]
    for f in actor.get('forms',{}).values():
        if operation not in (f.get('historical_formation') or {}).get('qualified_operations',[]) or not stands(f):continue
        for use in project_free_formation_source_rows(actor,f,location,before_clock):
            if use['operation']!=operation:continue
            occurrence=qualified_exercised_occurrence(world,actor,use)
            if occurrence:
                out.append(_formed_source(actor,use,occurrence));break
    return sorted(out,key=lambda q:(q['end_clock'],q['exercise_use']['id']),reverse=True)


def _formed_source_standing(owner,source,origin_clock):
    from .historical_formation import historical_form_standing,project_free_formation_source_rows
    use=source.get('exercise_use');occ=source.get('world_occurrence')
    if not isinstance(use,dict) or not isinstance(occ,dict):return False
    f=_get(owner,'forms',{}).get(source.get('source_form_ref'))
    if (not f or use.get('source_form_ref')!=f.get('id') or use.get('as_of_clock')!=origin_clock
            or use.get('use_kind')!='EXPLICIT_PROJECT_FREE_FORM_EXERCISE'
            or use.get('operation')!=source.get('operation') or use.get('location')!=source.get('location')
            or not historical_form_standing(owner,f)):return False
    if use not in project_free_formation_source_rows(owner,f,source['location'],origin_clock,[use.get('episode_ref')]):return False
    if (occ.get('id')!=stable_id('exercised_formation_occurrence',{k:v for k,v in occ.items() if k!='id'})
            or occ.get('actor')!=_aid(owner) or occ.get('use_ref')!=use.get('id')
            or occ.get('operation')!=use.get('operation') or occ.get('own_sign_ref') not in use.get('received_sign_refs',[])
            or occ.get('not_settled_domain_effect_or_permission') is not True):return False
    prior=_course_occurrence(owner,use['episode_ref'],use['operation'])
    return bool(prior and prior['clock']==occ.get('occurrence_clock') and prior['location']==source['location']
        and prior['sign_ref']==occ['own_sign_ref'] and source==_formed_source(owner,use,occ))


def _own_focal(actor,experience,event_ref):
    aid=actor['id'];op=experience.get('own_action')
    sel=experience.get('own_practical_selection') or {};request=sel.get('world_request') or {}
    if (op not in OPERATIONS or experience.get('actor')!=aid or experience.get('status')!='PERFORMED'
            or experience.get('participated') is not True or experience.get('reciprocated_partner') is not None
            or sel.get('actor')!=aid or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
            or sel.get('selected_project_refs')!=[] or sel.get('possible_end_trial') is not None
            or type(sel.get('option_id')) is not str or request.get('operation')!=op
            or request.get('addressed_party_ref') is not None or request.get('material_object_ref') is not None):
        return None
    rows=[e for e in actor.get('lived_genesis_episodes',[]) if e.get('event_ref')==event_ref
        and e.get('experience_ref')==experience.get('ref') and e.get('actor')==aid
        and e.get('actor_felt_attempt')==op and e.get('clock')==experience.get('clock')
        and e.get('location')==experience.get('location') and not e.get('unfinished_own_activity')
        and e.get('selected_practical_option_ref')==sel['option_id']]
    if len(rows)!=1:return None
    episode=rows[0]
    cues=[q for q in experience.get('perceived_cues',[]) if q.get('kind')=='performed_'+op.lower()
        and q.get('source_actor')==aid and q.get('id') in episode.get('received_sign_refs',[])]
    if len(cues)!=1:return None
    return episode,cues[0]

def cross_setting_course_relation(source,arrival,location,clock):
    """Three actual chronological ingredients, not a transfer of skill.

    Called only with independently qualified source and arrival rows.
    The earlier practice and the later focal action remain distinct.
    """
    return bool(isinstance(arrival,dict) and source.get('source_kind')=='PERSONALLY_LIVED_DROP_IN'
        and type(clock) is int and type(source.get('end_clock')) is int and type(arrival.get('clock')) is int
        and isinstance(source.get('location'),str) and source['location']!=location
        and arrival.get('location')==location and source['end_clock']<arrival['clock']<clock)


def _participated_vocal_response_receipt(owner,path,sign):
    """An actual addressed act and its personally received independent reply.

    Separate from passive received-event memory: own performance is not
    the Other's performance, and participation does not establish a motive.
    """
    aid=_aid(owner);event=path.get('event');ex=path.get('experience_ref')
    other=sign.get('source_actor');ref=sign.get('ref');op=path.get('own_action')
    responder=(op,sign.get('kind')) in (('SPEAK','performed_signal'),('SING','performed_sing')) and 'joint_activity_performed' in sign.get('tags',[])
    if (not responder and (op,sign.get('kind')) not in (('SIGNAL','performed_speak'),('SING','performed_sing'))
            or not all(isinstance(x,str) and x for x in (aid,event,ex,other,ref)) or other==aid
            or (not responder and 'independent_coactor_contribution' not in sign.get('tags',[]))
            or (not responder and path.get('purpose_status')!='ACTOR_POLICY_NO_ATTESTED_PROJECT_PURPOSE')
            or (responder and path.get('purpose_status') not in ('ACTOR_POLICY_NO_ATTESTED_PROJECT_PURPOSE','ACTOR_POLICY_SELECTED_PROJECT_COURSE'))
            or not isinstance(path.get('selected_project_refs'),list)
            or (not responder and path['selected_project_refs']!=[]) or not path.get('practical_option_ref')
            or ref not in path.get('received_cue_refs',[])):return None
    paths=[q for q in _get(owner,'evidence_paths',[]) if q.get('event')==event]
    if len(paths)!=1 or paths[0]!=path:return None
    signs=[q for q in path.get('lived_affect_signs_analytic_only',[]) if q.get('ref')==ref]
    if signs!=[sign]:return None
    eps=[q for q in _get(owner,'lived_genesis_episodes',[]) if q.get('event_ref')==event]
    ps=[q for q in _get(owner,'participation_history',[]) if q.get('event_ref')==event]
    if len(eps)!=1 or len(ps)!=1:return None
    ep,part=eps[0],ps[0];clock=ep.get('clock');site=ep.get('location')
    if (type(clock) is not int or not isinstance(site,str)
            or ep.get('id')!=stable_id('personally_lived_genesis_episode',{'actor':aid,'event':event,'experience':ex})
            or ep.get('actor')!=aid or ep.get('experience_ref')!=ex or ep.get('actor_felt_attempt')!=op
            or ep.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            or ep.get('unfinished_own_activity') or ep.get('selected_project_refs')!=path['selected_project_refs']
            or ep.get('selected_practical_option_ref')!=path['practical_option_ref']
            or (not responder and ep.get('selected_addressed_party_ref')!=other)
            or (responder and ep.get('selected_addressed_party_ref') not in (None,other))
            or ref not in ep.get('received_sign_refs',[])
            or {'cue_ref':ref,'kind':sign['kind'],'source_actor':other} not in ep.get('personally_perceived_sign_sources',[])
            or part.get('id')!=stable_id('participation',{'actor':aid,'event':event,'experience':ex,'operation':op})
            or part.get('actor')!=aid or part.get('experience_ref')!=ex or part.get('experienced_clock')!=clock
            or part.get('own_attempted_operation')!=op or part.get('own_status')!='PERFORMED'
            or part.get('own_selected_addressed_party_ref')!=ep.get('selected_addressed_party_ref')
            or part.get('reciprocated_partner_actor_visible')!=other or part.get('joint_participation_perceived') is not True
            or ref not in part.get('received_cue_refs',[])):return None
    own={'own_operation':op,'own_episode_ref':ep['id'],'own_episode_digest':digest(ep),
        'own_participation_ref':part['id'],'own_participation_digest':digest(part),
        'selected_addressed_party_ref':ep.get('selected_addressed_party_ref'),'not_assured_future_response':True}
    field='participated_vocal_response'
    if responder:
        # The primary sign is not enough: retain the responder's own
        # actually received contribution sign and exact selected episode.
        actual=[q for q in path.get('lived_affect_signs_analytic_only',[]) if q.get('source_actor')==aid
            and q.get('kind')=='performed_'+op.lower() and 'independent_coactor_contribution' in q.get('tags',[])]
        if len(actual)!=1:return None
        ar=actual[0].get('ref')
        if (not isinstance(ar,str) or ar not in path.get('received_cue_refs',[])
                or ar not in ep.get('received_sign_refs',[]) or ar not in part.get('received_cue_refs',[])
                or {'cue_ref':ar,'kind':actual[0]['kind'],'source_actor':aid} not in ep.get('personally_perceived_sign_sources',[])):return None
        own.update(own_response_sign_ref=ar,own_selected_project_refs=copy(path['selected_project_refs']))
        field='participated_vocal_initiation'
    return {'actor':aid,'event_ref':event,'experience_ref':ex,'clock':clock,'location':site,
            'sign_ref':ref,'source_actor':other,'sign_kind':sign['kind'],'path_digest':digest(path),
            field:own,'remembered_meaning_not_other_intention_or_world_truth':True}


def _other_activity_receipt(owner,path,sign,*,qualify_material_act=False):
    """Personally received performance, never the Other's private history."""
    from .reflective_regulation import _received_event_memory_witness
    from .modality_history import FIELD,qualified_modalities
    aid=_aid(owner);ref=sign.get('ref');kind=sign.get('kind')
    if not isinstance(kind,str) or not kind.startswith('performed_'):return None
    witness=_received_event_memory_witness(owner,aid,{'origin':[path.get('event')],
        'experience':path.get('experience_ref')},ref)
    if not witness:witness=_participated_vocal_response_receipt(owner,path,sign)
    if not witness:return None
    modes=qualified_modalities(aid,path)
    modality=[m for r,m in path.get(FIELD,{}).get('received_sign_modalities',[]) if r==ref and m in modes]
    if len(modality)!=1 or modality[0] not in ('visual','auditory','tactile'):return None
    if any(k in witness for k in ('participated_vocal_response','participated_vocal_initiation')) and modality[0]!='auditory':return None
    row={'receipt':witness,'modality':modality[0],'modality_receipt_ref':path[FIELD]['id'],
         'not_other_intention_or_own_performance':True}
    from .material_objects import ORDINARY_OBJECT_ACTIONS
    material_act=qualify_material_act and kind[10:].upper() in ORDINARY_OBJECT_ACTIONS
    if kind=='performed_make_object' or material_act:
        matches=[q for q in _get(owner,'object_encounters',[]) if q.get('actor')==aid
            and q.get('event_ref')==witness['event_ref'] and q.get('experience_ref')==witness['experience_ref']
            and q.get('perceived_cue_ref')==ref and q.get('source_kind')==kind
            and q.get('personally_attempted_operation') is None and isinstance(q.get('material_object_ref'),str)
            and q.get('id')==stable_id('object_experience',{'actor':aid,'event':witness['event_ref'],
                'cue':ref,'object':q['material_object_ref']})]
        if len(matches)!=1:return None
        encounter=matches[0];row.update(received_object_ref=encounter['material_object_ref'],object_receipt_digest=digest(encounter))
        if material_act:
            from .material_investments import _material_variation_course
            choices=[q for q in _material_variation_course(owner,encounter['material_object_ref'],limit=None)
                if q['encounter_ref']==encounter['id'] and q['own_attempt_as_felt'] is None]
            if len(choices)!=1 or modality[0]!='visual':return None
            v=choices[0]['received_material_variation']
            if v.get('source_actor_as_received')!=witness['source_actor']:return None
            row['received_ordinary_act']=copy(v)
    return row


def _qualified_vocal_joint(world,e,principal,other,clock,site,response_ref):
    """One actual settlement for both personal sides; no mutual motive."""
    if (not isinstance(principal,str) or not isinstance(other,str) or principal==other
            or e.get('actor')!=principal or e.get('target')!=other or e.get('coactor')!=other
            or e.get('clock')!=clock or e.get('status')!='PERFORMED' or e.get('outcome')!='JOINT_ACTIVITY_PERFORMED'
            or (e.get('action'),e.get('coactor_action')) not in (('SIGNAL','SPEAK'),('SING','SING'),('MAKE_SPACE','SING'))
            or e.get('coactor_contribution_cue_refs')!=[response_ref]):return None
    # The relation owner retains pre-settlement clock; signs settle at +1.
    ids=sorted((principal,other));field=world.get('relations',{}).get('rel:'+':'.join(ids),{})
    if field.get('participants')!=ids:return None
    rows=[q for q in field.get('history',[]) if q.get('clock')==clock-1]
    if len(rows)!=1:return None
    joint=rows[0]
    if (joint.get('activity')!=e['action'] or joint.get('contributions')!=[
            {'actor':principal,'act':e['action']},{'actor':other,'act':e['coactor_action']}]
            or joint.get('material_effects')!=[]):return None
    primary=[q for q in world.get('cues',[]) if q.get('id')==e.get('primary_occurrence_cue_ref')]
    response=[q for q in world.get('cues',[]) if q.get('id')==response_ref]
    if (len(primary)!=1 or any(primary[0].get(k)!=v for k,v in {'source_actor':principal,'clock':clock,
            'kind':'performed_'+e['action'].lower(),'location':site}.items())
            or len(response)!=1 or any(response[0].get(k)!=v for k,v in {'source_actor':other,'clock':clock,
            'kind':'performed_'+e['coactor_action'].lower(),'location':site,'modality':'auditory'}.items())
            or 'independent_coactor_contribution' not in response[0].get('tags',[])):return None
    return joint


def _other_activity_world_witness(world,received):
    """Join the personal receipt to its exact independent world occurrence."""
    r=received['receipt'];op=r['sign_kind'][10:].upper();ref=r['sign_ref']
    ev=[e for e in world.get('public_history',[]) if e.get('primary_occurrence_cue_ref')==ref]
    cues=[c for c in world.get('cues',[]) if c.get('id')==ref]
    if len(cues)!=1 or len(ev)>1:return None
    c=cues[0];joint=None
    if ev:
        if 'participated_vocal_response' in r:return None
        e=ev[0]
        if any(e.get(k)!=v for k,v in {'actor':r['source_actor'],'clock':r['clock'],'action':op,'status':'PERFORMED'}.items()):return None
        initiation=r.get('participated_vocal_initiation')
        if initiation is not None:
            if (initiation.get('own_operation')!=e.get('coactor_action') or r['actor']!=e.get('coactor')
                    or received['modality']!='auditory'):return None
            joint=_qualified_vocal_joint(world,e,r['source_actor'],r['actor'],r['clock'],r['location'],initiation.get('own_response_sign_ref'))
            if joint is None:return None
    else:
        # Independently settled responsive vocal contribution, not a second
        # principal event or a presumed reply from mere co-presence.
        if 'participated_vocal_initiation' in r or op not in ('SING','SPEAK') or received['modality']!='auditory':return None
        linked=[e for e in world.get('public_history',[]) if ref in e.get('coactor_contribution_cue_refs',[])]
        if len(linked)!=1:return None
        e=linked[0];principal=e.get('actor');other=r['source_actor']
        participation=r.get('participated_vocal_response')
        if (not isinstance(principal,str) or principal==other or r['actor']==other
                or (participation is None and r['actor']==principal)
                or (participation is not None and (r['actor']!=principal or participation.get('own_operation')!=e.get('action')
                    or participation.get('selected_addressed_party_ref')!=other))
                or e.get('target')!=other or e.get('coactor')!=other or e.get('coactor_action')!=op
                or e.get('clock')!=r['clock'] or e.get('status')!='PERFORMED'
                or e.get('outcome')!='JOINT_ACTIVITY_PERFORMED'
                or (e.get('action'),op) not in (('SIGNAL','SPEAK'),('SING','SING'),('MAKE_SPACE','SING'))
                or e.get('coactor_contribution_cue_refs')!=[ref]
                or 'independent_coactor_contribution' not in c.get('tags',[])):return None
        joint=_qualified_vocal_joint(world,e,principal,other,r['clock'],r['location'],ref)
        if joint is None:return None
    if any(c.get(k)!=v for k,v in {'source_actor':r['source_actor'],'clock':r['clock'],
        'kind':r['sign_kind'],'location':r['location'],'modality':received['modality']}.items()) or c.get('private_to') not in (None,r['actor']):return None
    out={'occurrence_digest':digest(e),'not_present_availability_or_ownership':True}
    if joint is not None:out['independent_vocal_contribution_digest']=digest(joint)
    if op=='MAKE_OBJECT':
        obj=received.get('received_object_ref')
        if not obj or e.get('worked_material_object_ref')!=obj or c.get('material_object_ref')!=obj:return None
        claims=[q for q in world.get('material_claims',[]) if q.get('kind')=='OBJECT_PRODUCED'
            and q.get('object_ref')==obj and q.get('worker')==r['source_actor'] and q.get('clock')==r['clock']]
        if len(claims)!=1 or claims[0].get('material_used')!=2:return None
        out['material_production_digest']=digest(claims[0])
    variation=received.get('received_ordinary_act')
    if variation is not None:
        from .material_objects import ORDINARY_OBJECT_ACTIONS,ordinary_object_state,ordinary_glance_features
        obj=world.get('material_objects',{}).get(received.get('received_object_ref'))
        if (op not in ORDINARY_OBJECT_ACTIONS or not isinstance(variation,dict) or not isinstance(obj,dict)
                or variation.get('source_actor_as_received')!=r['source_actor'] or variation.get('modality')!='visual'
                or variation.get('not_own_act_or_other_motive_inferred') is not True
                or c.get('material_object_ref')!=obj.get('id') or e.get('object_ref')!=obj.get('id')
                or c.get('ordinary_object_act_ref')!=variation.get('act_ref') or e.get('ordinary_object_act_ref')!=variation.get('act_ref')):return None
        try:
            if ordinary_object_state(world,obj) is None:return None
            rows=[q for q in obj.get('ordinary_handling_history',[]) if q.get('id')==variation['act_ref']]
            if len(rows)!=1:return None
            act=rows[0]
            if (act['participant_kind']!='ACTOR' or act['participant']!=r['source_actor'] or act['clock']!=r['clock']
                    or act['operation']!=op or act['after']['location']!=r['location']
                    or c.get('material_surface_features')!=variation.get('surface')
                    or ordinary_glance_features(obj['ordinary_handling']['faces'][act['after']['face']])!=variation.get('surface')):return None
        except (ValueError,KeyError,TypeError,IndexError):return None
        out['ordinary_object_act_digest']=digest(act)
    return out


def _intervening_other_rows(world,actor,source,location,clock):
    """A bounded optional conjunction, not automatic assimilation of Others."""
    rows=[]
    for path in reversed(actor.get('evidence_paths',[])):
        r=path.get('received_event_source_analytic_only') or {}
        if r:
            if type(r.get('clock')) is not int or not source['end_clock']<r['clock']<clock or r.get('location')!=location:continue
            signs=r.get('signs',[])
        elif path.get('own_action') in ('SIGNAL','SING','SPEAK'):
            signs=[q for q in path.get('lived_affect_signs_analytic_only',[]) if set(q.get('tags',[]))&{'independent_coactor_contribution','joint_activity_performed'}]
        else:continue
        for sign in signs:
            receipt=_other_activity_receipt(actor,path,sign,qualify_material_act=True)
            if receipt and source['end_clock']<receipt['receipt']['clock']<clock and receipt['receipt']['location']==location:
                world_basis=_other_activity_world_witness(world,receipt)
                if world_basis:rows.append({'personal_receipt':receipt,'objective_witness_analytic_only':world_basis})
            if len(rows)>=2:return rows
    return rows


def _intervening_other_standing(owner,basis):
    if 'intervening_other_activity' not in basis:return True
    x=basis['intervening_other_activity'];received=x.get('personal_receipt') if isinstance(x,dict) else None
    if not isinstance(received,dict) or not isinstance(x.get('objective_witness_analytic_only'),dict):return False
    r=received.get('receipt')
    if (not isinstance(r,dict) or type(r.get('clock')) is not int or r.get('location')!=basis.get('location')
            or not basis['source']['end_clock']<r['clock']<basis['origin_clock']):return False
    paths=[p for p in _get(owner,'evidence_paths',[]) if p.get('event')==r.get('event_ref') and p.get('experience_ref')==r.get('experience_ref')]
    if len(paths)!=1:return False
    signs=[q for q in paths[0].get('lived_affect_signs_analytic_only',[]) if q.get('ref')==r.get('sign_ref')]
    # Earlier generic receipts keep their original identity; new material-act
    # receipts may not silently degrade to a generic performed sign.
    return len(signs)==1 and _other_activity_receipt(owner,paths[0],signs[0],qualify_material_act='received_ordinary_act' in received)==received


def intervening_other_world_standing(world,basis):
    if 'intervening_other_activity' not in basis:return True
    x=basis['intervening_other_activity']
    return _other_activity_world_witness(world,x['personal_receipt'])==x['objective_witness_analytic_only']


def possible_ordinary_course_end_bases(world,actor,experience,event_ref):
    focal=_own_focal(actor,experience,event_ref)
    if focal is None:return []
    episode,cue=focal;clock=episode['clock'];op=episode['actor_felt_attempt']
    if clock!=world['clock'] or world['positions'].get(actor['id'])!=episode['location']:return []
    # Both an actual aggregate dose and an individually lived cultural
    # performance may qualify an optional later end. Neither is privileged
    # as more real to the psyche. Most recent eligible sources first.
    sources=supported_own_cultural_sources(world,actor,op)
    for period in reversed(world.get('historical_periods',[])[-32:]):
        if period['end']<clock:sources.extend(supported_own_practice_sources(world,actor,period['id'],op))
    from .practical_inquiry import personally_lived_public_destination_arrivals
    loc=episode['location']
    arrivals=personally_lived_public_destination_arrivals(world,actor,loc,before_clock=clock) if any(
        q.get('source_kind')=='PERSONALLY_LIVED_DROP_IN' and q['location']!=loc and q['end_clock']<clock for q in sources) else []
    eligible=[]
    for q in sources:
        if q['end_clock']>=clock:continue
        if q['location']==loc:eligible.append((q,None));continue
        arrival=next((a for a in reversed(arrivals) if cross_setting_course_relation(q,a,loc,clock)),None)
        if arrival is not None:eligible.append((q,arrival))
    eligible.sort(key=lambda pair:(pair[0]['end_clock'],digest(pair[0])),reverse=True)
    # Existing ordinary-course sources keep their offer budget. A prior
    # acquired organization can furnish another actual historical route.
    eligible=eligible[:8]
    if len(eligible)<8:
        eligible.extend((q,None) for q in supported_own_formed_sources(world,actor,op,loc,clock)[:8-len(eligible)])
    out=[];joint=[]
    for source,arrival in eligible:
        body={'actor':actor['id'],'source':source,'origin_event':event_ref,
            'origin_experience_ref':experience['ref'],'origin_clock':clock,
            'focal_episode_ref':episode['id'],'focal_episode_digest':digest(episode),
            'perceived_cue_ref':cue['id'],'operation':op,'location':episode['location'],
            'no_automatic_pleasure_preference_or_motive':True,'grade':GRADE}
        if arrival is not None:body['cross_setting_arrival']=copy(arrival)
        body['id']=stable_id('ordinary_course_possible_end_basis',body)
        out.append(body)
        for other in _intervening_other_rows(world,actor,source,loc,clock):
            if len(joint)>=4:break
            q={**body,'intervening_other_activity':other};q.pop('id')
            q['id']=stable_id('ordinary_course_possible_end_basis',q);joint.append(q)
    return out+joint

def ordinary_course_end_standing(owner,basis):
    """Recheck own retained practice and focal witnesses, without a second store."""
    if (type(basis) is not dict or basis.get('actor')!=_aid(owner) or basis.get('operation') not in OPERATIONS
            or basis.get('id')!=stable_id('ordinary_course_possible_end_basis',{k:v for k,v in basis.items() if k!='id'})):
        return False
    source=basis.get('source',{})
    if (source.get('operation')!=basis['operation']
            or type(source.get('end_clock')) is not int or type(basis.get('origin_clock')) is not int
            or source['end_clock']>=basis['origin_clock']):return False
    arrival=basis.get('cross_setting_arrival')
    if source.get('location')!=basis.get('location'):
        from .practical_inquiry import public_destination_arrival_standing
        if not cross_setting_course_relation(source,arrival,basis.get('location'),basis['origin_clock']):return False
        if not public_destination_arrival_standing(owner,arrival):return False
    elif arrival is not None:return False
    episodes=[q for q in _get(owner,'lived_genesis_episodes',[]) if q.get('id')==basis.get('focal_episode_ref')]
    if len(episodes)!=1:return False
    e=episodes[0];aid=_aid(owner)
    if source.get('source_kind')=='PERSONALLY_LIVED_DROP_IN':
        prior=[q for q in _get(owner,'lived_genesis_episodes',[]) if q.get('id')==source.get('episode_ref')]
        participation=[q for q in _get(owner,'participation_history',[]) if q.get('id')==source.get('participation_ref')]
        if len(prior)!=1 or len(participation)!=1:return False
        q=prior[0];p=participation[0]
        if not (digest(q)==source.get('episode_digest') and digest(p)==source.get('participation_digest')
            and q.get('actor')==p.get('actor')==aid
            and q.get('event_ref')==p.get('event_ref')==source.get('event_ref')
            and q.get('experience_ref')==p.get('experience_ref')==source.get('experience_ref')
            and q.get('clock')==p.get('experienced_clock')==source['end_clock']
            and q.get('location')==source['location']
            and q.get('actor_felt_attempt')==p.get('own_attempted_operation')==source['operation']
            and p.get('own_status')=='PERFORMED' and q.get('unfinished_own_activity') is False
            and source.get('perceived_cue_ref') in q.get('received_sign_refs',[])
            and source.get('perceived_cue_ref') in p.get('received_cue_refs',[])):return False
    elif source.get('source_kind')==FORMED_SOURCE:
        if not _formed_source_standing(owner,source,basis['origin_clock']):return False
    elif source.get('source_kind') is None:
        practices=[q for q in _get(owner,'practice_exposures',[]) if q.get('id')==source.get('practice_ref')]
        if len(practices)!=1:return False
        q=practices[0]
        if not (q.get('actor')==aid and digest(q)==source.get('practice_digest')
            and q.get('supported_period_practice_ref')==source.get('supported_practice_ref')
            and q.get('operation')==basis['operation'] and q.get('location')==basis.get('location')
            and q.get('end_clock')==source['end_clock']):return False
    else:return False
    return (_intervening_other_standing(owner,basis) and e.get('actor')==aid
        and digest(e)==basis.get('focal_episode_digest')
        and e.get('event_ref')==basis.get('origin_event') and e.get('experience_ref')==basis.get('origin_experience_ref')
        and e.get('clock')==basis['origin_clock'] and e.get('location')==basis.get('location')
        and e.get('actor_felt_attempt')==basis['operation'] and not e.get('unfinished_own_activity')
        and basis.get('perceived_cue_ref') in e.get('received_sign_refs',[])
        and (_course_occurrence(owner,e['id'],basis['operation']) or {}).get('sign_ref')==basis['perceived_cue_ref'])

def ordinary_course_end_matches(owner,end):
    """The admitted end must still bind the very same source and means."""
    basis=end.get('ordinary_course_end_basis')
    return (ordinary_course_end_standing(owner,basis)
        and end.get('origin_event')==basis['origin_event']
        and end.get('experience_ref')==basis['origin_experience_ref']
        and end.get('actor_perceived_cue_ref')==basis['perceived_cue_ref']
        and end.get('origin_clock')==basis['origin_clock']
        and end.get('possible_means')==[basis['operation']]
        and end.get('origin_material_object_ref') is None
        and end.get('origin_ambient_feature_ref') is None
        and end.get('incidental_object_end_basis') is None)


def ordinary_course_world_standing(world,actor,basis):
    if not ordinary_course_end_standing(actor,basis):return False
    source=basis['source']
    try:
        if not intervening_other_world_standing(world,basis):return False
        if source.get('source_kind')=='PERSONALLY_LIVED_DROP_IN':
            if source not in supported_own_cultural_sources(world,actor,basis['operation']):return False
            arrival=basis.get('cross_setting_arrival')
            if arrival is None:return True
            from .practical_inquiry import personally_lived_public_destination_arrivals
            return arrival in personally_lived_public_destination_arrivals(world,actor,basis['location'],
                after_clock=source['end_clock'],before_clock=basis['origin_clock'])
        if source.get('source_kind')==FORMED_SOURCE:
            from .historical_formation import qualified_exercised_occurrence
            return qualified_exercised_occurrence(world,actor,source['exercise_use'])==source['world_occurrence']
        rows=[q for q in actor.get('practice_exposures',[]) if q.get('id')==source.get('practice_ref')]
        if len(rows)!=1:return False
        witness=settled_aggregate_practice_witness(world,actor,source['practice_ref'])
        return bool(witness and _practice_source_from_witness(rows[0],witness)==source)
    except (KeyError,ValueError,TypeError):
        return False

def projected_ordinary_course_ends(world,actor):
    """Annotate only the disposable read model. Never rewrite raw history."""
    ends=copy(actor.get('possible_ends',[]))
    for end in ends:
        basis=end.get('ordinary_course_end_basis')
        if basis is not None:
            end['ordinary_course_source_unavailable']=not (ordinary_course_end_matches(actor,end) and ordinary_course_world_standing(world,actor,basis))
    return ends


def _course_occurrence(owner,ref,operation,trial_ref=None):
    """Exact own performed, unaddressed and nonproject historical exercise."""
    from .historical_symbolic_means import performed_episode
    aid=_aid(owner);rows=[e for e in _get(owner,'lived_genesis_episodes',[]) if e.get('id')==ref]
    if len(rows)!=1:return None
    e=rows[0];event=e.get('event_ref');exp=e.get('experience_ref')
    if (operation not in OPERATIONS or e.get('actor')!=aid or type(e.get('clock')) is not int
            or e.get('id')!=stable_id('personally_lived_genesis_episode',{'actor':aid,'event':event,'experience':exp})
            or e.get('actor_felt_attempt')!=operation or e.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            or e.get('selected_project_refs')!=[] or e.get('selected_addressed_party_ref') is not None
            or e.get('selected_possible_end_trial_ref')!=trial_ref or not isinstance(e.get('selected_practical_option_ref'),str)):return None
    a={'id':aid,'participation_history':_get(owner,'participation_history',[]),'evidence_paths':_get(owner,'evidence_paths',[])}
    if not performed_episode(a,e):return None
    parts=[p for p in a['participation_history'] if p.get('actor')==aid and p.get('event_ref')==event and p.get('experience_ref')==exp]
    paths=[p for p in a['evidence_paths'] if p.get('event')==event and p.get('experience_ref')==exp]
    if len(parts)!=1 or len(paths)!=1 or parts[0].get('joint_participation_perceived') is not False:return None
    p=paths[0]
    if (p.get('selected_project_refs')!=[] or p.get('practical_option_ref')!=e['selected_practical_option_ref']
            or p.get('provisional_end_trial_ref_analytic_only')!=trial_ref):return None
    signs=[s['cue_ref'] for s in e.get('personally_perceived_sign_sources',[]) if s.get('source_actor')==aid
           and s.get('kind')=='performed_'+operation.lower() and s.get('cue_ref') in e.get('received_sign_refs',[])
           and s.get('cue_ref') in p.get('received_cue_refs',[]) and any(c.get('ref')==s['cue_ref']
               and c.get('kind')==s['kind'] and c.get('source_actor')==aid for c in p.get('lived_affect_signs_analytic_only',[]))]
    if len(signs)!=1:return None
    return {'episode_ref':e['id'],'episode_digest':digest(e),'event_ref':event,'experience_ref':exp,'clock':e['clock'],
            'location':e['location'],'sign_ref':signs[0],'option_ref':e['selected_practical_option_ref'],'trial_ref':trial_ref}


def _course_trial_occurrence(owner,end,t):
    b=end['ordinary_course_end_basis'];aid=_aid(owner);ref=t.get('original_situated_trial_ref')
    if (t.get('id')!=stable_id('lived_end_trial',{'actor':aid,'possible_end':end['id'],'event':t.get('event_ref'),'option':ref})
            or t.get('eliciting_possible_end_ref')!=end['id'] or t.get('original_end_origin_event')!=end['origin_event']
            or t.get('ordinary_course_basis_ref')!=b['id'] or t.get('operation')!=b['operation']
            or t.get('actor_experienced_status')!='PERFORMED' or t.get('functional_bridge_ref') is not None):return None
    rows=[e for e in _get(owner,'lived_genesis_episodes',[]) if e.get('event_ref')==t.get('event_ref') and e.get('experience_ref')==t.get('experience_ref')]
    if len(rows)!=1:return None
    if sorted(rows[0].get('received_sign_refs',[]))!=t.get('received_sign_refs'):return None
    r=_course_occurrence(owner,rows[0]['id'],b['operation'],ref)
    if (not r or r['location']!=b['location'] or not b['origin_clock']<r['clock']
            or r['sign_ref'] not in t.get('received_sign_refs',[]) or ref!=stable_id('end_trial',{
                'actor':aid,'clock':r['clock']-1,'possible_end':end['id'],'operation':b['operation'],'functional_bridge':None})):return None
    return r


def _ordinary_course_takeup_basis(owner,end,t,later,*,legacy=False):
    if not ordinary_course_end_matches(owner,end):return None
    b=end['ordinary_course_end_basis'];prior=_course_trial_occurrence(owner,end,t)
    if not prior or not prior['clock']<later['clock'] or later['location']!=b['location']:return None
    if legacy:
        data={'actor':_aid(owner),'end_ref':end['id'],'end_basis_digest':digest(b),'trial_ref':t['id'],
              'trial_digest':digest(t),'trial_occurrence':prior,'later_occurrence':later,'operation':b['operation'],
              'not_automatic_motive_or_retroactive_purpose':True}
    else:
        # Exact H150 receipt vocabulary; POD57 local occurrence reader provides
        # the stronger actual settlement, path, sign and ticket requalification.
        data={'actor':_aid(owner),'possible_end_ref':end['id'],'ordinary_course_basis_ref':b['id'],
            'prior_trial_ref':t['id'],'prior_trial_episode_ref':prior['episode_ref'],
            'prior_trial_digest':digest(t),'prior_trial_episode_digest':prior['episode_digest'],
            'later_event_ref':later['event_ref'],'later_experience_ref':later['experience_ref'],
            'later_episode_ref':later['episode_ref'],'later_episode_digest':later['episode_digest'],
            'later_perceived_cue_ref':later['sign_ref'],'operation':b['operation'],'location':b['location'],
            'not_original_purpose_or_automatic_motive':True,'grade':GRADE}
    return {'id':stable_id('ordinary_course_takeup_basis',data),**data}


def qualify_ordinary_course_takeup(actor,experience,event_ref,end):
    """C78 public issuer interface; stronger incumbent POD58/67 ancestry."""
    if end.get('status')!='POSSIBLE_NOT_ACQUIRED_MOTIVE' or not ordinary_course_end_matches(actor,end):return None
    focal=_own_focal(actor,experience,event_ref)
    if not focal:return None
    ep,cue=focal;op=ep['actor_felt_attempt'];later=_course_occurrence(actor,ep['id'],op)
    if not later or later['sign_ref']!=cue['id'] or end['ordinary_course_end_basis']['operation']!=op:return None
    for t in reversed(end.get('trial_history',[])):
        basis=_ordinary_course_takeup_basis(actor,end,t,later)
        if basis:return basis
    return None


def possible_ordinary_course_takeups(world,actor,experience,event_ref):
    # Conserve C78's bounded offer projection; old stored projects requalify
    # against exact standing independently of this prospective limit.
    if experience.get('clock')!=world['clock']:return []
    out=[]
    for end in actor.get('possible_ends',[])[-128:]:
        basis=end.get('ordinary_course_end_basis')
        if basis is None or not ordinary_course_world_standing(world,actor,basis):continue
        q=qualify_ordinary_course_takeup(actor,experience,event_ref,end)
        if q is not None:out.append({'kind':'TAKE_UP_POSSIBLE_END','possible_end_ref':end['id'],
            'ordinary_course_takeup_basis':q,'later_perceived_cue_ref':q['later_perceived_cue_ref'],
            'means':[q['operation']]})
    return out[:8]


def ordinary_course_project_available(owner,project,encounter):
    """Derived local project availability; never delete acquired history."""
    ends=[e for e in _get(owner,'possible_ends',[]) if e.get('id')==project.get('possible_end_ref')]
    evidence=project.get('takeup_evidence') or {};basis=evidence.get('ordinary_course_takeup_basis')
    typed=[e for e in ends if e.get('ordinary_course_end_basis') is not None]
    if basis is None:return not typed
    if len(ends)!=1 or len(typed)!=1:return False
    end=typed[0];b=end['ordinary_course_end_basis'];aid=_aid(owner)
    if (not isinstance(basis,dict) or end.get('ordinary_course_source_unavailable') is not False
            or end.get('status')!='TAKEN_UP_AS_PRACTICAL_PROJECT' or project.get('means')!=[b['operation']]
            or project.get('object')!=end.get('possible_object') or encounter.location!=b['location']):return False
    legacy='later_occurrence' in basis
    later_ref=basis.get('later_occurrence',{}).get('episode_ref') if legacy else basis.get('later_episode_ref')
    later=_course_occurrence(owner,later_ref,b['operation'])
    if (not later or later['clock']>encounter.world_clock or later['event_ref']!=evidence.get('later_event')
            or later['experience_ref']!=evidence.get('later_experience_ref') or later['sign_ref']!=evidence.get('later_received_sign_ref')
            or later['sign_ref'] not in evidence.get('actual_received_sign_refs',[])
            or project.get('id')!=stable_id('emergent_project',{'actor':aid,'candidate':end['id'],'event':later['event_ref']})):return False
    trials=[t for t in end.get('trial_history',[]) if t.get('id')==basis.get('trial_ref' if legacy else 'prior_trial_ref')]
    if len(trials)!=1 or _ordinary_course_takeup_basis(owner,end,trials[0],later,legacy=legacy)!=basis:return False
    receipts=[r for r in end.get('subsequent_takeup',[]) if r.get('project_ref')==project['id'] and r.get('event')==later['event_ref']
              and r.get('experience_ref')==later['experience_ref'] and r.get('takeup_evidence')==evidence]
    return len(receipts)==1



def ordinary_project_local_history_basis(actor,project,location,clock):
    """Exact local typed end, actual trial and later independently selected takeup.

    This is a private ancestry reader, NOT world authority or current
    recruitment. Only the separate world qualification can make its result
    operative. No new persisted state or actor-facing provenance.
    """
    from .types import AccessibleEncounter
    ends=[e for e in actor.get('possible_ends',[]) if e.get('id')==project.get('possible_end_ref')]
    if len(ends)!=1:return None
    end=ends[0];basis=end.get('ordinary_course_end_basis')
    if not basis or not ordinary_course_end_matches(actor,end):return None
    if basis['source'].get('source_kind') not in (None,'PERSONALLY_LIVED_DROP_IN',FORMED_SOURCE):return None
    projected={**actor,'possible_ends':[{**end,'ordinary_course_source_unavailable':False}]}
    if not ordinary_course_project_available(projected,project,AccessibleEncounter(actor['id'],clock,location,[],[],[])):return None
    return basis


def ordinary_project_world_available(world,actor,project,location,clock):
    """One typed particular undertaking, independently requalifying its source."""
    basis=ordinary_project_local_history_basis(actor,project,location,clock)
    return bool(basis and ordinary_course_world_standing(world,actor,basis))


def cultural_ordinary_project_world_available(world,actor,project,location,clock):
    """Conserve the original narrower culture-only reader."""
    basis=ordinary_project_local_history_basis(actor,project,location,clock)
    return bool(basis and basis['source'].get('source_kind')=='PERSONALLY_LIVED_DROP_IN'
                and ordinary_course_world_standing(world,actor,basis))
