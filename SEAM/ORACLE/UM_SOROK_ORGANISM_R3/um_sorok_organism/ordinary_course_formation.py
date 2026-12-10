"""A bounded ordinary-course to focal-activity bridge, not another psyche.
The existing developmental owner may notice a possible end, or decline.
No compressed event is made into an experience; neither dose nor a focal act
establishes pleasure, preference, mastery or a durable motive.
"""
from .types import copy,digest,stable_id,GRADE
from .ordinary_life import actor_local_period_basis

OPERATIONS=('PRACTICE','SING')

def _get(owner,key,default=None):
    return owner.get(key,default) if isinstance(owner,dict) else getattr(owner,key,default)

def _aid(owner):
    return _get(owner,'id') if isinstance(owner,dict) else _get(owner,'actor')

def supported_own_practice_sources(world,actor,period_ref,operation):
    if operation not in OPERATIONS:return []
    local=actor_local_period_basis(world,actor,period_ref)
    if local is None:return []
    p=next(q for q in world['historical_periods'] if q['id']==period_ref)
    refs=set(local['qualified_personal_aggregate_receipt_refs'])
    out=[]
    for receipt in actor.get('practice_exposures',[]):
        if receipt.get('id') not in refs or receipt.get('operation')!=operation:continue
        doses=[d for d in p['supported_practice_doses'] if d.get('actual_practice_exposure_ref')==receipt['id']
            and d.get('id')==receipt.get('supported_period_practice_ref')]
        if len(doses)!=1:continue
        d=doses[0]
        if (d['id']!=stable_id('supported_period_practice',
                {k:v for k,v in d.items() if k not in ('id','actual_practice_exposure_ref')})
                or d['supported_hours']<=0 or receipt.get('modeled_participation_days',0)<=0
                or receipt.get('individual_microevents_not_invented') is not True):continue
        sources=[q for q in p['processes'] if q.get('source_ref')==receipt['source_ref']
            and q.get('actor')==actor['id'] and q.get('operation')==operation]
        if len(sources)!=1 or receipt.get('location')!=sources[0].get('location'):continue
        out.append({'period_ref':period_ref,'course_ref':local['course_ref'],
            'practice_ref':receipt['id'],'practice_digest':digest(receipt),
            'supported_practice_ref':d['id'],'location':receipt['location'],
            'operation':operation,'end_clock':local['end_clock'],
            'not_daily_occurrence_or_motive':True})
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


def _free_activity_standing(owner,source):
    """Exact own unbound activity, not an analyst's public activity history."""
    aid=_aid(owner);op=source.get('operation');loc=source.get('location')
    prior=source.get('prior_receipts')
    if (type(prior) is not list or len(prior)!=2 or op not in OPERATIONS
            or len({q.get('event_ref') for q in prior})!=2):
        return False
    clocks=[]
    for row in prior:
        paths=[q for q in _get(owner,'evidence_paths',[])
               if q.get('event')==row.get('event_ref') and q.get('experience_ref')==row.get('experience_ref')]
        ps=[q for q in _get(owner,'participation_history',[]) if q.get('id')==row.get('participation_ref')]
        es=[q for q in _get(owner,'lived_genesis_episodes',[]) if q.get('id')==row.get('episode_ref')]
        if len(paths)!=1 or len(ps)!=1 or len(es)!=1:return False
        path,q,e=paths[0],ps[0],es[0];cue=row.get('perceived_cue_ref')
        if not (digest(path)==row.get('selection_path_digest') and digest(q)==row.get('participation_digest')
                and digest(e)==row.get('episode_digest')
                and path.get('purpose_status')=='ACTOR_POLICY_NO_ATTESTED_PROJECT_PURPOSE'
                and path.get('own_action')==op and path.get('selected_project_refs')==[]
                and path.get('provisional_end_trial_ref_analytic_only') is None
                and type(path.get('practical_option_ref')) is str
                and path.get('practical_option_ref')==e.get('selected_practical_option_ref')
                and e.get('actor')==q.get('actor')==aid
                and e.get('event_ref')==q.get('event_ref')==row.get('event_ref')
                and e.get('experience_ref')==q.get('experience_ref')==row.get('experience_ref')
                and e.get('clock')==q.get('experienced_clock')==row.get('clock')
                and e.get('location')==loc and e.get('actor_felt_attempt')==q.get('own_attempted_operation')==op
                and e.get('unfinished_own_activity') is False and q.get('own_status')=='PERFORMED'
                and e.get('selected_project_refs')==[] and e.get('selected_possible_end_trial_ref') is None
                and e.get('selected_addressed_party_ref') is None
                and q.get('reciprocated_partner_actor_visible') is None
                and cue in path.get('received_cue_refs',[]) and cue in e.get('received_sign_refs',[])
                and cue in q.get('received_cue_refs',[])):
            return False
        clocks.append(row['clock'])
    return clocks[0]<clocks[1]==source.get('end_clock')


