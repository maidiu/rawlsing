"""Prospective own-course alternatives after actually encountered care-time release.

This is a narrow M2 interface for a future actor-local semantic consumer. It
neither selects a course nor asserts that past release will recur. The period
owner independently qualifies every returned process against actual support.
"""
from .types import copy,stable_id
from .routine_sources import (LIVED_CLASS,REST_RECOVERY_KIND,
    live_routine_situational_reason,realized_lived_process,ADULT_TRIAL_CLASS,
    ADULT_TRIAL_MAX_DAYS,adult_trial_course_options,adult_trial_process,adult_trial_envelope_matches)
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
    return _course_options(world,actor,days,received=received)


def company_course_options(world,actor,days):
    """Own acquired company, with no access to another's election or release."""
    if type(days) is not int or not 1<=days<=30:raise ValueError('RELEASE_ELECTION_HORIZON')
    return _course_options(world,actor,days)


def ordinary_own_course_options(world,actor,days):
    """Own acquired nonjoint activities can spend ordinary, not released, time."""
    if type(days) is not int or not 1<=days<=30:raise ValueError('RELEASE_ELECTION_HORIZON')
    return _course_options(world,actor,days,ordinary_own=True)+adult_trial_course_options(world,actor,days)+remunerated_period_options(world,actor,days)


def remunerated_period_options(world,actor,days):
    """Elect a declared finite paid window, not each of its fictional days."""
    from dataclasses import asdict
    from .constitution import compose,materialize,actor_access
    from .labor_dependency import qualified_remunerated_period_source,remunerated_contribution_alternatives
    from .expectation_afterlife import annotate_singing_context
    from .historical_work_care import apply_remunerated_care_currents
    aid=actor['id'];now=world['clock'];site=world['positions'].get(aid)
    candidates=[]
    for ref,source in sorted(world.get('routine_source_registry',{}).items()):
        if (source.get('actor')==aid and source.get('location')==site and source.get('remunerated_wage_source')
                and source['from_clock']<=now<now+days<=source['through_clock']):
            b=qualified_remunerated_period_source(world,ref)
            if b:candidates.append((ref,source,b))
    if not candidates:return []
    access=actor_access(actor,world);situated=asdict(compose(materialize(actor,world),access))
    options=[o for o in situated['candidate_actions'] if o['action']=='SING']
    for o in options:
        paid=remunerated_contribution_alternatives(world,actor,o)
        for alt in paid:annotate_singing_context(actor,alt,site)
        o['practical_alternatives']=paid
    apply_remunerated_care_currents(situated,options)
    out=[]
    for ref,source,b in candidates:
        matches=[a for o in options for a in o['practical_alternatives'] if a['project_id']==b['project_ref']
            and a['remunerated_contribution_basis']['contract_ref']==b['registration_basis']['contract_ref']]
        if len(matches)!=1:continue
        a=matches[0]
        q={'actor':aid,'location':site,'source_ref':ref,'operation':'SING','project_ref':b['project_ref'],
           'kind':'QUALIFIED_WAGE_LABOR','start_clock':now,'days':days,
           'hours_per_active_day':source['max_hours_per_active_day'],'provisional_exposure_fraction':1.,
           'ordinary_own_basis_status':'OWN_ELECTABLE_TRAINED_REMUNERATED_WINDOW_NOT_FUTURE_WORK',
           'remunerated_period_basis':copy(a['remunerated_contribution_basis']),
           'singing_course_context':copy(a['singing_course_context']),
           'course_historical_currents':copy(a.get('course_historical_currents',[])),
           'course_affective_organizations':copy(a.get('course_affective_organizations',[])),
           'particular_remunerated_care_status':a.get('particular_remunerated_care_status'),
           'future_release_and_material_success_not_guaranteed':True}
        q['option_id']=stable_id('prospective_ordinary_own_course',q);out.append(q)
    return out


def _remunerated_period_process(world,q):
    source=world['routine_source_registry'][q['source_ref']]['remunerated_wage_source']
    return {'kind':q['kind'],'actor':q['actor'],'location':q['location'],'operation':'SING',
            'remunerated_project_ref':q['project_ref'],'prior_contribution_claim_index':source['prior_contribution']['claim_index'],
            'source_ref':q['source_ref'],'hours_per_active_day':q['hours_per_active_day'],
            'provisional_exposure_fraction':q['provisional_exposure_fraction']}


def _known_company(process):
    if process.get('coactivity_group'):return sorted(set(process['coactivity_group'])-{process['actor']})
    if process.get('coactivity_partner'):return [process['coactivity_partner']]
    return []


