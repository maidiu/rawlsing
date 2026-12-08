"""Prospective own-course alternatives after actually encountered care-time release.

This is a narrow M2 interface for a future actor-local semantic consumer. It
neither selects a course nor asserts that past release will recur. The period
owner independently qualifies every returned process against actual support.
"""
from .types import copy,stable_id
from .routine_sources import (LIVED_CLASS,REST_RECOVERY_KIND,
    live_routine_situational_reason,realized_lived_process)
from .artifact_activity import _received_path

MAX_STATEMENT_AGE=30
from .organism import eligible


def received_release_statement(world,actor):
    """A bounded own historical encounter, not a current sensory sign.

    Retain the actually inspected quantities at their old cutoff. Neither
    current available release nor the actor's conscious recollection follows.
    Current location limits this first realization to the institution's site.
    """
    from .dependent_care import inspect_own_care_time,care_time_description
    from .practical_inquiry import notices_present
    aid=actor['id'];now=world['clock'];site=world['positions'].get(aid);rows=[]
    for cue in world.get('cues',[]):
        t=cue.get('clock');ref=cue.get('public_notice_ref')
        if (type(t) is not int or not 0<=now-t<=MAX_STATEMENT_AGE or cue.get('location')!=site
                or cue.get('source_actor')!=aid or cue.get('private_to')!=aid or cue.get('kind')!='performed_inspect'
                or 'own_care_time_statement' not in cue or cue.get('modality')!='visual'
                or cue.get('tags')!=['inspect','public_notice','care_time_inquiry']
                or not _received_path(actor,cue['id'],'INSPECT')):continue
        paths=[p for p in actor.get('evidence_paths',[]) if cue['id'] in p.get('received_cue_refs',[]) and p.get('own_action')=='INSPECT']
        part=[p for p in actor.get('participation_history',[]) if p.get('event_ref')==paths[0]['event'] and p.get('experience_ref')==paths[0]['experience_ref'] and p.get('actor')==aid and p.get('own_attempted_operation')=='INSPECT' and p.get('own_status')=='PERFORMED' and cue['id'] in p.get('received_cue_refs',[])]
        if len(part)!=1 or part[0].get('experienced_clock')!=t or part[0]['id']!=stable_id('participation',{'actor':aid,'event':paths[0]['event'],'experience':paths[0]['experience_ref'],'operation':'INSPECT'}):continue
        events=[e for e in world.get('public_history',[]) if e.get('actor')==aid and e.get('clock')==t and e.get('action')=='INSPECT' and e.get('status')=='PERFORMED' and e.get('inspected_public_notice_ref')==ref and e.get('primary_occurrence_cue_ref')==cue['id']]
        notices=[n for n in notices_present(world,site,t-1) if n['id']==ref]
        if len(events)!=1 or len(notices)!=1:continue
        statement=inspect_own_care_time(world,actor,site,notices[0],at=t-1)
        if statement is None or statement.get('status')!='PERFORMED' or statement!=cue['own_care_time_statement'] or cue.get('description')!=care_time_description(statement):continue
        if (events[0]['outcome']!='OWN_CARE_TIME_STATEMENT_INSPECTED' or paths[0]['event']!=stable_id('objective',{'world':world['id'],'summary':{**events[0],'own_care_time_statement_analyst_only':statement}})):continue
        if float(statement.get('gross_released_guardian_hours',statement.get('released_guardian_hours_not_reallocated',0)))<=0:continue
        rows.append({'cue':cue,'statement':statement,'event_ref':paths[0]['event'],'experience_ref':paths[0]['experience_ref'],'participation_ref':part[0]['id']})
    if not rows:return None
    latest=max(q['cue']['clock'] for q in rows);rows=[q for q in rows if q['cue']['clock']==latest]
    return rows[0] if len(rows)==1 else None


def release_course_options(world,actor,days):
    if type(days) is not int or not 1<=days<=30:raise ValueError('RELEASE_ELECTION_HORIZON')
    now=world['clock'];aid=actor['id'];site=world['positions'].get(aid)
    received=received_release_statement(world,actor)
    if received is None:return []
    cue=received['cue'];statement=received['statement']
    out=[]
    for ref,source in sorted(world.get('routine_source_registry',{}).items()):
        if (source.get('evidence_class')!=LIVED_CLASS or source.get('actor')!=aid
                or source.get('location')!=site or not source['from_clock']<=now<now+days<=source['through_clock']):continue
        p=source['process'];kind=p['kind'];op=source['operation']
        if p.get('coactivity_partner') or p.get('coactivity_group'):continue
        if kind not in (REST_RECOVERY_KIND,'QUALIFIED_WAGE_LABOR','QUALIFIED_ROUTINE_PRACTICE','QUALIFIED_SELF_MEAL','QUALIFIED_FOOD_PURCHASE','QUALIFIED_MATERIAL_FEEDING'):continue
        if kind=='QUALIFIED_ROUTINE_PRACTICE' and (p.get('mode')!='SOLO_COMPONENT_PRACTICE' or op not in ('SING','PRACTICE')):continue
        if live_routine_situational_reason(world,{aid:actor},p) or not eligible(actor['body'],op)[0]:continue
        effective=realized_lived_process(world,p)
        q={'actor':aid,'location':site,'source_ref':ref,'operation':op,
            'project_ref':p['routine_project_ref'],'kind':kind,'start_clock':now,'days':days,
            'hours_per_active_day':effective['hours_per_active_day'],'provisional_exposure_fraction':effective['provisional_exposure_fraction'],
            'statement_cue_ref':cue['id'],'prior_own_statement':copy(statement),
            'statement_event_ref':received['event_ref'],'statement_experience_ref':received['experience_ref'],
            'statement_participation_ref':received['participation_ref'],
            'statement_basis_status':'OWN_HISTORICAL_RECEIPT_NOT_PRESENT_PERCEPTION',
            'future_release_and_material_success_not_guaranteed':True}
        q['option_id']=stable_id('prospective_release_course',q);out.append(q)
    return out


def resolve_release_course_election(world,actor,days,selected_ids):
    """Resolve explicit bounded choices; absence is no election, not refusal."""
    from .released_care_time import course_slot
    if type(selected_ids) is not list or len(selected_ids)>8 or any(type(x) is not str for x in selected_ids) or len(set(selected_ids))!=len(selected_ids):raise ValueError('RELEASE_ELECTION_INVALID_SELECTION')
    available={q['option_id']:q for q in release_course_options(world,actor,days)}
    if any(x not in available for x in selected_ids):raise ValueError('RELEASE_ELECTION_UNAVAILABLE_OPTION')
    out=[];slots=set()
    for ref in selected_ids:
        q=available[ref];p=copy(world['routine_source_registry'][q['source_ref']]['process']);slot=course_slot(p)
        if slot in slots:raise ValueError('RELEASE_ELECTION_DUPLICATE_COURSE_SLOT')
        slots.add(slot);p.update(routine_window_application='SITUATED_CONDITIONAL_ROUTINE',contingent_on_guardian_release=True,release_course_option_ref=ref);out.append(p)
    return out


def qualify_release_course_election(world,actors,days,process):
    """Exact entry-cut requalification; cannot substitute authored raw course."""
    aid=process['actor'];ref=process['release_course_option_ref']
    if aid not in actors:raise ValueError('RELEASE_ELECTION_UNKNOWN_ACTOR')
    expected=resolve_release_course_election(world,actors[aid],days,[ref])
    if expected!=[process]:raise ValueError('RELEASE_ELECTION_PROCESS_DIVERGENCE')
    return ref
