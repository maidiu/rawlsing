"""SORACLE R12 — mediated efficacy without metaphysical 'independent power'.

World/analyst, operative history, and reflective self-understanding are
distinct epistemic levels.  A graded technical component is not a socially
self-originating capacity, material permission, right over an Other, motive,
or actor's conscious account. Learning rates are sourcefree heuristics, not
human science. Sparse individual scenes and long compressed practice periods
have different evidential precision.
"""
from math import exp
from .types import GRADE, stable_id

COMPONENTS=frozenset({'PRACTICE','SING','JOIN','MAKE_SPACE','SIGNAL',
                      'SPEAK','ASK','REPAIR','MAKE_OBJECT','WORK'})


def _fraction(x):
    if type(x) not in (int,float) or not 0 <= x <= 1:
        raise ValueError('INVALID_MODELED_PRACTICE_FRACTION')
    return float(x)


PREPROJECT_COMPONENTS=frozenset({'SIGNAL','PRACTICE'})

def preproject_exercise_basis(actor, operation, location, source_ref, as_of):
    """An actual earlier independently selected bodily exercise, not a project.

    Only sparse child practice of rudimentary operations is in this new lane.
    An externally requested operation, joint success, imagined scene or an
    aggregate receipt cannot supply its initial detailed historical anchor.
    """
    if (actor.get('role')!='child' or operation not in PREPROJECT_COMPONENTS
            or type(source_ref) is not str or type(as_of) is not int):
        return None
    matches=[r for r in actor.get('power_exercises',[])
             if r.get('id')==source_ref and r.get('actor')==actor.get('id')
             and r.get('operation')==operation
             and r.get('encounter_location')==location
             and r.get('attempt_status_analyst_receipt')=='PERFORMED'
             and r.get('felt_attempt') is True
             and r.get('participation_configuration')=='NO_PERCEIVED_JOINT_PARTICIPATION'
             and r.get('actor_selected_preproject_exercise') is True
             and type(r.get('event_clock')) is int and r['event_clock']<=as_of]
    if len(matches)!=1:return None
    row=matches[0]
    paths=[p for p in actor.get('evidence_paths',[])
           if p.get('event')==row.get('event_ref')
           and p.get('experience_ref')==row.get('experience_ref')
           and p.get('own_action')==operation
           and p.get('practical_option_ref')==row.get('preproject_option_ref')
           and type(p.get('practical_option_ref')) is str
           and not p.get('selected_project_refs')
           and not p.get('provisional_end_trial_ref_analytic_only')]
    return row if len(paths)==1 else None


def prior_unpurposed_bodily_exploration(actor,location,as_of):
    """A still available bodily operation need not acquire a project.

    This reader is intentionally local and actor-owned. Reuse the actual
    independent preproject-exercise witness; no dose, purpose, event,
    skill, joint intent or worldly permission is added by this read.
    """
    rows=[]
    if actor.get('role')!='child' or type(as_of) is not int:return None
    for row in actor.get('power_exercises',[]):
        if row.get('operation')!='PRACTICE':continue
        basis=preproject_exercise_basis(actor,'PRACTICE',location,row.get('id'),as_of)
        if basis is None:continue
        # A body record alone is not the personally performed course.
        from .historical_formation import _receiving_exercise
        ep=_receiving_exercise(actor,basis.get('event_ref'),basis.get('experience_ref'))
        if (not ep or ep.get('actor_felt_attempt')!='PRACTICE' or ep.get('location')!=location
                or ep.get('clock')!=basis.get('event_clock') or ep.get('selected_project_refs')!=[]
                or ep.get('selected_addressed_party_ref') is not None):continue
        rows.append((basis,ep))
    if not rows:return None
    basis,ep=max(rows,key=lambda p:(p[0]['event_clock'],p[0]['id']))
    return {'exercise_ref':basis['id'],'episode_ref':ep['id'],'event_ref':ep['event_ref'],
            'experience_ref':ep['experience_ref'],'location':location,
            'not_a_motive_or_new_means_or_world_permission':True}