def _course_options(world,actor,days,*,received=None,ordinary_own=False):
    now=world['clock'];aid=actor['id'];site=world['positions'].get(aid)
    out=[];care_situated=None
    for ref,source in sorted(world.get('routine_source_registry',{}).items()):
        if (source.get('evidence_class')!=LIVED_CLASS or source.get('actor')!=aid
                or source.get('location')!=site or not source['from_clock']<=now<now+days<=source['through_clock']):continue
        p=source['process'];kind=p['kind'];op=source['operation']
        company=_known_company(p)
        if received is None and not ordinary_own and not company:continue
        if ordinary_own and company:continue
        supported_kinds=(REST_RECOVERY_KIND,'QUALIFIED_WAGE_LABOR','QUALIFIED_ROUTINE_PRACTICE','QUALIFIED_SELF_MEAL','QUALIFIED_FOOD_PURCHASE','QUALIFIED_MATERIAL_FEEDING')
        if ordinary_own:supported_kinds+=('QUALIFIED_REPRODUCTIVE_CARE','QUALIFIED_CONTROLLERLESS_STOCK_PRODUCTION')
        if kind not in supported_kinds:continue
        if company:
            if kind!='QUALIFIED_ROUTINE_PRACTICE' or p.get('mode') not in ('RECIPROCAL_COMPONENT_PRACTICE','PLURAL_COMPONENT_PRACTICE') or op!='SING':continue
        elif kind=='QUALIFIED_ROUTINE_PRACTICE' and (p.get('mode')!='SOLO_COMPONENT_PRACTICE' or op not in ('SING','PRACTICE')):continue
        if live_routine_situational_reason(world,{aid:actor},p) or not eligible(actor['body'],op)[0]:continue
        if kind=='QUALIFIED_REPRODUCTIVE_CARE' and op=='CARE':
            if care_situated is None:
                from dataclasses import asdict
                from .constitution import compose,materialize,actor_access
                care_situated=asdict(compose(materialize(actor,world),actor_access(actor,world)))
            from .historical_work_care import particular_remunerated_care_currents
            currents=particular_remunerated_care_currents(care_situated,'CARE',p['routine_project_ref'],p['recipient'])
            if {c['polarity'] for c in currents}=={'WITHHOLD'}:continue
        effective=realized_lived_process(world,p)
        q={'actor':aid,'location':site,'source_ref':ref,'operation':op,
            'project_ref':p['routine_project_ref'],'kind':kind,'start_clock':now,'days':days,
            'hours_per_active_day':effective['hours_per_active_day'],'provisional_exposure_fraction':effective['provisional_exposure_fraction'],
            'future_release_and_material_success_not_guaranteed':True}
        if received is not None:
            q.update(statement_cue_ref=received['cue']['id'],prior_own_statement=copy(received['statement']),
                statement_event_ref=received['event_ref'],statement_experience_ref=received['experience_ref'],
                statement_participation_ref=received['participation_ref'],statement_basis_status='OWN_HISTORICAL_RECEIPT_NOT_PRESENT_PERCEPTION')
        if company:q.update(known_company_refs=company,company_basis_status='OWN_ACQUIRED_COMPANY_NOT_COUNTERPART_ASSENT')
        if ordinary_own:q['ordinary_own_basis_status']='OWN_ACQUIRED_NONJOINT_NOT_FUTURE_SUPPORT'
        prefix='prospective_ordinary_own_course' if ordinary_own else 'prospective_release_course' if received is not None else 'prospective_company_course'
        q['option_id']=stable_id(prefix,q);out.append(q)
    return out


def resolve_release_course_election(world,actor,days,selected_ids):
    '''Resolve explicit bounded choices; absence is no election, not refusal.'''
    return _resolve(world,actor,days,selected_ids,release=True)


def resolve_company_course_election(world,actor,days,selected_ids):
    return _resolve(world,actor,days,selected_ids,release=False)


def resolve_ordinary_own_course_election(world,actor,days,selected_ids):
    return _resolve(world,actor,days,selected_ids,release=False,ordinary_own=True)