def supported_own_free_sources(world,actor,operation,location,before):
    """Everyday freely selected unbound acts, without an institution or routine.

    Two distinct prior actual acts qualify a bounded semantic occasion; this
    is an evidentiary discriminator, not a universal repetition-learning law.
    No event is created by the read and no claim of enjoyment is made.
    """
    if operation not in OPERATIONS:return []
    from .ordinary_occasions import _personally_lived_occurrence
    rows=[]
    for ev in reversed(world.get('public_history',[])):
        if (ev.get('clock',before)>=before or ev.get('actor')!=actor['id']
                or ev.get('action')!=operation or ev.get('status')!='PERFORMED'
                or ev.get('target') is not None or ev.get('object_ref') is not None
                or ev.get('coactor') is not None or ev.get('ordinary_occasion_ref') is not None
                or ev.get('ensemble_occurrence_ref') is not None
                or ev.get('human_vocal_event_ref') is not None):continue
        own=_personally_lived_occurrence(world,actor,ev,operation,location)
        if own is None:continue
        paths=[q for q in actor.get('evidence_paths',[]) if q.get('event')==own['event_ref']
               and q.get('experience_ref')==own['experience_ref']]
        if len(paths)!=1:continue
        path=paths[0]
        if (path.get('purpose_status')!='ACTOR_POLICY_NO_ATTESTED_PROJECT_PURPOSE'
                or path.get('selected_project_refs')!=[] or path.get('provisional_end_trial_ref_analytic_only') is not None
                or type(path.get('practical_option_ref')) is not str):continue
        rows.append({**own,'clock':ev['clock'],'selection_path_digest':digest(path)})
        if len(rows)==2:break
    if len(rows)!=2:return []
    source={'source_kind':'PERSONALLY_LIVED_FREE_ACTIVITY','prior_receipts':list(reversed(rows)),
            'location':location,'operation':operation,'end_clock':rows[0]['clock'],
            'no_institutional_attendance_or_competence_or_motive_inferred':True}
    return [source] if _free_activity_standing(actor,source) else []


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

def possible_ordinary_course_end_bases(world,actor,experience,event_ref):
    focal=_own_focal(actor,experience,event_ref)
    if focal is None:return []
    episode,cue=focal;clock=episode['clock'];op=episode['actor_felt_attempt']
    if clock!=world['clock'] or world['positions'].get(actor['id'])!=episode['location']:return []
    # Both an actual aggregate dose and an individually lived cultural
    # performance may qualify an optional later end. Neither is privileged
    # as more real to the psyche. Most recent eligible sources first.
    sources=supported_own_cultural_sources(world,actor,op)
    sources.extend(supported_own_free_sources(world,actor,op,episode['location'],clock))
    for period in reversed(world.get('historical_periods',[])[-32:]):
        if period['end']<clock:sources.extend(supported_own_practice_sources(world,actor,period['id'],op))
    sources=[q for q in sources if q['location']==episode['location'] and q['end_clock']<clock]
    sources.sort(key=lambda q:(q['end_clock'],digest(q)),reverse=True)
    out=[]
    for source in sources[:8]:
        body={'actor':actor['id'],'source':source,'origin_event':event_ref,
            'origin_experience_ref':experience['ref'],'origin_clock':clock,
            'focal_episode_ref':episode['id'],'focal_episode_digest':digest(episode),
            'perceived_cue_ref':cue['id'],'operation':op,'location':episode['location'],
            'no_automatic_pleasure_preference_or_motive':True,'grade':GRADE}
        body['id']=stable_id('ordinary_course_possible_end_basis',body)
        out.append(body)
    return out