def preproject_vocal_basis(actor, location, as_of):
    """Earlier actually initiated signal + qualified ordinary participation.
    This is not an acquired desire to communicate, a word, or an Other's consent.
    """
    rows=[]
    for row in actor.get('practice_exposures',[]):
        if (row.get('actor')==actor.get('id') and row.get('operation')=='SIGNAL'
                and row.get('location')==location
                and row.get('grade')=='SOURCEFREE_CONDITIONED_AGGREGATE_PRACTICE'
                and type(row.get('modeled_practice_hours')) in (int,float)
                and 0<row['modeled_practice_hours']<=3650*16
                and type(row.get('end_clock')) is int and row['end_clock']<=as_of):
            prior=preproject_exercise_basis(actor,'SIGNAL',location,
                row.get('preproject_exercise_ref'),row.get('start_clock'))
            if prior is not None and prior['event_ref']==row.get('anchor_actual_event_ref'):
                rows.append(row)
    return max(rows,key=lambda r:(r['end_clock'],r['id'])) if rows else None


def projected_preproject_practice(world,actor):
    """Current read of the child's actually settled ordinary practice.

    Keep ledger receipts unchanged. Non-preproject and fictional adult
    practice retain their incumbent readers. A local receipt alone cannot
    open a new bodily or vocal opportunity; exact earlier own exercise
    and the separately settled material period must both stand.
    """
    rows=actor.get('practice_exposures',[])
    if actor.get('role')!='child':return {'rows':list(rows),'qualified_refs':[]}
    from collections import Counter
    counts=Counter(q.get('id') for q in rows if type(q.get('id')) is str)
    kept=[];refs=[]
    for row in rows:
        if not row.get('preproject_exercise_ref'):
            kept.append(row);continue
        ref=row.get('id');op=row.get('operation');site=row.get('location')
        if type(ref) is not str or counts[ref]!=1:continue
        anchor=preproject_exercise_basis(actor,op,site,row.get('preproject_exercise_ref'),row.get('start_clock'))
        if (not anchor or anchor.get('event_ref')!=row.get('anchor_actual_event_ref')
                or anchor.get('experience_ref')!=row.get('anchor_actual_experience_ref')):continue
        if settled_aggregate_practice_witness(world,actor,ref) is None:continue
        kept.append(row);refs.append(ref)
    return {'rows':kept,'qualified_refs':sorted(refs)}


def preproject_motor_readiness(actor):
    """Separate coarse modeled dose from counted, actually performed events.

    Provisional ceiling: 30 modeled hours -> at most .024 motor floor. No
    language, remembered episodes, purpose, independent mastery or future
    support. Use cumulative hours, not number of period partitions.
    """
    total=0.0
    seen=set()
    for row in actor.get('practice_exposures',[]):
        if row.get('operation')!='PRACTICE' or not row.get('preproject_exercise_ref'):
            continue
        ref=row.get('id')
        hours=row.get('modeled_practice_hours')
        if (type(ref) is not str or ref in seen or type(hours) not in (int,float)
                or not 0<hours<=3650*16 or row.get('actor')!=actor.get('id')
                or row.get('grade')!='SOURCEFREE_CONDITIONED_AGGREGATE_PRACTICE'
                or not preproject_exercise_basis(actor,'PRACTICE',row.get('location'),
                     row['preproject_exercise_ref'],row.get('start_clock'))):
            continue
        seen.add(ref)
        total+=hours
    return round(min(.024,total*.0008),5)


def qualified_project_exercise_basis(actor,project_ref,exercise_ref,operation,location,clock):
    """The ordinary continuation of an acquired, actually exercised course.
    Reuse the existing actor's project, lived exercise, and objective course.
    Narrow R67 vocal route; a project label or a trial alone is insufficient.
    """
    from .activity import ordinary_vocal_project_site
    if (operation!='SING' or type(project_ref) is not str
            or type(exercise_ref) is not str or type(clock) is not int):return None
    ps=[p for p in actor.get('projects',[]) if p.get('id')==project_ref
        and p.get('status','active')=='active' and operation in p.get('means',[])
        and p.get('ordinary_vocal_genesis_basis')
        and ordinary_vocal_project_site(actor,p,location,clock)]
    if len(ps)!=1:return None
    return _selected_project_exercise(actor,ps[0],exercise_ref,operation,location,clock)