def _resolve(world,actor,days,selected_ids,*,release,ordinary_own=False):
    from .released_care_time import course_slot
    if type(selected_ids) is not list or len(selected_ids)>8 or any(type(x) is not str for x in selected_ids) or len(set(selected_ids))!=len(selected_ids):raise ValueError('RELEASE_ELECTION_INVALID_SELECTION')
    options=ordinary_own_course_options(world,actor,days) if ordinary_own else release_course_options(world,actor,days) if release else company_course_options(world,actor,days)
    available={q['option_id']:q for q in options}
    if any(x not in available for x in selected_ids):raise ValueError('RELEASE_ELECTION_UNAVAILABLE_OPTION')
    out=[];slots=set()
    for ref in selected_ids:
        q=available[ref]
        p=_remunerated_period_process(world,q) if q.get('remunerated_period_basis') else adult_trial_process(q) if q.get('source_grade')==ADULT_TRIAL_CLASS else copy(world['routine_source_registry'][q['source_ref']]['process'])
        slot=course_slot(p)
        if slot in slots:raise ValueError('RELEASE_ELECTION_DUPLICATE_COURSE_SLOT')
        slots.add(slot);p.update(routine_window_application='SITUATED_CONDITIONAL_ROUTINE')
        if release:p.update(contingent_on_guardian_release=True,release_course_option_ref=ref)
        elif ordinary_own:p['ordinary_own_course_option_ref']=ref
        else:p['company_course_option_ref']=ref
        out.append(p)
    return out


def qualify_release_course_election(world,actors,days,process):
    """Exact entry-cut requalification; cannot substitute authored raw course."""
    aid=process['actor'];ref=process['release_course_option_ref']
    if aid not in actors:raise ValueError('RELEASE_ELECTION_UNKNOWN_ACTOR')
    expected=resolve_release_course_election(world,actors[aid],days,[ref])
    if expected!=[process]:raise ValueError('RELEASE_ELECTION_PROCESS_DIVERGENCE')
    return next(q for q in release_course_options(world,actors[aid],days) if q['option_id']==ref)


def qualify_company_course_election(world,actors,days,process):
    aid=process['actor'];ref=process['company_course_option_ref']
    if aid not in actors:raise ValueError('COMPANY_ELECTION_UNKNOWN_ACTOR')
    expected=resolve_company_course_election(world,actors[aid],days,[ref])
    if expected!=[process]:raise ValueError('COMPANY_ELECTION_PROCESS_DIVERGENCE')
    return next(q for q in company_course_options(world,actors[aid],days) if q['option_id']==ref)


def qualify_ordinary_own_course_election(world,actors,days,process):
    aid=process['actor'];ref=process['ordinary_own_course_option_ref']
    if aid not in actors:raise ValueError('ORDINARY_OWN_ELECTION_UNKNOWN_ACTOR')
    if resolve_ordinary_own_course_election(world,actors[aid],days,[ref])!=[process]:
        raise ValueError('ORDINARY_OWN_ELECTION_PROCESS_DIVERGENCE')
    return next(q for q in ordinary_own_course_options(world,actors[aid],days) if q['option_id']==ref)


def validate_ordinary_own_election(world,process,start,days):
    q=process.get('ordinary_own_course_election_basis');ref=process.get('ordinary_own_course_option_ref')
    if q is None and ref is None:return
    def fail():raise ValueError('ORDINARY_OWN_ELECTION_HISTORICAL_BASIS_DIVERGENCE')
    if type(q) is not dict or q.get('option_id')!=ref or ref!=stable_id('prospective_ordinary_own_course',{k:v for k,v in q.items() if k!='option_id'}):fail()
    source=world.get('routine_source_registry',{}).get(process['source_ref'],{});original=source.get('process',{})
    if source.get('remunerated_wage_source'):
        from .labor_dependency import qualified_remunerated_period_source
        b=qualified_remunerated_period_source(world,source['id']);opening=process.get('remunerated_wage_opening')
        if (not b or not opening or opening!=q.get('remunerated_period_basis')
                or opening['clock']!=start or opening['contract_ref']!=b['registration_basis']['contract_ref']
                or q.get('ordinary_own_basis_status')!='OWN_ELECTABLE_TRAINED_REMUNERATED_WINDOW_NOT_FUTURE_WORK'
                or (q.get('start_clock'),q.get('days'))!=(start,days)
                or not source['from_clock']<=start<start+days<=source['through_clock']
                or q.get('singing_course_context')!={'kind':'REMUNERATED_SINGING','regime_ref':opening['regime_ref']}
                or q.get('future_release_and_material_success_not_guaranteed') is not True
                or q.get('hours_per_active_day')!=source['max_hours_per_active_day'] or q.get('provisional_exposure_fraction')!=1.
                or any(process.get(k)!=v for k,v in _remunerated_period_process(world,q).items())
                or process.get('contingent_on_guardian_release') or process.get('release_course_option_ref') or process.get('company_course_option_ref')):fail()
        return
    if source.get('evidence_class')==ADULT_TRIAL_CLASS:
        if (not adult_trial_envelope_matches(world,process) or (q.get('start_clock'),q.get('days'))!=(start,days)
                or not 1<=days<=ADULT_TRIAL_MAX_DAYS
                or (process.get('source_registry_confirmation') or {}).get('source_grade')!=ADULT_TRIAL_CLASS):fail()
        return
    revs=[r for r in source.get('revisions',[]) if r['clock']<=start];dose=revs[-1]['effective_dose'] if revs else original
    if (source.get('evidence_class')!=LIVED_CLASS or not source['from_clock']<=start<start+days<=source['through_clock']
        or (q.get('actor'),q.get('location'),q.get('source_ref'),q.get('kind'),q.get('start_clock'),q.get('days'))!=(process['actor'],process['location'],process['source_ref'],process['kind'],start,days)
        or q.get('operation')!=source.get('operation') or q.get('project_ref')!=original.get('routine_project_ref') or _known_company(original)
        or q.get('ordinary_own_basis_status')!='OWN_ACQUIRED_NONJOINT_NOT_FUTURE_SUPPORT'
        or q.get('future_release_and_material_success_not_guaranteed') is not True or (revs and dose['state']!='ACTIVE')
        or (q.get('hours_per_active_day'),q.get('provisional_exposure_fraction'))!=(dose['hours_per_active_day'],dose['provisional_exposure_fraction'])
        or process.get('routine_revision_ref')!=(revs[-1]['id'] if revs else None)
        or process.get('contingent_on_guardian_release') or process.get('release_course_option_ref') or process.get('company_course_option_ref')):fail()
    if process.get('aggregate_work_capacity'):
        if process['hours_per_active_day']*process['provisional_exposure_fraction']>q['hours_per_active_day']*q['provisional_exposure_fraction']:fail()
    elif (process['hours_per_active_day'],process['provisional_exposure_fraction'])!=(q['hours_per_active_day'],q['provisional_exposure_fraction']):fail()