def ordinary_course_end_standing(owner,basis):
    """Recheck own retained practice and focal witnesses, without a second store."""
    if (type(basis) is not dict or basis.get('actor')!=_aid(owner) or basis.get('operation') not in OPERATIONS
            or basis.get('id')!=stable_id('ordinary_course_possible_end_basis',{k:v for k,v in basis.items() if k!='id'})):
        return False
    source=basis.get('source',{})
    if (source.get('operation')!=basis['operation'] or source.get('location')!=basis.get('location')
            or type(source.get('end_clock')) is not int or type(basis.get('origin_clock')) is not int
            or source['end_clock']>=basis['origin_clock']):return False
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
    elif source.get('source_kind')=='PERSONALLY_LIVED_FREE_ACTIVITY':
        if not _free_activity_standing(owner,source):return False
    elif source.get('source_kind') is None:
        practices=[q for q in _get(owner,'practice_exposures',[]) if q.get('id')==source.get('practice_ref')]
        if len(practices)!=1:return False
        q=practices[0]
        if not (q.get('actor')==aid and digest(q)==source.get('practice_digest')
            and q.get('supported_period_practice_ref')==source.get('supported_practice_ref')
            and q.get('operation')==basis['operation'] and q.get('location')==basis.get('location')
            and q.get('end_clock')==source['end_clock']):return False
    else:return False
    return (e.get('actor')==aid
        and digest(e)==basis.get('focal_episode_digest')
        and e.get('event_ref')==basis.get('origin_event') and e.get('experience_ref')==basis.get('origin_experience_ref')
        and e.get('clock')==basis['origin_clock'] and e.get('location')==basis.get('location')
        and e.get('actor_felt_attempt')==basis['operation'] and not e.get('unfinished_own_activity')
        and basis.get('perceived_cue_ref') in e.get('received_sign_refs',[]))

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
        if source.get('source_kind')=='PERSONALLY_LIVED_DROP_IN':
            return source in supported_own_cultural_sources(world,actor,basis['operation'])
        if source.get('source_kind')=='PERSONALLY_LIVED_FREE_ACTIVITY':
            return source in supported_own_free_sources(world,actor,basis['operation'],basis['location'],basis['origin_clock'])
        return source in supported_own_practice_sources(world,actor,source['period_ref'],basis['operation'])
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