def _selected_project_exercise(actor,p,exercise_ref,operation,location,clock):
    project_ref=p['id']
    rows=[e for e in actor.get('power_exercises',[])
          if e.get('id')==exercise_ref and e.get('actor')==actor['id']
          and e.get('operation')==operation and e.get('encounter_location')==location
          and e.get('attempt_status_analyst_receipt')=='PERFORMED'
          and e.get('felt_attempt') is True
          and e.get('participation_configuration')=='NO_PERCEIVED_JOINT_PARTICIPATION'
          and type(e.get('event_clock')) is int and e['event_clock']<=clock]
    if len(rows)!=1:return None
    e=rows[0]
    paths=[q for q in actor.get('evidence_paths',[]) if q.get('event')==e.get('event_ref')
           and q.get('experience_ref')==e.get('experience_ref') and q.get('own_action')==operation
           and q.get('selected_project_refs')==[project_ref]
           and type(q.get('practical_option_ref')) is str
           and not q.get('provisional_end_trial_ref_analytic_only')]
    courses=[q for q in p.get('operational_history',[]) if q.get('event')==e.get('event_ref')
             and q.get('project')==project_ref and q.get('operation')==operation
             and q.get('performed_status')=='PERFORMED' and q.get('selected_at_actor_attempt') is True
             and q.get('intent_attribution')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE']
    return e if len(paths)==len(courses)==1 else None


def _lived_solo_project_anchor(actor, process, start_clock, *, world=None, _defer_ancestry=False):
    """Qualify the admitted source's own exercise, not a fresh episode.

    Called only after ordinary-life source, election and support settlement.
    Preserve R67 and exact typed PRACTICE/SING history. The private
    deferred ancestry mode is used ONLY by the iterative settled-world
    reader, which separately qualifies every earlier source before return.
    """
    from .routine_sources import LIVED_CLASS
    c=process.get('source_registry_confirmation') or {}
    op=process.get('operation');site=process.get('location')
    ref=process.get('source_ref');pid=process.get('routine_project_ref')
    if (c.get('source_grade')!=LIVED_CLASS or c.get('source_ref')!=ref
            or process.get('mode')!='SOLO_COMPONENT_PRACTICE'
            or op not in ('SING','PRACTICE') or type(pid) is not str or not pid
            or process.get('actor')!=actor.get('id')):return None
    projects=[p for p in actor.get('projects',[]) if p.get('id')==pid]
    if len(projects)!=1:return None
    rows=[r for r in projects[0].get('recurrent_routines',[]) if r.get('id')==ref]
    if len(rows)!=1:return None
    r=rows[0];basis=r.get('basis') or {};ex=basis.get('exercises') or []
    scope={'actor':actor['id'],'project_ref':pid,'operation':op,'location':site}
    if (r.get('grade')!=LIVED_CLASS or r.get('coactivity_partner') or r.get('coactivity_group')
            or r.get('admitted_clock')!=c.get('source_recorded_at')
            or not all(r.get(k)==v and basis.get(k)==v for k,v in scope.items())
            or len(ex)!=3 or len({x.get('event_ref') for x in ex})!=3
            or any(not all(x.get(k)==v for k,v in scope.items()) or x.get('coactivity_partner') or x.get('coactivity_group') for x in ex)):
        return None
    a=ex[-1]
    if (a.get('event_ref')!=basis.get('admission_event_ref') or a.get('clock')!=r.get('admitted_clock')
            or type(a.get('clock')) is not int or a['clock']>start_clock):return None
    paths=[q for q in actor.get('evidence_paths',[]) if q.get('event')==a['event_ref']
           and q.get('experience_ref')==a.get('experience_ref') and q.get('routine_exercise_analytic_only')==a]
    if len(paths)!=1:return None
    anchors=[q for q in actor.get('power_exercises',[]) if q.get('event_ref')==a['event_ref']
             and q.get('experience_ref')==a.get('experience_ref') and q.get('event_clock')==a['clock']]
    if len(anchors)!=1:return None
    anchor=qualified_project_exercise_basis(actor,pid,anchors[0].get('id'),op,site,start_clock)
    ancestry=None
    if anchor is None and world is not None:
        from .ordinary_course_formation import ordinary_project_local_history_basis,ordinary_course_world_standing
        p=projects[0]
        # The undertaking stood before the actual selected anchor act, not
        # retroactively at its own exploratory trial.
        ancestry=ordinary_project_local_history_basis(actor,p,site,a['clock']-1)
        if ancestry and (_defer_ancestry or ordinary_course_world_standing(world,actor,ancestry)):
            anchor=_selected_project_exercise(actor,p,anchors[0].get('id'),op,site,start_clock)
    return (pid,anchor,ancestry) if anchor is not None else None


def conserve_compressed_practice(actor, process, start_clock, days, *, world=None):
    """Bounded *aggregate* participation, never fictitious single events.

    A qualifying process is explicitly sourced, actor-specific, site-specific,
    tied to an actual active project. Merely advancing time doesn't cause
    learning or automatically obtain help, goods, or a right to participate.
    """
    if type(process) is not dict or process.get('kind')!='QUALIFIED_ROUTINE_PRACTICE':
        return None
    if process.get('actor')!=actor.get('id'):
        return None
    op=process.get('operation')
    place=process.get('location')
    source=process.get('source_ref')
    if op not in COMPONENTS or type(place) is not str or not place:
        raise ValueError('ROUTINE_UNKNOWN_COMPONENT_OR_SITE')
    if type(source) is not str or not source:
        raise ValueError('ROUTINE_MISSING_SOURCE')
    if type(days) is not int or not 1<=days<=3650:
        raise ValueError('ROUTINE_INVALID_DURATION')
    fraction=_fraction(process.get('provisional_exposure_fraction'))
    mode=process.get('mode','ARRANGEMENT_UNRESOLVED')
    if mode not in ('SOLO_COMPONENT_PRACTICE','ASSISTED_COMPONENT_PRACTICE',
                    'ARRANGEMENT_UNRESOLVED','RECIPROCAL_COMPONENT_PRACTICE','PLURAL_COMPONENT_PRACTICE'):
        raise ValueError('ROUTINE_UNQUALIFIED_SUPPORT')
    if mode=='RECIPROCAL_COMPONENT_PRACTICE' and not (process.get('reciprocal_routine_pair_ref') and process.get('matched_counterpart_source_ref')):
        raise ValueError('ROUTINE_UNMATCHED_RECIPROCAL_EXPOSURE')
    if mode=='PLURAL_COMPONENT_PRACTICE' and not (process.get('plural_routine_group_ref')
            and len(process.get('matched_group_source_refs',[]))>=2):
        raise ValueError('ROUTINE_UNMATCHED_PLURAL_EXPOSURE')
    if place!=actor.get('location'):
        return None
    prior_ref=process.get('preproject_exercise_ref')
    prior=None
    project_ref=process.get('practice_project_ref')
    project_exercise_ref=process.get('project_exercise_ref')
    project_exercise=None
    if project_ref is not None:
        confirmation=process.get('source_registry_confirmation') or {}
        if (prior_ref is not None or confirmation.get('practice_project_ref')!=project_ref
                or confirmation.get('project_exercise_ref')!=project_exercise_ref
                or confirmation.get('practice_operation')!=op
                or confirmation.get('source_ref')!=source or mode!='SOLO_COMPONENT_PRACTICE'):
            raise ValueError('PROJECT_ROUTINE_SOURCE_MISMATCH')
        project_exercise=qualified_project_exercise_basis(actor,project_ref,project_exercise_ref,op,place,start_clock)
        if project_exercise is None:raise ValueError('PROJECT_ROUTINE_NO_ACTUAL_SELECTED_EXERCISE')
        if fraction==0:return None
    elif prior_ref is not None:
        confirmation=process.get('source_registry_confirmation') or {}
        if (confirmation.get('preproject_exercise_ref')!=prior_ref
                or confirmation.get('practice_operation')!=op
                or confirmation.get('source_ref')!=source
                or mode!='SOLO_COMPONENT_PRACTICE'):
            raise ValueError('PREPROJECT_ROUTINE_SOURCE_MISMATCH')
        prior=preproject_exercise_basis(actor,op,place,prior_ref,start_clock)
        if prior is None:raise ValueError('PREPROJECT_ROUTINE_NO_ACTUAL_OWN_EXERCISE')
        if fraction==0:return None
    elif not any(p.get('status','active')=='active' and op in p.get('means',[])
                 for p in actor.get('projects',[])):
        return None
    ref=stable_id('qualified_aggregate_practice',{
        'actor':actor['id'],'source':source,'operation':op,
        'start':start_clock,'days':days,'fraction':fraction,'mode':mode,
        **({'preproject_exercise_ref':prior_ref} if prior is not None else {}),
        **({'practice_project_ref':project_ref,'project_exercise_ref':project_exercise_ref}
           if project_exercise is not None else {})})
    records=actor.setdefault('practice_exposures',[])
    if any(e.get('id')==ref for e in records):
        return {'id':ref,'already_recorded':True}
    record={
        'id':ref,'actor':actor['id'],'operation':op,
        'location':place,'source_ref':source,
        'start_clock':start_clock,'end_clock':start_clock+days,
        'modeled_participation_days':round(days*fraction,3),
        'support_configuration':mode,
        **({'reciprocal_routine_pair_ref':process['reciprocal_routine_pair_ref']}
           if mode=='RECIPROCAL_COMPONENT_PRACTICE' else {}),
        **({'plural_routine_group_ref':process['plural_routine_group_ref']}
           if mode=='PLURAL_COMPONENT_PRACTICE' else {}),
        'no_claim_all_days_successful':True,
        'individual_microevents_not_invented':True,
        'other_contributions_not_automatically_authorized':True,
        'not_a_conscious_account':True,
        'grade':'SOURCEFREE_CONDITIONED_AGGREGATE_PRACTICE',
    }
    if prior is not None:
        record.update({'preproject_exercise_ref':prior_ref,
            'anchor_actual_event_ref':prior['event_ref'],
            'anchor_actual_experience_ref':prior['experience_ref'],
            'modeled_practice_hours':round(days*fraction*process['hours_per_active_day'],5),
            'no_acquired_project_required_or_created':True})
    if project_exercise is not None:
        record.update({'practice_project_ref':project_ref,'project_exercise_ref':project_exercise_ref,
            'anchor_actual_event_ref':project_exercise['event_ref'],
            'anchor_actual_experience_ref':project_exercise['experience_ref'],
            'modeled_practice_hours':round(days*fraction*process['hours_per_active_day'],5),
            'not_daily_project_selection_or_motive_fulfillment':True})
    # Preserve the existing native receipt ID and existing allocator semantics.
    # Only enrich this *newly settled* positive receipt with the already
    # qualified own exercise. No world process, project load or dose changes.
    if prior is None and project_exercise is None and fraction>0:
        native=_lived_solo_project_anchor(actor,process,start_clock,world=world)
        if native is not None:
            pid,anchor,_=native
            record.update({'practice_project_ref':pid,'project_exercise_ref':anchor['id'],
                'anchor_actual_event_ref':anchor['event_ref'],
                'anchor_actual_experience_ref':anchor['experience_ref'],
                'modeled_practice_hours':round(days*fraction*process['hours_per_active_day'],5),
                'not_daily_project_selection_or_motive_fulfillment':True,
                'native_admitted_routine_anchor_ref':source})
    records.append(record)
    return record


def situated_component_efficacy(actor,operation,location):
    """One operation in one setting; separate modeled level and uncertainty.

    A high-resolution PERFORMED scene indicates participation, not measured
    success quality. Aggregates can generate meaningful provisional competence
    without producing an impossible number of precise observed events.
    """
    if operation not in COMPONENTS:
        return {'operation':operation,'component_facility':'NOT_MODELED',
                'not_a_global_mastery_claim':True,'grade':GRADE}
    episodes=[e for e in actor.get('power_exercises',[])
              if isinstance(e,dict) and e.get('operation')==operation
              and e.get('encounter_location')==location
              and e.get('attempt_status_analyst_receipt')=='PERFORMED']
    solo=[e for e in episodes if e.get('participation_configuration')==
          'NO_PERCEIVED_JOINT_PARTICIPATION']
    joint=[e for e in episodes if e.get('participation_configuration')==
           'PERCEIVED_JOINT_PARTICIPATION']
    historical=[x for x in actor.get('practice_exposures',[])
                if isinstance(x,dict) and x.get('operation')==operation
                and x.get('location')==location and x.get('source_ref')]
    def days(mode):
        return sum(x.get('modeled_participation_days',0) for x in historical
                   if x.get('support_configuration')==mode)
    # This is a sourcefree programming policy, not a measured learning law.
    dose=(len(solo)+.35*len(joint)
          +.08*days('SOLO_COMPONENT_PRACTICE')
          +.025*(days('ASSISTED_COMPONENT_PRACTICE')+days('RECIPROCAL_COMPONENT_PRACTICE')+days('PLURAL_COMPONENT_PRACTICE'))
          +.008*days('ARRANGEMENT_UNRESOLVED'))
    estimate=round(.12+.70*(1-exp(-dose/14)),4)
    # In particular, 1,000 compressed opportunities are NOT 1,000 witnessed
    # successes. Keep interval width comparatively large for low-resolution
    # historical evidence, even when estimated facility increases.
    precision=.12+.48*(1-exp(-len(episodes)/16))+.10*(
        1-exp(-len(historical)/5))
    width=.5*(1-precision)
    return {
        'operation':operation,'location':location,
        'technical_component_facility_estimate':estimate,
        'epistemic_range':[round(max(0,estimate-width),4),
                           round(min(1,estimate+width),4)],
        'actual_participation_events':len(episodes),
        'same_site_solo_component_events':len(solo),
        'same_site_joint_component_events':len(joint),
        'qualified_compressed_practice_periods':len(historical),
        'provisional_exposure_dose':round(dose,4),
        'source_world_event_refs':[x['event_ref'] for x in episodes[-24:]],
        'source_aggregate_refs':[x['id'] for x in historical[-24:]],
        'mastery_not_an_individual_global_scalar':True,
        'practical_competence_not_socially_self_originating':True,
        'facility_not_objective_permission':True,
        'facility_not_others_consent_or_love':True,
        'facility_not_actor_self_understanding':True,
        'PERFORMED_not_quality_measurement':True,
        'grade':GRADE,
    }


def objective_arrangement(actor, world, operation, location,
                          *, actual_other_participants=()):
    """Objective access and independently issued cooperation are distinct."""
    site=world.get('sites',{}).get(location,{})
    admitted=site.get('admitted',[])
    granted=site.get('material_use_grants',[])
    if not isinstance(admitted,list) or not isinstance(granted,list):
        raise ValueError('UNQUALIFIED_WORLD_PERMISSION_REGISTER')
    controller=site.get('controller')
    return {
        'actor':actor['id'],'operation':operation,'location':location,
        'situated_component':situated_component_efficacy(
            actor,operation,location),
        'site_access':site.get('access')=='public' or actor['id'] in admitted,
        'material_command':controller in (None,actor['id'])
                            or actor['id'] in granted,
        'actual_other_contributors':sorted(set(actual_other_participants)),
        'other_participation_never_implied_by_actor_skill':True,
        'control_over_others_conduct':'SEPARATE_WORLD_RELATION',
        'capacity_to_mobilize_others':'SEPARATE_HISTORICAL_RELATION',
        'actor_own_understanding':'NOT_ESTABLISHED',
        'independent_power_as_metaphysical_category':'REJECTED',
        'grade':GRADE,
    }


def seed_fictional_adult_training(actor, proposals, *, source_grade):
    """History-rich adult entrance without invented individual success scenes.

    A hypothetical adult may have practiced thousands of occasions during
    decades not individually simulated. A provider must propose plausible
    bounded periods; it may NOT convert survey answer positions into skill
    proofs. The result is constitutive *fictional* backfill with large
    uncertainty, not measured respondent development or a memory the actor
    can consciously recount.
    """
    if actor.get('role')!='adult' or type(proposals) is not list:
        raise ValueError('ADULT_PRACTICE_BACKFILL_UNQUALIFIED')
    if len(proposals)>64:
        raise ValueError('ADULT_PRACTICE_BACKFILL_TOO_MANY_PERIODS')
    rows=[]
    for index,p in enumerate(proposals):
        if type(p) is not dict:
            raise ValueError('ADULT_PRACTICE_BACKFILL_NOT_STRUCTURED')
        op=p.get('operation')
        place=p.get('location')
        duration=p.get('duration_days')
        period=p.get('past_period_ref')
        if op not in COMPONENTS or type(place) is not str or not place:
            raise ValueError('ADULT_PRACTICE_BACKFILL_UNKNOWN_COMPONENT')
        if type(duration) is not int or not 0<=duration<=actor['age_days']:
            raise ValueError('ADULT_PRACTICE_BACKFILL_IMPOSSIBLE_DURATION')
        if type(period) is not str or not period:
            raise ValueError('ADULT_PRACTICE_BACKFILL_NO_PERIOD_SOURCE')
        fraction=_fraction(p.get('participation_fraction'))
        mode=p.get('support_configuration','ARRANGEMENT_UNRESOLVED')
        if mode not in ('SOLO_COMPONENT_PRACTICE',
                        'ASSISTED_COMPONENT_PRACTICE',
                        'ARRANGEMENT_UNRESOLVED'):
            raise ValueError('ADULT_PRACTICE_BACKFILL_UNKNOWN_ARRANGEMENT')
        ident=stable_id('fictional_adult_practice',{
            'actor':actor['id'],'index':index,'period':period,
            'component':op,'place':place,'duration':duration,
            'fraction':fraction,'mode':mode})
        if any(x.get('id')==ident for x in actor.get('practice_exposures',[])):
            raise ValueError('ADULT_PRACTICE_BACKFILL_DUPLICATE')
        row={
            'id':ident,'actor':actor['id'],'operation':op,
            'location':place,
            'source_ref':'FICTIONAL_HISTORICAL_ABDUCTION:'+period,
            'modeled_participation_days':round(duration*fraction,3),
            'support_configuration':mode,
            'estimated_period_length_days':duration,
            'actual_individual_events':'NOT_RECONSTRUCTED',
            'adult_skill_is_not_measured_from_survey':True,
            'does_not_grant_permission_or_supporter_consent':True,
            'does_not_force_self_knowledge':True,
            'historical_source_grade':source_grade,
            'grade':'SOURCEFREE_UNDERIDENTIFIED_ADULT_BACKFILL',
        }
        actor.setdefault('practice_exposures',[]).append(row)
        rows.append(row)
    return rows


def _settled_aggregate_practice_local(world,actor,practice_ref):
    """Private one-hop material and local anchor read; ancestry MUST be qualified by caller."""
    from .routine_sources import verify_qualified_period_envelope
    from .period_reserve import claim_key
    from .ordinary_life import _nutrition_coverage, actor_local_period_basis
    from math import isfinite
    def one(rows):return rows[0] if len(rows)==1 else None
    try:
        aid=actor['id']
        q=one([q for q in actor.get('practice_exposures',[]) if q.get('id')==practice_ref])
        if (not q or q.get('actor')!=aid or q.get('grade')!='SOURCEFREE_CONDITIONED_AGGREGATE_PRACTICE'
                or q.get('individual_microevents_not_invented') is not True
                or q.get('support_configuration')!='SOLO_COMPONENT_PRACTICE'):return None
        start,end=q.get('start_clock'),q.get('end_clock');source=q.get('source_ref')
        if type(start) is not int or type(end) is not int or not start<end<=world['clock']:return None
        periods=[p for p in world.get('historical_periods',[]) if any(d.get('actual_practice_exposure_ref')==practice_ref
                  for d in p.get('supported_practice_doses',[]))]
        p=one(periods)
        if (not p or (p.get('start'),p.get('end'))!=(start,end) or p.get('resolution')!='AGGREGATE_MODELED'
                or p.get('qualified_aggregate_practice_refs',[]).count(practice_ref)!=1):return None
        d=one([d for d in p.get('supported_practice_doses',[]) if d.get('actual_practice_exposure_ref')==practice_ref])
        if (not d or d.get('id')!=q.get('supported_period_practice_ref')
                or d.get('id')!=stable_id('supported_period_practice',{k:v for k,v in d.items() if k not in ('id','actual_practice_exposure_ref')})
                or (d.get('actor'),d.get('source_ref'),d.get('operation'),d.get('start_clock'),d.get('end_clock'))!=(aid,source,q.get('operation'),start,end)
                or d.get('no_individual_practice_events_or_competence_inferred') is not True):return None
        allocation=one([a for a in world.get('historical_time_allocations',[]) if a.get('id')==p.get('qualified_material_time_allocation_ref')])
        if (not allocation or (allocation.get('start_clock'),allocation.get('end_clock'))!=(start,end)
                or allocation.get('supported_practice_doses')!=p.get('supported_practice_doses')):return None
        process=one([r for r in p.get('processes',[]) if r.get('source_ref')==source and r.get('actor')==aid])
        if (not process or process.get('kind')!='QUALIFIED_ROUTINE_PRACTICE'
                or (process.get('location'),process.get('operation'),process.get('mode'))!=(q.get('location'),q.get('operation'),q.get('support_configuration'))):return None
        # The period owner adds election evidence after registry confirmation.
        # Requalify it separately before reconstructing the original envelope.
        from .release_course_election import validate_ordinary_own_election
        validate_ordinary_own_election(world,process,start,end-start)
        confirmation=verify_qualified_period_envelope(world,{k:v for k,v in process.items() if k not in (
            'source_registry_confirmation','ordinary_own_course_option_ref','ordinary_own_course_election_basis')},start,end-start)
        if confirmation!=process.get('source_registry_confirmation'):return None
        ancestry=None
        if q.get('native_admitted_routine_anchor_ref') is not None:
            # AG100 deliberately enriches the receipt, not the settled world process.
            anchor=_lived_solo_project_anchor(actor,process,start,world=world,_defer_ancestry=True)
            if (q['native_admitted_routine_anchor_ref']!=source or not anchor
                    or (q.get('practice_project_ref'),q.get('project_exercise_ref'))!=(anchor[0],anchor[1]['id'])
                    or q.get('preproject_exercise_ref') is not None):return None
            ancestry=anchor[2]
        elif any(process.get(k)!=q.get(k) for k in ('preproject_exercise_ref','practice_project_ref','project_exercise_ref')):return None
        fraction=d.get('supported_exposure_fraction');nominal=d.get('source_qualified_exposure_fraction');hours=process.get('hours_per_active_day')
        if (any(type(x) not in (int,float) or not isfinite(x) for x in (fraction,nominal,hours))
                or not 0<fraction<=nominal<=1 or not 0<hours<=16
                or nominal!=process.get('provisional_exposure_fraction')
                or q.get('supported_exposure_fraction')!=fraction or q.get('source_qualified_exposure_fraction')!=nominal
                or d.get('supported_hours')!=round((end-start)*fraction*hours,5) or d['supported_hours']<=0
                or d.get('source_qualified_hours')!=round((end-start)*nominal*hours,5)
                or q.get('modeled_practice_hours')!=d['supported_hours']
                or q.get('modeled_participation_days')!=round((end-start)*fraction,3)):return None
        claim=one([c for c in allocation.get('simultaneous_body_reserve_claims',[]) if c.get('id')==d.get('own_reserve_claim_ref')])
        if (not claim or claim.get('id')!=claim_key(process) or claim.get('actor')!=aid or claim.get('source_ref')!=source
                or claim.get('kind')!='QUALIFIED_ROUTINE_PRACTICE' or d.get('required_reserve_claim_refs')!=[claim['id']]
                or type(claim.get('reserve_coverage')) not in (int,float) or not 0<claim['reserve_coverage']<=1):return None
        coverage=min(claim['reserve_coverage'],_nutrition_coverage(d.get('required_nutrition_support',[]),[aid],world,allocation,start,end-start))
        if fraction!=nominal*coverage:return None
        course=None
        if any(r.get('actor')==aid for r in p.get('actor_lived_courses',[])):
            local=actor_local_period_basis(world,actor,p['id'])
            if not local or practice_ref not in local.get('qualified_personal_aggregate_receipt_refs',[]):return None
            course=local['course_ref']
        return ({'period_ref':p['id'],'allocation_ref':allocation['id'],'practice_ref':practice_ref,'dose_ref':d['id'],
                **({'actor_lived_course_ref':course} if course else {}),'not_daily_occurrences_or_actor_causal_knowledge':True},q,ancestry)
    except (KeyError,ValueError,TypeError,ArithmeticError):return None



def settled_aggregate_practice_witness(world,actor,practice_ref):
    """Existing world-backed practice witness with strictly earlier native ancestry.

    Follow only the one actually admitted parent source, never every earlier
    exposure or every possible end. Validate each exact wire and settled
    period; cycles, duplicates and nondecreasing clocks fail closed. No
    recursion, persistent memo, invented biography or rewritten receipt.
    """
    from .ordinary_course_formation import _practice_source_from_witness,ordinary_course_world_standing,FORMED_SOURCE,intervening_other_world_standing
    try:
        root=None;seen=set();expected=None;successor_start=None
        while True:
            if type(practice_ref) is not str or practice_ref in seen:return None
            seen.add(practice_ref)
            local=_settled_aggregate_practice_local(world,actor,practice_ref)
            if not local:return None
            witness,receipt,ancestry=local
            if expected is not None and (_practice_source_from_witness(receipt,witness)!=expected
                    or receipt['end_clock']>=successor_start):return None
            if root is None:root=witness
            if ancestry is None:return root
            if not intervening_other_world_standing(world,ancestry):return None
            source=ancestry['source']
            if source.get('source_kind') in ('PERSONALLY_LIVED_DROP_IN',FORMED_SOURCE):
                return root if ordinary_course_world_standing(world,actor,ancestry) else None
            if source.get('source_kind') is not None:return None
            # Local typed takeup already establishes origin < trial < own
            # later act < selected routine anchor <= this settled interval.
            if not source['end_clock']<ancestry['origin_clock']<receipt['start_clock']:return None
            expected=source;successor_start=receipt['start_clock'];practice_ref=source['practice_ref']
    except (KeyError,ValueError,TypeError,ArithmeticError):return None