def validate_company_election(world,process,start,days):
    '''Retain own proposed course independently of a later matched dose.'''
    q=process.get('company_course_election_basis');ref=process.get('company_course_option_ref')
    if q is None and ref is None:return
    def fail():raise ValueError('COMPANY_ELECTION_HISTORICAL_BASIS_DIVERGENCE')
    if type(q) is not dict or q.get('option_id')!=ref or ref!=stable_id('prospective_company_course',{k:v for k,v in q.items() if k!='option_id'}):fail()
    source=world.get('routine_source_registry',{}).get(process['source_ref'],{});original=source.get('process',{})
    revs=[r for r in source.get('revisions',[]) if r['clock']<=start];dose=revs[-1]['effective_dose'] if revs else original
    if (source.get('evidence_class')!=LIVED_CLASS or not source['from_clock']<=start<start+days<=source['through_clock']
            or (q.get('actor'),q.get('location'),q.get('source_ref'),q.get('kind'),q.get('start_clock'),q.get('days'))!=(process['actor'],process['location'],process['source_ref'],process['kind'],start,days)
            or q.get('operation')!=source.get('operation') or q.get('project_ref')!=original.get('routine_project_ref') or not _known_company(original)
            or q.get('known_company_refs')!=_known_company(original) or q.get('company_basis_status')!='OWN_ACQUIRED_COMPANY_NOT_COUNTERPART_ASSENT'
            or q.get('future_release_and_material_success_not_guaranteed') is not True or (revs and dose['state']!='ACTIVE')
            or (q.get('hours_per_active_day'),q.get('provisional_exposure_fraction'))!=(dose['hours_per_active_day'],dose['provisional_exposure_fraction'])
            or process.get('routine_revision_ref')!=(revs[-1]['id'] if revs else None)
            or process['hours_per_active_day']>q['hours_per_active_day'] or process['provisional_exposure_fraction']>q['provisional_exposure_fraction']):fail()