def qualify_ordinary_course_takeup(actor,experience,event_ref,end):
    """A distinct, independently chosen reenactment after a real prior trial.

    This qualifies a *proposal* to take up a possible end, never an automatic
    transition from repetitions or an inferred explanation of their appeal.
    All evidence remains in the existing person's possible end and history.
    """
    if end.get('status')!='POSSIBLE_NOT_ACQUIRED_MOTIVE' or not ordinary_course_end_matches(actor,end):return None
    basis=end['ordinary_course_end_basis']
    focal=_own_focal(actor,experience,event_ref)
    if focal is None:return None
    episode,cue=focal
    if (episode['actor_felt_attempt']!=basis['operation'] or episode['location']!=basis['location']
            or episode['clock']<=basis['origin_clock']):return None
    for trial in reversed(end.get('trial_history',[])):
        ref=trial.get('original_situated_trial_ref')
        if (trial.get('ordinary_course_basis_ref')!=basis['id'] or trial.get('operation')!=basis['operation']
                or trial.get('actor_experienced_status')!='PERFORMED'
                or trial.get('eliciting_possible_end_ref')!=end['id']
                or trial.get('original_end_origin_event')!=basis['origin_event']
                or trial.get('id')!=stable_id('lived_end_trial',{'actor':actor['id'],'possible_end':end['id'],
                    'event':trial.get('event_ref'),'option':ref})):continue
        witnesses=[q for q in actor.get('lived_genesis_episodes',[]) if q.get('event_ref')==trial['event_ref']
            and q.get('experience_ref')==trial['experience_ref']]
        if len(witnesses)!=1:continue
        q=witnesses[0]
        if (q.get('actor')!=actor['id'] or q.get('selected_possible_end_trial_ref')!=ref
                or q.get('selected_project_refs')!=[] or q.get('actor_felt_attempt')!=basis['operation']
                or q.get('unfinished_own_activity') is not False or q.get('location')!=basis['location']
                or not basis['origin_clock']<q['clock']<episode['clock']
                or sorted(q.get('received_sign_refs',[]))!=trial.get('received_sign_refs')):continue
        # The prior trial needs its own received outward sign, not just a
        # successful analyst settlement or a claim of conscious mastery.
        own=[s for s in q.get('personally_perceived_sign_sources',[]) if s.get('kind')=='performed_'+basis['operation'].lower()
                and s.get('source_actor')==actor['id'] and s.get('cue_ref') in trial['received_sign_refs']]
        if len(own)!=1:continue
        body={'actor':actor['id'],'possible_end_ref':end['id'],'ordinary_course_basis_ref':basis['id'],
            'prior_trial_ref':trial['id'],'prior_trial_episode_ref':q['id'],
            'prior_trial_digest':digest(trial),'prior_trial_episode_digest':digest(q),
            'later_event_ref':event_ref,'later_experience_ref':experience['ref'],
            'later_episode_ref':episode['id'],'later_episode_digest':digest(episode),
            'later_perceived_cue_ref':cue['id'],'operation':basis['operation'],
            'location':basis['location'],'not_original_purpose_or_automatic_motive':True,'grade':GRADE}
        body['id']=stable_id('ordinary_course_takeup_basis',body)
        return body
    return None


def possible_ordinary_course_takeups(world,actor,experience,event_ref):
    out=[]
    for end in actor.get('possible_ends',[])[-128:]:
        basis=end.get('ordinary_course_end_basis')
        if basis is None or not ordinary_course_world_standing(world,actor,basis):continue
        q=qualify_ordinary_course_takeup(actor,experience,event_ref,end)
        if q is not None:out.append({'kind':'TAKE_UP_POSSIBLE_END','possible_end_ref':end['id'],
            'ordinary_course_takeup_basis':q,'later_perceived_cue_ref':q['later_perceived_cue_ref'],
            'means':[q['operation']]})
    return out[:8]