def validate_historical_election(world,process,use,source,releases,prior_uses,actors=None):
    """Reconstitute the option's own historical cutoff without a new election.

    The world-only reader can check exact occurrence and material basis, but
    only a reader supplied with the actor's own ledger can recheck reception.
    H83/H84 legacy bare option IDs remain qualified only at their old scope.
    """
    from .types import digest
    from .dependent_care import care_time_statement_from_histories,care_time_description,programs
    from .practical_inquiry import notices_present
    q=process.get('release_course_election_basis');marker=use.get('release_course_election_basis_digest')
    if q is None and marker is None:return
    def fail():raise ValueError('RELEASE_ELECTION_HISTORICAL_BASIS_DIVERGENCE')
    if type(q) is not dict or marker!=digest(q):fail()
    ref=process.get('release_course_option_ref');a=process['actor'];site=process['location'];start=use['start_clock'];days=use['end_clock']-start
    if (q.get('option_id')!=ref or ref!=use.get('release_course_option_ref') or ref!=stable_id('prospective_release_course',{k:v for k,v in q.items() if k!='option_id'})
            or (q.get('actor'),q.get('location'),q.get('source_ref'),q.get('kind'),q.get('start_clock'),q.get('days'))!=(a,site,process['source_ref'],process['kind'],start,days)
            or q.get('operation')!=source.get('operation') or q.get('project_ref')!=source.get('process',{}).get('routine_project_ref')
            or source.get('evidence_class')!=LIVED_CLASS or q.get('statement_basis_status')!='OWN_HISTORICAL_RECEIPT_NOT_PRESENT_PERCEPTION'
            or q.get('future_release_and_material_success_not_guaranteed') is not True):fail()
    company=_known_company(source['process'])
    if company and (q.get('known_company_refs')!=company or q.get('company_basis_status')!='OWN_ACQUIRED_COMPANY_NOT_COUNTERPART_ASSENT'):fail()
    if not company and ('known_company_refs' in q or 'company_basis_status' in q):fail()
    revision=[x for x in source.get('revisions',[]) if x['clock']<=start]
    original=source['process'];dose=revision[-1]['effective_dose'] if revision else original
    if (revision and dose['state']!='ACTIVE') or (q.get('hours_per_active_day'),q.get('provisional_exposure_fraction'))!=(dose['hours_per_active_day'],dose['provisional_exposure_fraction']):fail()
    if process.get('routine_revision_ref')!=(revision[-1]['id'] if revision else None):fail()
    cues=[c for c in world.get('cues',[]) if c.get('id')==q.get('statement_cue_ref')]
    if len(cues)!=1:fail()
    c=cues[0];t=c.get('clock');notice_ref=c.get('public_notice_ref')
    if (type(t) is not int or not 0<=start-t<=MAX_STATEMENT_AGE or c.get('location')!=site or c.get('private_to')!=a or c.get('source_actor')!=a
            or c.get('kind')!='performed_inspect' or c.get('tags')!=['inspect','public_notice','care_time_inquiry'] or c.get('modality')!='visual'):fail()
    ps=[p for p in programs(world).values() if p['site']==site and p.get('supplemental_guardian_care',{}).get('statement_notice_ref')==notice_ref]
    ns=[n for n in notices_present(world,site,t-1) if n['id']==notice_ref]
    if len(ps)!=1 or len(ns)!=1 or ns[0].get('origin_rule_ref')!=ps[0]['id']:fail()
    statement=care_time_statement_from_histories(ps[0],a,t-1,releases,prior_uses)
    if statement['status']!='PERFORMED' or statement!=q.get('prior_own_statement') or statement!=c.get('own_care_time_statement') or c.get('description')!=care_time_description(statement):fail()
    events=[e for e in world.get('public_history',[]) if e.get('primary_occurrence_cue_ref')==c['id'] and e.get('clock')==t and e.get('actor')==a and e.get('action')=='INSPECT' and e.get('status')=='PERFORMED' and e.get('outcome')=='OWN_CARE_TIME_STATEMENT_INSPECTED' and e.get('inspected_public_notice_ref')==notice_ref]
    if len(events)!=1 or q.get('statement_event_ref')!=stable_id('objective',{'world':world['id'],'summary':{**events[0],'own_care_time_statement_analyst_only':statement}}):fail()
    if q.get('statement_participation_ref')!=stable_id('participation',{'actor':a,'event':q['statement_event_ref'],'experience':q.get('statement_experience_ref'),'operation':'INSPECT'}):fail()
    if actors is not None:
        own=actors.get(a)
        if own is None or not _received_path(own,c['id'],'INSPECT'):fail()
        paths=[p for p in own.get('evidence_paths',[]) if p.get('event')==q['statement_event_ref'] and p.get('experience_ref')==q['statement_experience_ref'] and p.get('own_action')=='INSPECT' and c['id'] in p.get('received_cue_refs',[])]
        parts=[p for p in own.get('participation_history',[]) if p.get('id')==q['statement_participation_ref'] and p.get('event_ref')==q['statement_event_ref'] and p.get('experience_ref')==q['statement_experience_ref'] and p.get('experienced_clock')==t and p.get('own_status')=='PERFORMED' and c['id'] in p.get('received_cue_refs',[])]
        if len(paths)!=1 or len(parts)!=1:fail()