def possible_compensated_project_revaluations(world,actor,experience,event_ref):
    """A previously exercised cultural project encounters its material consequence.

    The existing private desk supplies the actual own sign. A paid performance
    selected for a project does not prove a financial motive; the model may
    propose changed project importance, or nothing. No inferred breach,
    permission, alternative income or claim on another person's psychology.
    """
    from .ordinary_occasions import history,personally_lived_drop_in_participation
    from .labor_dependency import historical_service_wage_sign_matches,service_program_records
    aid=actor['id'];clock=experience.get('clock');site=experience.get('location')
    if (experience.get('actor')!=aid or experience.get('own_action')!='INSPECT'
            or experience.get('status')!='PERFORMED' or experience.get('participated') is not True
            or type(clock) is not int or clock!=world['clock'] or actor.get('location')!=site):return []
    paths=[q for q in actor.get('evidence_paths',[]) if q.get('event')==event_ref
           and q.get('experience_ref')==experience.get('ref') and q.get('own_action')=='INSPECT']
    if len(paths)!=1:return []
    signs=[q for q in experience.get('perceived_cues',[]) if q.get('clock')==clock
           and q.get('id') in paths[0].get('received_cue_refs',[])
           and 'own_service_wage_statement' in q]
    if len(signs)!=1:return []
    sign=signs[0]
    actual=[q for q in world.get('cues',[]) if q.get('id')==sign['id']]
    if (len(actual)!=1 or any(sign.get(k)!=actual[0].get(k) for k in
            ('own_service_wage_statement','description','tags','private_to','source_actor','location'))
            or not historical_service_wage_sign_matches(world,aid,actual[0],site)):return []
    regime=world.get('work_regimes',{}).get(site,{})
    programs=service_program_records(regime)
    if not programs:return []
    _,_,_,_,acts=history(world)
    performed={q['id']:q for rows in acts.values() for q in rows.values()
               if q.get('actor')==aid and q.get('program') in programs
               and q.get('paid_service_basis') and q['clock']<clock}
    prior=sorted((q for program in programs for q in personally_lived_drop_in_participation(world,actor,program)),key=lambda q:(q['clock'],q['id']))
    out=[]
    for project in actor.get('projects',[]):
        if project.get('status','active')!='active':continue
        pid=project['id']
        if any(e.get('event')==event_ref and e.get('compensated_course_revaluation')
               for e in project.get('history',[])):continue
        for q in reversed(prior):
            program=q['program_ref']
            if q['settled_occasion_ref'] not in performed or q['operation'] not in project.get('means',[]):continue
            pp=[v for v in actor.get('evidence_paths',[]) if v.get('event')==q['event_ref']
                and v.get('experience_ref')==q['experience_ref']
                and v.get('purpose_status')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
                and v.get('selected_project_refs')==[pid] and v.get('own_action')==q['operation']
                and q['perceived_cue_ref'] in v.get('received_cue_refs',[])
                and type(v.get('practical_option_ref')) is str]
            if len(pp)!=1:continue
            statement=sign['own_service_wage_statement']
            contribution={}
            if 'recent_own_service_lines' in statement:
                # The worker's own inspected line, not an analyst's wage
                # reconstruction, may be joined to this lived undertaking.
                # A bounded statement may omit the particular older act.
                lines=[line for line in statement['recent_own_service_lines']
                       if line.get('service_ref')==q['settled_occasion_ref']]
                if (len(lines)!=1 or lines[0].get('operation')!=q['operation']
                        or ('service_programs' in regime and lines[0].get('program_ref')!=program)):continue
                contribution={'own_contribution_line':copy(lines[0])}
            basis={'actor':aid,'project_id':pid,'program_ref':program,'location':site,
                   'prior_own_settled_occasion_ref':q['settled_occasion_ref'],
                   'statement_total_not_attributed_to_project':True,**contribution,
                   'prior_own_operation':q['operation'],'prior_own_event_ref':q['event_ref'],
                   'prior_own_experience_ref':q['experience_ref'],'prior_lived_participation_ref':q['id'],
                   'prior_selection_path_digest':digest(pp[0]),
                   'received_event_ref':event_ref,'received_experience_ref':experience['ref'],
                   'received_cue_ref':sign['id'],'own_statement':copy(sign['own_service_wage_statement']),
                   'previous_priority':project.get('priority',.4),
                   'not_financial_motive_or_employer_intention_or_future_income':True}
            out.append({'kind':'REORGANIZE_PROJECT','project_id':pid,
                        'compensated_course_revaluation_basis':basis,
                        'allowed_change':'PRIORITY_AND_FALLIBLE_PERSONAL_SIGNIFICANCE_ONLY',
                        'project_object':project.get('object'),'no_change_is_lawful':True})
            break
        if len(out)>=8:break
    return out
