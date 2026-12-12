"""Low-cost historical density with **no fictitious microevent receipts**."""
import math
from .types import stable_id, GRADE, copy, digest
from .organism import mature
from .material_objects import advance_material_wear
from .mediated_efficacy import conserve_compressed_practice
from .historical_social_reproduction import (
    qualify_period_allocation, apply_period_allocation)
from .period_reserve import claim_key, supporter_claim_key
from .material_conjunction import (NUTRITION_SUPPORT_GRADE, validate_practice_nutrition_model,
    practice_nutrition_model, reproduction_settlement_limits)
COARSE_NUTRITION_DECAY_PER_DAY=.0008


GESTATIONAL_BODY_KEYS=('nutrition','rest','comfort','pain','illness')
GESTATIONAL_GRADE='SOURCEFREE_ACTUAL_MODELED_MATERNAL_CONDITIONS'


def _body_boundary(actor,keys=GESTATIONAL_BODY_KEYS):
    out={k:actor['body'][k] for k in keys}
    if any(type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=1 for v in out.values()):
        raise ValueError('ORDINARY_INVALID_BODY_BOUNDARY')
    return out


def gestational_opening(world,actors,end):
    """Existing family premise, not biological diagnosis or a fetal psyche."""
    family=world.get('family_genesis',{})
    if family.get('stage')!='CONCEPTION_ADMITTED':return None
    path=family['selected_pathway'];start=world['clock'];mother=path['mother']
    if not path['conception_clock']<=start<end<=path['birth_clock']:
        raise ValueError('GESTATIONAL_PERIOD_CROSSES_FAMILY_BOUNDARY')
    if (family['conception']['clock']!=path['conception_clock'] or mother not in actors
            or actors[mother]['role']!='adult' or path['child_id'] in actors
            or actors[mother]['location']!=world['positions'].get(mother)):
        raise ValueError('GESTATIONAL_MATERNAL_SOURCE_NOT_QUALIFIED')
    return {'mother':mother,'location':actors[mother]['location'],
        'family_source_digest':family['source_digest'],'conception_ref':family['conception']['id'],
        'start_clock':start,'end_clock':end,'body_before':_body_boundary(actors[mother])}


def conserve_gestational_interval(world,actors,period,allocation,opening):
    """Attach actual endpoints to the incumbent period, not a separate ledger.

    Maternal nutritional, reserve and bodily state can differ through actual
    material life. No assumed intra-interval order, fetal experience, transfer
    coefficient, developmental impairment or psychological meaning.
    """
    if opening is None:return
    mother=opening['mother']
    if (opening['start_clock']!=period['start'] or opening['end_clock']!=period['end']
            or allocation['id']!=period['qualified_material_time_allocation_ref']
            or actors[mother]['location']!=opening['location']):
        raise ValueError('GESTATIONAL_PERIOD_SOURCE_MISMATCH')
    row={**copy(opening),'period_ref':period['id'],'allocation_ref':allocation['id'],
        'body_after':_body_boundary(actors[mother]),'grade':GESTATIONAL_GRADE,
        'intra_interval_order':'UNMODELED','fetal_bodily_effect':'NOT_MODELED',
        'not_fetal_psychological_experience':True}
    row['id']=stable_id('gestational_body_interval',row)
    period['gestational_body_interval']=row


GESTATIONAL_BEAT_GRADE='SOURCEFREE_ACTUAL_MATERNAL_BODY_TRANSITION'


def _gestational_public_source(world,actual,actor_id):
    if (type(actual) is not dict or actual.get('actor')!=actor_id
            or type(actual.get('primary_occurrence_cue_ref')) is not str):
        raise ValueError('GESTATIONAL_BEAT_ACTUAL_SOURCE_MISMATCH')
    ref=actual['primary_occurrence_cue_ref']
    matches=[q for q in world.get('public_history',[]) if q.get('primary_occurrence_cue_ref')==ref]
    if (len(matches)!=1 or any(matches[0].get(k)!=actual.get(k)
            for k in ('clock','actor','action','status'))):
        raise ValueError('GESTATIONAL_BEAT_PUBLIC_SOURCE_MISMATCH')
    return ref


def gestational_beat_receipt(prior_world,world,mother_before,mother_after,actor_id,actual):
    """Ledger-owner derivation from actual states, never a model proposal.

    Nonmaternal events can change the mother's body without constituting
    her own action. Unaffected nonmaternal beats remain unmodeled.
    """
    family=prior_world.get('family_genesis',{})
    if family.get('stage')!='CONCEPTION_ADMITTED':return None
    path=family['selected_pathway'];mother=path['mother']
    start=prior_world['clock'];end=world['clock']
    if (end!=start+1 or not path['conception_clock']<=start<end<=path['birth_clock']
            or world.get('family_genesis')!=family):
        raise ValueError('GESTATIONAL_BEAT_BOUNDARY_MISMATCH')
    if (mother_before.get('id')!=mother or mother_after.get('id')!=mother
            or mother_before.get('role')!='adult' or mother_after.get('role')!='adult'
            or mother_before.get('location')!=prior_world['positions'].get(mother)
            or mother_after.get('location')!=world['positions'][mother]):
        raise ValueError('GESTATIONAL_BEAT_MATERNAL_SOURCE_MISMATCH')
    before=_body_boundary(mother_before);after=_body_boundary(mother_after)
    if actor_id!=mother and before==after:return None
    cue=_gestational_public_source(world,actual,actor_id)
    if actual['clock']!=end:raise ValueError('GESTATIONAL_BEAT_CLOCK_MISMATCH')
    row={'mother':mother,'family_source_digest':family['source_digest'],
        'conception_ref':family['conception']['id'],'start_clock':start,'end_clock':end,
        'location':mother_before['location'],'end_location':mother_after['location'],
        'body_before':before,'body_after':after,'actual_source_actor':actor_id,
        'primary_occurrence_cue_ref':cue,'actual_digest':digest(actual),
        'maternal_primary_activity':actor_id==mother,
        'maternal_subjective_participation_not_inferred':True,
        'not_fetal_psychological_experience':True,'fetal_bodily_effect':'NOT_MODELED',
        'grade':GESTATIONAL_BEAT_GRADE}
    row['id']=stable_id('gestational_body_beat',row)
    return row


def _gestational_ledger_rows(world,events,start,end,family):
    """Input must be the incumbent ledger's verified event stream."""
    rows=[]
    for event in events:
        envelope=event['envelope'];payload=envelope['payload']
        row=payload.get('gestational_body_beat')
        if row is None or event.get('world_id')!=world.get('id'):continue
        if row.get('family_source_digest')!=family['source_digest']:continue
        if row.get('end_clock',-1)<=start or row.get('start_clock',end)>=end:continue
        actual=payload.get('actual')
        if (event.get('kind')!='ACTOR_LIFE_TRANSITION' or envelope.get('kind')!=event['kind']
                or envelope.get('clock')!=event.get('clock') or envelope.get('actor')!=event.get('actor_id')
                or envelope.get('world')!=event['world_id']
                or row.get('end_clock')!=event['clock'] or row.get('start_clock')!=event['clock']-1
                or not start<=row['start_clock']<row['end_clock']<=end
                or row.get('mother')!=family['selected_pathway']['mother']
                or row.get('conception_ref')!=family['conception']['id']
                or row.get('actual_source_actor')!=event['actor_id']
                or row.get('maternal_primary_activity')!=(event['actor_id']==row['mother'])
                or row.get('primary_occurrence_cue_ref')!=_gestational_public_source(world,actual,event['actor_id'])
                or actual.get('clock')!=row['end_clock'] or row.get('actual_digest')!=digest(actual)
                or row.get('grade')!=GESTATIONAL_BEAT_GRADE
                or row.get('location') not in world['sites'] or row.get('end_location') not in world['sites']
                or row.get('maternal_subjective_participation_not_inferred') is not True
                or row.get('not_fetal_psychological_experience') is not True
                or row.get('fetal_bodily_effect')!='NOT_MODELED'
                or row.get('id')!=stable_id('gestational_body_beat',{k:v for k,v in row.items() if k!='id'})):
            raise ValueError('GESTATIONAL_BEAT_LEDGER_SOURCE_MISMATCH')
        for field in ('body_before','body_after'):
            if set(row[field])!=set(GESTATIONAL_BODY_KEYS):raise ValueError('GESTATIONAL_BEAT_INVALID_BODY_FIELDS')
            _body_boundary({'body':row[field]})
        if not row['maternal_primary_activity'] and row['body_before']==row['body_after']:
            raise ValueError('GESTATIONAL_BEAT_UNAFFECTED_OTHER')
        rows.append(copy(row))
    return rows


def gestational_course(world,ledger_events=()):
    """Read the actual family-bound modeled intervals and explicit gaps.

    Exact period/allocator/source standing is required. A missing historical
    interval is unknown, not a good or bad pregnancy or an uneventful day.
    The existing ledger authenticates the enclosing historical state; this
    reader additionally refuses contradictory source links.
    """
    family=world.get('family_genesis',{})
    if family.get('stage') not in ('CONCEPTION_ADMITTED','CHILD_BORN'):return None
    path=family['selected_pathway'];mother=path['mother']
    start=path['conception_clock'];end=min(world['clock'],path['birth_clock'])
    if end<start or family['conception']['clock']!=start:
        raise ValueError('GESTATIONAL_COURSE_INVALID_BOUNDARY')
    periods=world.get('historical_periods',[]);allocations=world.get('historical_time_allocations',[])
    rows=[];gaps=[];cursor=start
    for p in sorted(periods,key=lambda p:(p['start'],p['end'])):
        if p['end']<=start or p['start']>=end:continue
        if not start<=p['start']<p['end']<=end or p['start']<cursor:
            raise ValueError('GESTATIONAL_PERIOD_OVERLAP_OR_BOUNDARY')
        if p['start']>cursor:gaps.append([cursor,p['start']])
        row=p.get('gestational_body_interval')
        if row is None:gaps.append([p['start'],p['end']])
        else:
            exact=[a for a in allocations if a.get('id')==p['qualified_material_time_allocation_ref']]
            if (len(exact)!=1 or exact[0]['start_clock']!=p['start'] or exact[0]['end_clock']!=p['end']
                    or row.get('allocation_ref')!=exact[0]['id'] or row.get('period_ref')!=p['id']
                    or row.get('mother')!=mother or row.get('family_source_digest')!=family['source_digest']
                    or row.get('conception_ref')!=family['conception']['id']
                    or row.get('start_clock')!=p['start'] or row.get('end_clock')!=p['end']
                    or row.get('grade')!=GESTATIONAL_GRADE or row.get('location') not in world['sites']
                    or row.get('id')!=stable_id('gestational_body_interval',{k:v for k,v in row.items() if k!='id'})
                    or row.get('intra_interval_order')!='UNMODELED'
                    or row.get('fetal_bodily_effect')!='NOT_MODELED'
                    or row.get('not_fetal_psychological_experience') is not True):
                raise ValueError('GESTATIONAL_INTERVAL_SOURCE_MISMATCH')
            for field in ('body_before','body_after'):
                if set(row[field])!=set(GESTATIONAL_BODY_KEYS):raise ValueError('GESTATIONAL_INVALID_BODY_FIELDS')
                _body_boundary({'body':row[field]})
            rows.append(copy(row))
        cursor=p['end']
    if cursor<end:gaps.append([cursor,end])
    # The world clock includes detailed beats as well as aggregate passage.
    # Unknown gaps are measured in clock units, not asserted gestational days.
    covered=sum(x['end_clock']-x['start_clock'] for x in rows)
    detailed=_gestational_ledger_rows(world,ledger_events,start,end,family)
    if detailed:
        merged=sorted(rows+detailed,key=lambda q:(q['start_clock'],q['end_clock']))
        cursor=start;gaps=[]
        for q in merged:
            if q['start_clock']<cursor:raise ValueError('GESTATIONAL_DETAILED_PERIOD_OVERLAP')
            if q['start_clock']>cursor:gaps.append([cursor,q['start_clock']])
            cursor=q['end_clock']
        if cursor<end:gaps.append([cursor,end])
        rows=merged
    detailed_units=sum(q['end_clock']-q['start_clock'] for q in detailed)
    out={'mother':mother,'child':path['child_id'],'conception_ref':family['conception']['id'],
        'family_source_digest':family['source_digest'],'start_clock':start,'end_clock':end,
        'covered_period_clock_units':covered,'unmodeled_clock_units':end-start-covered-detailed_units,
        **({'covered_detailed_clock_units':detailed_units,'covered_clock_units':covered+detailed_units} if detailed else {}),
        'unknown_intervals':gaps,'interval_refs':[x['id'] for x in rows],
        'maternal_conditions':rows,'fetal_bodily_effect':'NOT_MODELED',
        'not_child_memory_or_psychological_formation':True,'grade':GESTATIONAL_GRADE}
    out['id']=stable_id('gestational_course',out)
    return out


LIVED_COURSE_POLICY='SOURCEFREE_ACTOR_ADDRESSED_PERIOD_R1'
# These are links to the existing material owners, not extra world events.
COURSE_EFFECT_OWNERS=(
    ('care_period_refs','reproductive_labor_periods',(('giver','CARE_GIVEN'),('recipient','CARE_RECEIVED'))),
    ('wage_period_refs','wage_labor_periods',(('worker','WAGE_WORK'),)),
    ('controllerless_stock_period_refs','controllerless_stock_periods',(('worker','STOCK_WORK'),)),
    ('material_feeding_period_refs','material_provisioning_periods',(('giver','PROVISION_GIVEN'),('recipient','PROVISION_RECEIVED'))),
    ('material_self_meal_period_refs','material_self_meal_periods',(('recipient','OWN_MEAL'),)),
    ('material_purchase_period_refs','material_purchase_periods',(('buyer','OWN_PURCHASE'),)),
    ('bodily_material_effect_refs','bodily_material_history',(('actor','BODILY_MATERIAL_EFFECT'),)),
)


def lived_course_opening(world,actors,gestation):
    """Explicitly modeled ordinary body/setting, not inferred awareness."""
    for site in world['sites'].values():
        if site.get('ordinary_lived_course') not in (None,LIVED_COURSE_POLICY):
            raise ValueError('INVALID_ORDINARY_LIVED_COURSE_POLICY')
    out={}
    for aid,a in actors.items():
        loc=world['positions'].get(aid)
        if world['sites'].get(loc,{}).get('ordinary_lived_course')!=LIVED_COURSE_POLICY and (
                gestation is None or gestation['mother']!=aid):continue
        if a['id']!=aid or a['location']!=loc:raise ValueError('LIVED_COURSE_OPENING_LOCATION_MISMATCH')
        out[aid]={'actor':aid,'location':loc,'body_before':_body_boundary(a)}
    return out


def _period_effect_rows(world,period,allocation,aid):
    """Source-bound effect references for this participant, analyst grade.

    The identity of a carer in these rows is objective, not the child's
    recognition of that person. Unfulfilled material claims are not care.
    """
    out=[]
    def add(row,roles):
        if row.get('start_clock')!=period['start'] or row.get('end_clock')!=period['end']:
            raise ValueError('LIVED_COURSE_EFFECT_INTERVAL_MISMATCH')
        for field,role in roles:
            if row.get(field)==aid:
                out.append({'role':role,'ref':row['id'],'digest':digest(row)})
    for field,owner,roles in COURSE_EFFECT_OWNERS:
        refs=period.get(field,[])
        if len(set(refs))!=len(refs) or refs!=allocation.get(field,[]):
            raise ValueError('LIVED_COURSE_ALLOCATION_REF_MISMATCH')
        # Scan once per owner, not once per reference; unrelated old records
        # are not duplicated into the compact period receipt.
        wanted=set(refs);found={}
        for row in world.get(owner,[]):
            if row.get('id') not in wanted:continue
            if row['id'] in found:raise ValueError('LIVED_COURSE_DUPLICATE_EFFECT')
            found[row['id']]=row
        if set(found)!=wanted:raise ValueError('LIVED_COURSE_EFFECT_MISSING')
        for ref in refs:add(found[ref],roles)
    recovery=allocation.get('rest_recovery_periods',[])
    if period.get('rest_recovery_refs',[])!=[r['id'] for r in recovery]:
        raise ValueError('LIVED_COURSE_REST_REF_MISMATCH')
    for row in recovery:add(row,(('actor','OWN_REST_RECOVERY'),))
    doses=period.get('supported_practice_doses',[])
    if doses!=allocation.get('supported_practice_doses',[]):raise ValueError('LIVED_COURSE_PRACTICE_DOSE_MISMATCH')
    for row in doses:add(row,(('actor','OWN_SUPPORTED_PRACTICE'),))
    return sorted(out,key=lambda q:(q['role'],q['ref']))


def _period_course_facts(world,period,allocation,aid,loc):
    if (allocation['id']!=period['qualified_material_time_allocation_ref']
            or allocation['start_clock']!=period['start'] or allocation['end_clock']!=period['end']):
        raise ValueError('LIVED_COURSE_ALLOCATION_INTERVAL_MISMATCH')
    own=[{'source_ref':p['source_ref'],'kind':p['kind'],
            'operation':p.get('operation'),'modeled_source_fraction':p['provisional_exposure_fraction'],
            'proposed_or_qualified_hours_per_active_day':p['hours_per_active_day']}
        for p in period['processes'] if type(p) is dict and p.get('actor')==aid
            and isinstance(p.get('kind'),str) and p['kind'].startswith('QUALIFIED_')]
    held=[{'source_ref':p['source_ref'],'kind':key}
        for key in ('structurally_withheld_processes','bodily_withheld_processes','situationally_withheld_processes')
        for p in allocation.get(key,[]) if p.get('actor')==aid]
    environments=[r['id'] for r in period.get('ordinary_environment_durations',[]) if r['site']==loc]
    return {'qualified_modeled_processes':own,'withheld_processes_not_experiences':held,
        'material_effects':_period_effect_rows(world,period,allocation,aid),
        'objective_environment_opportunity_refs':environments,
        'own_modeled_time_claim_hours_per_day':allocation['actor_hour_claims_per_day'].get(aid,0),
        'unmodeled_free_time_not_actual_rest':allocation['free_hours_per_day_after_modeled_claims'].get(aid),
        'individual_occurrences':'UNKNOWN_NOT_RENDERED',
        'sensory_access_and_personal_appraisal':'NOT_INFERRED',
        'temporal_order_inside_interval':'UNMODELED'}


def conserve_actor_period_courses(world,actors,period,allocation,opening):
    if not opening:return
    rows=[]
    for aid,prior in sorted(opening.items()):
        loc=prior['location']
        if actors[aid]['location']!=loc or world['positions'].get(aid)!=loc:
            raise ValueError('LIVED_COURSE_LOCATION_CHANGED_WITHOUT_SPLIT')
        row={**copy(prior),'period_ref':period['id'],'allocation_ref':allocation['id'],
            'start_clock':period['start'],'end_clock':period['end'],
            'body_after':_body_boundary(actors[aid]),
            **_period_course_facts(world,period,allocation,aid,loc),
            'grade':GRADE,'not_actor_conscious_history_or_formation':True}
        row['id']=stable_id('actor_lived_course',row);rows.append(row)
    period['actor_lived_courses']=rows


def resolve_actor_period_course(world,period_ref,aid):
    periods=[p for p in world.get('historical_periods',[]) if p['id']==period_ref]
    if len(periods)!=1:raise ValueError('LIVED_COURSE_PERIOD_NOT_UNIQUE')
    p=periods[0];rows=[r for r in p.get('actor_lived_courses',[]) if r['actor']==aid]
    if not rows:return None
    if len(rows)!=1:raise ValueError('LIVED_COURSE_ACTOR_NOT_UNIQUE')
    row=rows[0];alloc=[a for a in world.get('historical_time_allocations',[]) if a['id']==row['allocation_ref']]
    if (len(alloc)!=1 or row['period_ref']!=period_ref or row['start_clock']!=p['start']
            or row['end_clock']!=p['end'] or row['location'] not in world['sites']
            or row.get('grade')!=GRADE or row.get('not_actor_conscious_history_or_formation') is not True
            or row['id']!=stable_id('actor_lived_course',{k:v for k,v in row.items() if k!='id'})):
        raise ValueError('LIVED_COURSE_SOURCE_MISMATCH')
    for field in ('body_before','body_after'):
        if set(row[field])!=set(GESTATIONAL_BODY_KEYS):raise ValueError('LIVED_COURSE_BODY_FIELDS_MISMATCH')
        _body_boundary({'body':row[field]})
    facts=_period_course_facts(world,p,alloc[0],aid,row['location'])
    if any(row.get(k)!=v for k,v in facts.items()):raise ValueError('LIVED_COURSE_EFFECT_SOURCE_MISMATCH')
    return copy(row)


def qualified_actor_period_practice_refs(world,actor,period_ref,*,location=None):
    """The common exact actor receipt <-> actual settled world dose join.

    Usable for historical periods before the optional actor-course projection.
    Nothing in this reader establishes an individually lived episode or
    subjective meaning. The ledger authenticates the enclosing world history.
    """
    ps=[p for p in world.get('historical_periods',[]) if p['id']==period_ref]
    if len(ps)!=1:return []
    p=ps[0];start=p['start'];end=p['end'];aid=actor['id']
    allocations=[a for a in world.get('historical_time_allocations',[]) if a.get('id')==p['qualified_material_time_allocation_ref']]
    if (len(allocations)!=1 or allocations[0].get('start_clock')!=start
            or allocations[0].get('end_clock')!=end
            or allocations[0].get('supported_practice_doses',[])!=p.get('supported_practice_doses',[])):
        return []
    doses=[d for d in p.get('supported_practice_doses',[]) if d.get('actor')==aid
           and d.get('actual_practice_exposure_ref') and d['supported_hours']>0]
    out=[]
    for q in actor.get('practice_exposures',[]):
        matches=[d for d in doses if d['actual_practice_exposure_ref']==q.get('id')]
        if len(matches)!=1 or sum(e.get('id')==q.get('id') for e in actor.get('practice_exposures',[]))!=1:continue
        d=matches[0]
        if sum(e.get('id')==d.get('id') for e in doses)!=1:continue
        processes=[v for v in p['processes'] if v.get('kind')=='QUALIFIED_ROUTINE_PRACTICE'
            and v.get('actor')==aid and v.get('source_ref')==d['source_ref'] and v.get('operation')==d['operation']]
        if (len(processes)!=1 or processes[0].get('location')!=q.get('location')
                or (location is not None and q.get('location')!=location)
                or d.get('start_clock')!=start or d.get('end_clock')!=end
                or q.get('id') not in p.get('qualified_aggregate_practice_refs',[])):
            continue
        if q.get('actor')==aid and q.get('start_clock')==start and q.get('end_clock')==end and (
                q.get('source_ref'),q.get('operation'),q.get('supported_period_practice_ref'))==(
                d['source_ref'],d['operation'],d['id']) and (
                q.get('modeled_participation_days')==round((end-start)*d['supported_exposure_fraction'],3)
                and q.get('supported_exposure_fraction')==d['supported_exposure_fraction']
                and q.get('source_qualified_exposure_fraction')==d['source_qualified_exposure_fraction']
                and ('modeled_practice_hours' not in q or q['modeled_practice_hours']==d['supported_hours'])
                and (not (q.get('preproject_exercise_ref') or q.get('practice_project_ref')) or 'modeled_practice_hours' in q)
                and q.get('grade')=='SOURCEFREE_CONDITIONED_AGGREGATE_PRACTICE'):
            out.append(q['id'])
    return sorted(set(out))


def _qualified_personal_aggregate_care(world,actor,row):
    start=row['start_clock'];end=row['end_clock']
    own_care={x['ref']:x['role'] for x in row['material_effects']
        if x['role'] in ('CARE_RECEIVED','PROVISION_RECEIVED')}
    actual={}
    for owner in ('reproductive_labor_periods','material_provisioning_periods'):
        for q in world.get(owner,[]):
            if q.get('id') in own_care:actual.setdefault(q['id'],[]).append(q)
    care_exposures=[]
    records=actor.get('undergone_care_periods',[])
    by_ref={}
    for q in records:
        if type(q) is dict and q.get('world_period_ref') in own_care:
            by_ref.setdefault(q['world_period_ref'],[]).append(q)
    for ref,matches in by_ref.items():
        if len(matches)!=1 or len(actual.get(ref,[]))!=1:continue
        q=matches[0]
        e=actual[ref][0];provision=own_care[ref]=='PROVISION_RECEIVED'
        prefix='undergone_provision_period' if provision else 'undergone_care_period'
        kind='MODELED_BODILY_PROVISIONING' if provision else 'MODELED_BODILY_CO_REGULATION'
        producer_grade=('SOURCEFREE_QUALIFIED_MATERIAL_PROVISIONING' if provision
                        else 'SOURCEFREE_QUALIFIED_AGGREGATE_CARE')
        effect=e['actual_recipient_nutrition_gain'] if provision else e['recipient_comfort_effect_model']
        field='aggregate_modeled_nutrition_gain' if provision else 'aggregate_modeled_bodily_relief'
        expected=effect if provision else round(effect,5)
        hours=e['modeled_labor_hours'] if provision else round(e['modeled_labor_hours'],3)
        if (q.get('id')!=stable_id(prefix,{'actor':actor['id'],'world_ref':ref})
                or q.get('actor')!=actor['id'] or q.get('from_clock')!=start or q.get('through_clock')!=end
                or q.get('source_ref')!=e['source_ref'] or q.get('caregiver_ref')!=e['giver']
                or e.get('recipient')!=actor['id'] or e.get('grade')!=producer_grade
                or q.get('location')!=row['location'] or q.get('location')!=e.get('location' if provision else 'site')
                or q.get('historical_exposure_kind')!=kind or q.get('grade')!=GRADE
                or type(q.get('aggregate_modeled_care_hours')) not in (int,float)
                or type(q.get(field)) not in (int,float)
                or q.get('aggregate_modeled_care_hours')!=hours or q.get(field)!=expected
                or not math.isfinite(hours) or not math.isfinite(expected)
                or expected<=0 or hours<=0
                or q.get('actor_identified_source_of_relief')!='NOT_ESTABLISHED'
                or q.get('caregiver_consent_at_individual_unrendered_times')!='NOT_PROVED'
                or q.get('attachment_or_trust')!='NOT_ESTABLISHED'
                or q.get('conscious_memories_of_each_episode')!='NOT_GENERATED'):
            continue
        care_exposures.append({'receipt_ref':q['id'],'historical_exposure_kind':kind,
            'from_clock':start,'through_clock':end,'aggregate_modeled_care_hours':hours,
            field:expected,'not_identified_giver_or_observed_individual_event':True})
    return sorted(care_exposures,key=lambda q:q['receipt_ref'])


def actor_local_period_basis(world,actor,period_ref):
    """Narrow formation proposal input, not an actor-facing autobiography.

    Return only personally conserved aggregate exposure references. The
    objective record may warrant a bodily historical hypothesis, not the
    identity or motive of a giver, witnessed episodes, or personal appraisal.
    Do not hand objective effect rows or withheld reasons to semantic policy.
    """
    row=resolve_actor_period_course(world,period_ref,actor['id'])
    if row is None:return None
    start=row['start_clock'];end=row['end_clock']
    care_exposures=_qualified_personal_aggregate_care(world,actor,row)
    care=[q['receipt_ref'] for q in care_exposures]
    acquired=qualified_actor_period_practice_refs(world,actor,period_ref,location=row['location'])
    return {'actor':actor['id'],'period_ref':period_ref,'course_ref':row['id'],
        'start_clock':start,'end_clock':end,'own_modeled_bodily_boundaries':
            {'before':row['body_before'],'after':row['body_after']},
        'qualified_personal_aggregate_receipt_refs':sorted(set(care+acquired)),
        'qualified_personal_aggregate_care':care_exposures,
        'not_observed_daily_episodes_or_causal_recognition':True,
        'no_automatic_formation':True,'grade':GRADE}


def world_qualified_aggregate_care_refs(world,actor,refs):
    """Bounded join to independent material producers, including pre-H114 history."""
    wanted=set(refs)
    if not wanted:return set()
    rows=[q for q in actor.get('undergone_care_periods',[])
          if type(q) is dict and q.get('id') in wanted]
    relevant={q.get('world_period_ref') for q in rows if type(q.get('world_period_ref')) is str}
    if not relevant:return set()
    allocations={}
    for a in world.get('historical_time_allocations',[]):
        allocations.setdefault(a.get('id'),[]).append(a)
    out=set();seen=set()
    for p in world.get('historical_periods',[]):
        own_refs=relevant&set(p.get('care_period_refs',[])+p.get('material_feeding_period_refs',[]))
        if not own_refs:continue
        if seen&own_refs:raise ValueError('LIVED_CARE_SOURCE_AMBIGUOUS_PERIOD')
        seen|=own_refs
        allocation=allocations.get(p.get('qualified_material_time_allocation_ref'),[])
        if len(allocation)!=1:raise ValueError('LIVED_CARE_SOURCE_MISSING_ALLOCATION')
        a=allocation[0]
        if (a['start_clock'],a['end_clock'])!=(p['start'],p['end']):
            raise ValueError('LIVED_CARE_SOURCE_ALLOCATION_INTERVAL_MISMATCH')
        local=resolve_actor_period_course(world,p['id'],actor['id'])
        if local is not None:
            out.update(q['receipt_ref'] for q in _qualified_personal_aggregate_care(world,actor,local))
        else:
            # No synthetic actor-addressed course or body boundaries.
            effects=_period_effect_rows(world,p,a,actor['id'])
            for loc in {q.get('location') for q in rows
                        if q.get('world_period_ref') in own_refs and type(q.get('location')) is str}:
                if loc not in world['sites']:continue
                out.update(q['receipt_ref'] for q in _qualified_personal_aggregate_care(world,actor,{
                    'start_clock':p['start'],'end_clock':p['end'],'location':loc,'material_effects':effects}))
    return out&wanted


def aggregate_orientation_world_standing(world,actor,orientation):
    """A derived read of an admitted aggregate-based orientation, not its writer.

    High-resolution-only orientations retain their incumbent qualification.
    Never infer a new orientation, erase a historical record or transfer a
    caregiver's recognition from the producer's objective receipt.
    """
    refs=orientation.get('source_care_period_refs',[])
    if type(refs) is not list:return False
    if not refs:return True
    lived=orientation.get('source_lived_care_event_refs',[])
    origin=orientation.get('origin_event_clock');partner=orientation.get('caregiver_ref')
    if (any(type(x) is not str or not x for x in refs) or len(refs)!=len(set(refs))
            or type(lived) is not list or any(type(x) is not str for x in lived)
            or orientation.get('actor')!=actor.get('id') or type(partner) is not str
            or type(origin) is not int or not 0<=origin<=world['clock']
            or orientation.get('id')!=stable_id('acquired_coregulation',{
                'actor':actor['id'],'partner':partner,'event':orientation.get('origin_event'),
                'periods':refs,'lived_events':lived,'cue':orientation.get('current_perceived_cue_ref')})):
        return False
    for ref in refs:
        rows=[q for q in actor.get('undergone_care_periods',[]) if q.get('id')==ref]
        if (len(rows)!=1 or rows[0].get('caregiver_ref')!=partner
                or type(rows[0].get('through_clock')) is not int or rows[0]['through_clock']>origin):return False
    sign=orientation.get('current_perceived_cue_ref')
    paths=[p for p in actor.get('evidence_paths',[]) if p.get('event')==orientation.get('origin_event')
           and p.get('experience_ref')==orientation.get('experience_ref') and sign in p.get('received_cue_refs',[])
           and any(c.get('ref')==sign and c.get('kind')=='coactor_present' and c.get('source_actor')==partner
                   for c in p.get('lived_affect_signs_analytic_only',[]))]
    if len(paths)!=1:return False
    try:return world_qualified_aggregate_care_refs(world,actor,refs)==set(refs)
    except (KeyError,ValueError,TypeError):return False


def projected_regulation_orientations(world,actor):
    """Keep raw history; withhold unqualified aggregate-dependent recruitment."""
    return [copy(q) for q in actor.get('co_regulation_orientations',[])
            if aggregate_orientation_world_standing(world,actor,q)]


def qualify_regulation_genesis_sources(world,actor,care,plural):
    refs=[ref for q in care for ref in q['source_care_period_refs']]
    refs.extend(ref for q in plural for ref in q['aggregate_care_refs'])
    supported=world_qualified_aggregate_care_refs(world,actor,refs)
    own=[]
    for q in care:
        kept=[ref for ref in q['source_care_period_refs'] if ref in supported]
        if kept:own.append({**q,'source_care_period_refs':kept})
    combined=[]
    for q in plural:
        kept=[ref for ref in q['aggregate_care_refs'] if ref in supported]
        if kept or q['high_resolution_care_refs']:
            combined.append({**q,'aggregate_care_refs':kept})
    return own,combined


def require_regulation_admission_sources(world,actor,candidates):
    # Native historical-form ancestry may carry an earlier exercised care
    # course. Do not let a later semantic proposal launder withdrawn world
    # standing through a perfectly intact raw actor record.
    refs=set()
    for q in candidates:
        if q.get('kind') not in ('ADD_FORM','DIFFERENTIATE'):continue
        basis=q.get('formation_basis')
        if not isinstance(basis,dict) or not isinstance(basis.get('source_form_refs'),list):continue
        refs.update(r for r in basis['source_form_refs'] if isinstance(r,str))
    if refs:
        projected=projected_regulation_orientations(world,actor)
        if len(projected)!=len(actor.get('co_regulation_orientations',[])):
            from .historical_formation import historical_form_standing
            care_view={**actor,'co_regulation_orientations':projected}
            for ref in refs:
                f=actor.get('forms',{}).get(ref)
                if f and historical_form_standing(actor,f) and not historical_form_standing(care_view,f):
                    raise ValueError('LIVED_CARE_DESCENDANT_UNQUALIFIED_WORLD_SOURCE')
    for q in candidates:
        if q.get('kind') in ('REVISE_CO_REGULATION_ORIENTATION','REOPEN_CO_REGULATION_ORIENTATION'):
            rows=[o for o in actor.get('co_regulation_orientations',[]) if o.get('id')==q.get('orientation_ref')]
            if len(rows)==1 and not aggregate_orientation_world_standing(world,actor,rows[0]):
                raise ValueError('LIVED_CARE_ORIENTATION_SOURCE_UNAVAILABLE')
        if q.get('kind')!='ACQUIRE_CO_REGULATION_ORIENTATION':continue
        refs=q.get('period_refs',[])
        if type(refs) is not list or any(type(x) is not str for x in refs):
            raise ValueError('LIVED_CARE_ADMISSION_INVALID_REFS')
        if world_qualified_aggregate_care_refs(world,actor,refs)!=set(refs):
            raise ValueError('LIVED_CARE_ADMISSION_UNQUALIFIED_WORLD_SOURCE')


def _own_detailed_course_receipt(actor,event,world):
    """Narrow actor-addressed read of an already committed particular beat."""
    aid=actor['id'];env=event['envelope'];payload=env['payload']
    q=payload.get('private_actor_experience_receipts',{}).get(aid)
    if q is None:return None
    ref=payload.get('objective_ref');clock=event['clock']
    if (q.get('actor')!=aid or q.get('clock')!=clock or q.get('location') not in world['sites']
            or type(ref) is not str or q.get('ref')!=payload.get('subjective_experience_refs',{}).get(aid)
            or type(q.get('perceived_cues')) is not list):
        raise ValueError('LIVED_COURSE_DETAILED_RECEIPT_MISMATCH')
    signs=q['perceived_cues'];refs=[c.get('id') for c in signs]
    if (any(type(x) is not str or not x for x in refs) or len(refs)!=len(set(refs))
            or q['ref']!=stable_id('experience',{'actor':aid,'event':ref,'cues':signs,
                'participated':q.get('participated'),'felt_enactment':q.get('felt_enactment')})):
        raise ValueError('LIVED_COURSE_DETAILED_RECEIPT_IDENTITY')
    if not q.get('participated') and not refs:return None
    paths=[p for p in actor.get('evidence_paths',[]) if p.get('event')==ref and p.get('experience_ref')==q['ref']]
    if len(paths)>1:raise ValueError('LIVED_COURSE_DUPLICATE_DETAILED_PATH')
    if not paths:return None
    path=paths[0]
    if path.get('own_action')!=q.get('own_action') or path.get('received_cue_refs')!=refs:
        raise ValueError('LIVED_COURSE_DETAILED_PATH_DIVERGENCE')
    if any(c.get('private_to') not in (None,aid) for c in signs):
        raise ValueError('LIVED_COURSE_FOREIGN_PRIVATE_SIGN')
    own=q.get('own_action');felt=q.get('felt_enactment');received=None
    # Existing runtime uses two received-effect markers in own_action. They
    # are a child's own lived receipt, not an attempt by that child.
    if own in ('RECEIVED_CARE','RECEIVED_FEEDING'):
        actual=payload.get('actual',{})
        op,field,history=(('CARE','social_reproductive_labor_ref','social_reproductive_labor')
            if own=='RECEIVED_CARE' else ('FEED','material_feeding_ref','material_feeding_events'))
        material_ref=actual.get(field)
        matches=[x for x in world.get(history,[]) if x.get('id')==material_ref and material_ref is not None
            and x.get('recipient')==aid and x.get('giver')==actual.get('actor')
            and x.get('site')==q['location'] and x.get('clock')==clock]
        if (q.get('participated') is not True or felt is not None or q.get('own_practical_selection') is not None
                or q.get('status')!='OBSERVED' or q.get('felt_effect')!='SOMATIC_CARE_CANDIDATE'
                or actual.get('action')!=op or actual.get('target')!=aid or actual.get('status')!='PERFORMED'
                or actual.get('actor')==aid or len(matches)!=1):
            raise ValueError('LIVED_COURSE_RECEIVED_EFFECT_MISMATCH')
        received=own;own=None
    if own is not None and (q.get('participated') is not True or not isinstance(felt,dict)
            or felt.get('attempted_operation')!=own or felt.get('objective_result_not_inferred') is not True):
        raise ValueError('LIVED_COURSE_DETAILED_OWN_ACT_MISMATCH')
    if own is None and felt is not None:raise ValueError('LIVED_COURSE_DETAILED_FOREIGN_ACT')
    episodes=[e for e in actor.get('lived_genesis_episodes',[]) if e.get('event_ref')==ref and e.get('experience_ref')==q['ref']]
    if len(episodes)>1:raise ValueError('LIVED_COURSE_DUPLICATE_EPISODE')
    if episodes:
        e=episodes[0]
        if (e.get('actor')!=aid or e.get('clock')!=clock or e.get('location')!=q['location']
                or e.get('id')!=stable_id('personally_lived_genesis_episode',{'actor':aid,'event':ref,'experience':q['ref']})
                or e.get('received_sign_refs')!=refs):
            raise ValueError('LIVED_COURSE_DETAILED_EPISODE_DIVERGENCE')
    # Preserve the particular quantity actually received in a detailed
    # inspection, even after independent replenishment or later depletion.
    # Use the existing historical objective and personal receipt join.
    stock_observations={}
    from .material_provisioning import personally_lived_stock_input_observation
    for sign in signs:
        if 'stock_input_inspection' not in sign:continue
        source=personally_lived_stock_input_observation(world,actor,sign['id'])
        if (source is None or source['clock']!=clock or source['event_ref']!=ref
                or source['experience_ref']!=q['ref']
                or source['available_input_units_as_received']!=sign['stock_input_inspection']['available_input_units']
                or source['nominal_detailed_work_input_units_as_received']!=sign['stock_input_inspection']['nominal_detailed_work_input_units']):
            raise ValueError('LIVED_COURSE_STOCK_OBSERVATION_DIVERGENCE')
        stock_observations[sign['id']]={k:source[k] for k in (
            'observed_opening_clock','notice_ref_as_received','available_input_units_as_received',
            'nominal_detailed_work_input_units_as_received','not_current_availability_or_understanding_or_motive')}
    stock_publications={}
    from .practical_inquiry import personally_lived_stock_result_notice,STOCK_RESULT_TERM
    for sign in signs:
        if sign.get('kind')!='performed_inspect' or STOCK_RESULT_TERM not in sign.get('tags',[]):continue
        source=personally_lived_stock_result_notice(world,actor,sign['id'])
        if (source is None or source['clock']!=clock or source['event_ref']!=ref
                or source['experience_ref']!=q['ref'] or source['words_as_received']!=sign.get('description')):
            raise ValueError('LIVED_COURSE_STOCK_PUBLICATION_DIVERGENCE')
        stock_publications[sign['id']]={k:source[k] for k in (
            'notice_ref_as_received','words_as_received','terms_as_received','not_current_stock_or_causal_understanding_or_assent')}
    row={'kind':'OWN_DETAILED_RECEIPT','start_clock':clock-1,'end_clock':clock,
        'actor':aid,'location':q['location'],'ledger_event_ref':event['id'],
        'objective_ref':ref,'experience_ref':q['ref'],'experience_digest':digest(q),
        'own_attempted_operation':own,'own_status':q['status'],
        'undergone_effect_kind':received,
        'felt_effect_not_objective_cause':q.get('felt_effect'),
        'received_sign_refs':refs,
        'received_sign_sources':[{'ref':c['id'],'kind':c.get('kind'),
            'source_actor':c.get('source_actor'),'modality':c.get('modality'),
            **({'received_stock_input_snapshot':stock_observations[c['id']]} if c['id'] in stock_observations else {}),
            **({'received_stock_circulation_publication':stock_publications[c['id']]} if c['id'] in stock_publications else {}),
            **({'received_material_change':{
                'object_ref_as_received':c['material_object_ref'],
                'act_ref_as_received':c['ordinary_object_act_ref'],
                'surface_as_received':copy(c['material_surface_features'])}}
               if c.get('kind') in ('performed_turn_object','performed_mark_object','performed_erase_object_mark') and c.get('modality')=='visual'
               and type(c.get('material_object_ref')) is str
               and type(c.get('ordinary_object_act_ref')) is str
               and type(c.get('material_surface_features')) is dict else {})} for c in signs],
        'participated':q['participated'],
        'lived_episode_ref':episodes[0]['id'] if episodes else None,
        'own_independent_selection_receipt':bool(q.get('own_practical_selection')),
        'not_current_memory_or_new_formation':True,'grade':GRADE}
    row['id']=stable_id('own_detailed_course_receipt',row)
    return row


def read_actor_lived_course(ledger,actor_id,start_clock,end_clock,*,world_id='w1',maximum_segments=256):
    """Read a bounded mixed-resolution slice through the existing ledger.

    Do not expand periods into daily episodes, infer absence from silence, or
    give an actor a prenatal history. Return actual own detailed experiences,
    exact aggregate body/exposure source refs, and explicit uncovered time.
    Partial overlap with a compressed interval is unknown at that resolution.
    This is an analyst/formation-source read, not actor-facing autobiography.
    No routine semantic call or persistent derived history is added.
    """
    if (type(start_clock) is not int or type(end_clock) is not int or not 0<=start_clock<end_clock
            or type(maximum_segments) is not int or not 1<=maximum_segments<=4096):
        raise ValueError('LIVED_COURSE_INVALID_QUERY')
    with ledger.tx():
        verified=ledger.verify_chain()
        _,world=ledger.world(world_id);_,actor=ledger.actor(actor_id)
        if end_clock>world['clock']:raise ValueError('LIVED_COURSE_QUERY_FUTURE')
        periods={p['id']:p for p in world.get('historical_periods',[])}
        if len(periods)!=len(world.get('historical_periods',[])):raise ValueError('LIVED_COURSE_DUPLICATE_PERIOD')
        rows=[];entrance=None;seen_periods=set()
        for event in ledger._iter_events():
            env=event['envelope'];clock=event['clock']
            if event['world_id']!=world_id:raise ValueError('LIVED_COURSE_FOREIGN_WORLD')
            if entrance is None and actor_id in env['actor_digests']:
                if event['kind'] not in ('INITIALIZATION','FAMILY_CHILD_BORN','FAMILY_COUNTERPART_ADMITTED'):
                    raise ValueError('LIVED_COURSE_INVALID_ACTOR_ENTRANCE')
                entrance=clock
            if clock<=start_clock:continue
            if event['kind']=='COMPRESSED_ORDINARY_LIFE':
                p=env['payload']['period'];ref=p['id'];a,b=p['start'],p['end']
                if a>=end_clock:continue
                if ref in seen_periods or periods.get(ref)!=p or b!=clock or not a<b:
                    raise ValueError('LIVED_COURSE_PERIOD_LEDGER_MISMATCH')
                seen_periods.add(ref)
                lo,hi=max(a,start_clock),min(b,end_clock)
                if not lo<hi:continue
                if entrance is None or b<=entrance:continue
                if a<entrance:raise ValueError('LIVED_COURSE_PERIOD_CROSSES_ENTRANCE')
                if (lo,hi)!=(a,b):
                    rows.append({'kind':'UNRESOLVED_PARTIAL_AGGREGATE','start_clock':lo,'end_clock':hi,
                        'original_period_ref':ref,'original_bounds':[a,b],
                        'no_interpolated_body_or_occurrences':True})
                else:
                    local=actor_local_period_basis(world,actor,ref)
                    if local is not None:
                        rows.append({'kind':'QUALIFIED_OWN_AGGREGATE','start_clock':a,'end_clock':b,
                            'ledger_event_ref':event['id'],'period_ref':ref,'course_ref':local['course_ref'],
                            'own_bodily_boundaries_analyst_only':local['own_modeled_bodily_boundaries'],
                            'qualified_personal_aggregate_receipt_refs':local['qualified_personal_aggregate_receipt_refs'],
                            'qualified_personal_aggregate_care':local['qualified_personal_aggregate_care'],
                            'not_daily_occurrences_or_automatic_formation':True})
            elif (event['kind']=='ACTOR_LIFE_TRANSITION' and clock<=end_clock
                    and entrance is not None and clock>entrance):
                row=_own_detailed_course_receipt(actor,event,world)
                if row is not None:rows.append(row)
            if len(rows)>maximum_segments:raise ValueError('LIVED_COURSE_QUERY_TOO_BROAD_SPLIT_INTERVAL')
        if entrance is None:raise ValueError('LIVED_COURSE_ACTOR_ENTRANCE_MISSING')
        # Fail closed on a world period in the slice which did not stand in
        # an actual immutable ledger event. Historical source omission is
        # not silently recoded as a period of uneventful life.
        for ref,p in periods.items():
            if p['start']<end_clock and p['end']>start_clock and ref not in seen_periods:
                raise ValueError('LIVED_COURSE_WORLD_PERIOD_UNANCHORED')
        timeline=[];cursor=start_clock
        if cursor<min(entrance,end_clock):
            t=min(entrance,end_clock)
            timeline.append({'kind':'NOT_YET_AN_ACTOR','start_clock':cursor,'end_clock':t});cursor=t
        for row in sorted(rows,key=lambda q:(q['start_clock'],q['end_clock'])):
            a,b=row['start_clock'],row['end_clock']
            if a<cursor:raise ValueError('LIVED_COURSE_OVERLAPPING_RESOLUTIONS')
            if a>cursor:timeline.append({'kind':'UNMODELED_OR_NO_QUALIFIED_OWN_RECEIPT',
                'start_clock':cursor,'end_clock':a,'not_evidence_of_no_life':True})
            timeline.append(row);cursor=b
        if cursor<end_clock:timeline.append({'kind':'UNMODELED_OR_NO_QUALIFIED_OWN_RECEIPT',
            'start_clock':cursor,'end_clock':end_clock,'not_evidence_of_no_life':True})
        if len(timeline)>maximum_segments:raise ValueError('LIVED_COURSE_QUERY_TOO_BROAD_SPLIT_INTERVAL')
        durations={}
        for row in timeline:
            kind=row['kind'];durations[kind]=durations.get(kind,0)+row['end_clock']-row['start_clock']
        out={'actor':actor_id,'world':world_id,'start_clock':start_clock,'end_clock':end_clock,
            'actor_entrance_clock':entrance,'ledger_cut':verified['last_hash'],
            'timeline':timeline,'clock_units_by_resolution':durations,
            'not_omniscient_actor_biography_or_calibrated_life_duration':True,'grade':GRADE}
        out['id']=stable_id('actor_mixed_lived_course',out)
        return out


def _practice_nutrition_model(world,site):
    return practice_nutrition_model(world,site)


def _period_nutrition_provision(world, allocation, aid, start, end):
    """Bind bodily replenishment to the existing physical settlement owner."""
    refs=allocation.get('material_feeding_period_refs',[])+allocation.get('material_self_meal_period_refs',[])
    if len(refs)!=len(set(refs)):raise ValueError('PRACTICE_NUTRITION_DUPLICATE_PROVISION_REF')
    rows=world.get('material_provisioning_periods',[])+world.get('material_self_meal_periods',[])
    relevant=[]
    for ref in refs:
        hits=[r for r in rows if r['id']==ref]
        if len(hits)!=1 or (hits[0]['start_clock'],hits[0]['end_clock'])!=(start,end):
            raise ValueError('PRACTICE_NUTRITION_PROVISION_SOURCE_DIVERGENCE')
        if hits[0]['recipient']==aid:relevant.append(hits[0])
    gains=[r['actual_recipient_nutrition_gain'] for r in relevant]
    if not all(type(v) in (int,float) and math.isfinite(v) and 0<=v<=1 for v in gains):
        raise ValueError('PRACTICE_NUTRITION_INVALID_PROVISION_GAIN')
    return sorted(r['id'] for r in relevant),math.fsum(gains)


def _nutrition_support_rows(model, required, opening, after_decay, actors, world, allocation, start, days):
    """A later feeding settlement cannot finance earlier unordered practice."""
    if model is None:return []
    rows=[]
    for aid in sorted({c['actor'] for c in required}):
        before=opening[aid];lower=after_decay[aid];after=actors[aid]['body']['nutrition']
        if not all(type(v) in (int,float) and math.isfinite(v) and 0<=v<=1 for v in (before,lower,after)) or lower>before:
            raise ValueError('PRACTICE_NUTRITION_INVALID_BODY_HISTORY')
        refs,gain=_period_nutrition_provision(world,allocation,aid,start,start+days)
        if not math.isclose(after-lower,gain,abs_tol=1e-8,rel_tol=0.):
            raise ValueError('PRACTICE_NUTRITION_NONCONSERVATION')
        # The inherited body decay floor is NOT evidence that a long
        # unsupported interval maintained adequate nourishment.
        bound=min(lower,max(0.,round(before-COARSE_NUTRITION_DECAY_PER_DAY*days,4)))
        rows.append({'actor':aid,'model':copy(model),'opening_nutrition':before,
            'nutrition_after_coarse_decay_before_provision':lower,
            'nutrition_after_actual_period_provision':after,
            'unclamped_no_provision_bound_model':bound,'actual_provision_refs':refs,
            'actual_provision_gain_model':gain,'coverage':float(bound>=model['minimum_nutrition']),
            'end_provision_not_retroactive':True,'not_daily_health_or_learning_proof':True})
    return rows


def _nutrition_coverage(rows, actor_ids, world, allocation, start, days):
    if not rows:return 1.
    if [r['actor'] for r in rows]!=sorted(set(actor_ids)):
        raise ValueError('PRACTICE_NUTRITION_BEARER_DIVERGENCE')
    for r in rows:
        m=r['model'];before=r['opening_nutrition'];lower=r['nutrition_after_coarse_decay_before_provision'];after=r['nutrition_after_actual_period_provision']
        # Historical qualification reads the frozen authored model, not a
        # later site configuration. The enclosing dose owns the exact digest.
        validate_practice_nutrition_model(m)
        if not all(type(v) in (int,float) and math.isfinite(v) and 0<=v<=1 for v in (before,lower,after)):
            raise ValueError('PRACTICE_NUTRITION_INVALID_BODY_HISTORY')
        refs,gain=_period_nutrition_provision(world,allocation,r['actor'],start,start+days)
        bound=min(lower,max(0.,round(before-COARSE_NUTRITION_DECAY_PER_DAY*days,4)))
        if (lower>before or r['coverage']!=float(bound>=m['minimum_nutrition'])
                or r.get('unclamped_no_provision_bound_model')!=bound
                or r.get('actual_provision_refs')!=refs or r.get('actual_provision_gain_model')!=gain
                or not math.isclose(after-lower,gain,abs_tol=1e-8,rel_tol=0.)
                or r.get('end_provision_not_retroactive') is not True):
            raise ValueError('PRACTICE_NUTRITION_HISTORY_DIVERGENCE')
    return min(r['coverage'] for r in rows)

def passage(world,actors,days,processes=None):
    if type(days) is not int or days<1 or days>3650:raise ValueError('UNSUPPORTED_TIME_PASSAGE')
    processes=copy(processes or [])
    start=world['clock']
    # Preserve the incumbent public transaction's birth-boundary conflict.
    # Detect it before passage mutates any world or actor state.
    family=world.get('family_genesis',{})
    if family.get('stage')=='CONCEPTION_ADMITTED' and start+days>family['selected_pathway']['birth_clock']:
        from .storage import Conflict
        raise Conflict('FAMILY_BIRTH_BOUNDARY_REQUIRES_REALIZATION')
    gestation=gestational_opening(world,actors,start+days)
    lived_opening=lived_course_opening(world,actors,gestation)
    # Explicitly 'QUALIFIED_*' material histories require an *entire-actor*
    # budget before any body, world or developmental mutation. Legacy
    # non-time scope-change processes remain governed by their prior reader.
    qualified=[p for p in processes if isinstance(p,dict)
               and type(p.get('kind')) is str and
               p['kind'].startswith('QUALIFIED_')]
    allocation=qualify_period_allocation(
        world,actors,qualified,start,days)
    # An explicit prospective material renewal rhythm bounds the unordered
    # interval, not the actor's conduct. Refuse direct bypass before any write.
    renewal=reproduction_settlement_limits(world,qualified,start)
    if any(row['next_boundary']<start+days for row in renewal):
        raise ValueError('HISTORICAL_TIME_SPLIT_AT_REPRODUCTION_SETTLEMENT')
    effective_iter=iter(allocation['qualified'])
    held={p['input_index'] for k in ('structurally_withheld_processes',
                                     'bodily_withheld_processes','situationally_withheld_processes')
          for p in allocation.get(k,[])}
    effective_processes=[];qindex=0
    for p in processes:
        if isinstance(p,dict) and type(p.get('kind')) is str and p['kind'].startswith('QUALIFIED_'):
            if qindex not in held:effective_processes.append(next(effective_iter))
            qindex+=1
        else:effective_processes.append(p)
    # Retain the sourced proposal and settle material expenditures before
    # deriving the separate effective practice dose. Age alone cannot create
    # practice and a reserve shortfall cannot cancel independently sourced pay.
    practices=[p for p in effective_processes if type(p) is dict and p.get('kind')=='QUALIFIED_ROUTINE_PRACTICE']
    nutrition_models={p['location']:_practice_nutrition_model(world,p['location']) for p in practices}
    opening_nutrition={aid:a['body']['nutrition'] for aid,a in actors.items()}
    for a in actors.values():
        mature(a,days)
        b=a['body']
        b['nutrition']=min(b['nutrition'],round(max(.12,b['nutrition']-COARSE_NUTRITION_DECAY_PER_DAY*days),4))
        b['rest']=min(b['rest'],round(max(.15,b['rest']-.00035*days),4))
    nutrition_after_decay={aid:a['body']['nutrition'] for aid,a in actors.items()}
    allocation_receipt=apply_period_allocation(world,actors,allocation)
    claims={r['id']:r for r in allocation_receipt['simultaneous_body_reserve_claims']}
    practice_evidence=[];dose_receipts=[]
    for process in practices:
        own=claims[claim_key(process)]
        required=[own]
        if process.get('mode')=='ASSISTED_COMPONENT_PRACTICE':
            required.append(claims[supporter_claim_key(process)])
        # Matched joint routines consume both/all independently qualified
        # bodies. One person's reserve cannot stand in for another's.
        for group_field in ('reciprocal_routine_pair_ref','plural_routine_group_ref'):
            group=process.get(group_field)
            if group is not None:
                required.extend(claims[claim_key(p)] for p in practices
                                if p is not process and p.get(group_field)==group)
        nutrition=_nutrition_support_rows(nutrition_models[process['location']], required, opening_nutrition,nutrition_after_decay,actors,world,allocation_receipt,start,days)
        coverage=min(min(c['reserve_coverage'] for c in required),_nutrition_coverage(nutrition,[c['actor'] for c in required],world,allocation_receipt,start,days))
        source_fraction=process['provisional_exposure_fraction']
        effective_fraction=source_fraction*coverage
        record={'actor':process['actor'],'operation':process['operation'],
            'source_ref':process['source_ref'],'start_clock':start,'end_clock':start+days,
            'source_qualified_exposure_fraction':source_fraction,
            'supported_exposure_fraction':effective_fraction,
            'source_qualified_hours':round(days*source_fraction*process['hours_per_active_day'],5),
            'supported_hours':round(days*effective_fraction*process['hours_per_active_day'],5),
            'own_reserve_claim_ref':own['id'],
            'required_reserve_claim_refs':sorted({c['id'] for c in required}),
            **({'required_nutrition_support':nutrition} if nutrition else {}),
            'no_individual_practice_events_or_competence_inferred':True,'grade':GRADE}
        record['id']=stable_id('supported_period_practice',record)
        if effective_fraction>0:
            effective={**process,'provisional_exposure_fraction':effective_fraction}
            receipt=conserve_compressed_practice(actors[process['actor']],effective,start,days,world=world)
            if receipt and not receipt.get('already_recorded'):
                receipt['source_qualified_exposure_fraction']=source_fraction
                receipt['supported_exposure_fraction']=effective_fraction
                receipt['supported_period_practice_ref']=record['id']
                practice_evidence.append(receipt['id'])
                record['actual_practice_exposure_ref']=receipt['id']
        dose_receipts.append(record)
    # Recompute the existing age+exercise floor, not a second age advance.
    for a in actors.values():mature(a,0)
    allocation_receipt['supported_practice_doses']=dose_receipts
    # The world changes independently of narrated or actor-initiated
    # microevents. Do not manufacture a daily series of fictitious repairs.
    material_wear=advance_material_wear(world,days,start)
    from .world import site_environment_interval
    environmental_duration=site_environment_interval(world,start,start+days)
    world['clock']+=days
    from .institutional_reproduction import settle_finite_hall_window
    settle_finite_hall_window(world)
    from .bodily_vulnerability import history as bodily_material_history
    bodily_material_history(world)
    product_terminal_refs=[x['ordinary_terminal_record']['id'] for x in world.get('material_objects',{}).values() if x.get('ordinary_terminal_record',{}).get('clock')==world['clock']]
    occasion_refs=[x['id'] for x in world.get('ordinary_occasion_history',[]) if x['clock']==world['clock'] and x['operation']=='WINDOW_ELAPSED']
    lifecycle_refs=[x['id'] for x in world.get('institutional_lifecycle_history',[]) if x['clock']==world['clock']]
    household_refs=[x['id'] for x in world.get('household_support_history',[]) if x['clock']==world['clock'] and x['kind']=='STANDING_CASH_SETTLEMENT']
    supply_refs=[x['id'] for x in world.get('institutional_supply_history',[]) if x['clock']==world['clock']]
    from .continuity_clock import settle_human_offer_deadlines, settle_meeting_deadlines
    elapsed_human_windows=settle_human_offer_deadlines(world)
    elapsed_meetings=settle_meeting_deadlines(world)
    period={'id':stable_id('period',{'world':world['id'],'start':start,'days':days,'processes':processes}),
       'start':start,'end':world['clock'],'resolution':'AGGREGATE_MODELED',
       'processes':effective_processes,
       **({'household_support_settlement_refs':household_refs} if household_refs else {}),
       **({'ordinary_occasion_elapsed_refs':occasion_refs} if occasion_refs else {}),
       **({'ordinary_product_terminal_refs':product_terminal_refs} if product_terminal_refs else {}),
       **({'institutional_lifecycle_transition_refs':lifecycle_refs} if lifecycle_refs else {}),
       **({'structurally_withheld_processes':copy(allocation_receipt['structurally_withheld_processes'])}
          if allocation_receipt.get('structurally_withheld_processes') else {}),
       **({'bodily_withheld_processes':copy(allocation_receipt['bodily_withheld_processes'])}
          if allocation_receipt.get('bodily_withheld_processes') else {}),
       **({'situationally_withheld_processes':copy(allocation_receipt['situationally_withheld_processes'])}
          if allocation_receipt.get('situationally_withheld_processes') else {}),
       **({'elapsed_human_offer_commitment_refs':elapsed_human_windows}
          if elapsed_human_windows else {}),
       **({'elapsed_meeting_refs':elapsed_meetings} if elapsed_meetings else {}),
       'qualified_material_time_allocation_ref':allocation_receipt['id'],
       'care_period_refs':allocation_receipt['care_period_refs'],
       **({'guardian_release_time_use_refs':[q['id'] for q in allocation_receipt['guardian_release_time_uses']]} if allocation_receipt.get('guardian_release_time_uses') else {}),
       **({'supplemental_guardian_care_release_refs':[q['id'] for q in allocation_receipt['supplemental_guardian_care_releases']]} if allocation_receipt.get('supplemental_guardian_care_releases') else {}),
       **({'care_compensation_period_refs':allocation_receipt['care_compensation_period_refs']} if allocation_receipt.get('care_compensation_period_refs') else {}),
       'wage_period_refs':allocation_receipt['wage_period_refs'],
       **({'controllerless_stock_period_refs':allocation_receipt['controllerless_stock_period_refs']} if allocation_receipt.get('controllerless_stock_period_refs') else {}),
       **({'bodily_material_effect_refs':allocation_receipt['bodily_material_effect_refs']} if allocation_receipt.get('bodily_material_effect_refs') else {}),
       **({'institutional_supply_boundary_refs':supply_refs} if supply_refs else {}),
       **({'food_production_period_refs':allocation_receipt['food_production_period_refs']}
          if allocation_receipt.get('food_production_period_refs') else {}),
       **({'recovery_production_period_refs':allocation_receipt['recovery_production_period_refs']}
          if allocation_receipt.get('recovery_production_period_refs') else {}),
       'material_feeding_period_refs':allocation_receipt[
           'material_feeding_period_refs'],
       'material_feeding_shortfall_refs':allocation_receipt[
           'material_feeding_shortfall_refs'],
       **({'preproject_practice_loads':allocation_receipt['preproject_practice_loads']}
          if allocation_receipt.get('preproject_practice_loads') else {}),
       **({'project_practice_loads':allocation_receipt['project_practice_loads']}
          if allocation_receipt.get('project_practice_loads') else {}),
       **({'lived_practice_loads':allocation_receipt['lived_practice_loads']}
          if allocation_receipt.get('lived_practice_loads') else {}),
       **({'material_self_meal_period_refs':allocation_receipt['material_self_meal_period_refs'],
           'material_self_meal_shortfall_refs':allocation_receipt['material_self_meal_shortfall_refs']}
          if allocation_receipt.get('material_self_meal_period_refs') else {}),
       **({'material_purchase_period_refs':allocation_receipt['material_purchase_period_refs']}
          if allocation_receipt.get('material_purchase_period_refs') else {}),
       **({'rest_recovery_refs':[r['id'] for r in allocation_receipt['rest_recovery_periods']]}
          if allocation_receipt.get('rest_recovery_periods') else {}),
       **({'material_reproduction_settlement_limits':renewal} if renewal else {}),
       'actor_time_claims':allocation_receipt['actor_hour_claims_per_day'],
       'material_object_condition_process_refs':[r['id'] for r in material_wear],
       **({'ordinary_environment_durations':environmental_duration} if environmental_duration else {}),
       'qualified_aggregate_practice_refs':practice_evidence,
       'supported_practice_doses':copy(dose_receipts),
       'cannot_warrant':'UNRECORDED_SPECIFIC_OCCURRENCE',
       'grade':GRADE}
    conserve_gestational_interval(world,actors,period,allocation_receipt,gestation)
    conserve_actor_period_courses(world,actors,period,allocation_receipt,lived_opening)
    from .routine_sources import conserve_routine_period
    conserve_routine_period(world,actors,period,allocation_receipt)
    world['historical_periods'].append(period)
    if period.get('care_compensation_period_refs'):
        from .dependent_care import history as validate_dependent_care
        validate_dependent_care(world)
    if period.get('supplemental_guardian_care_release_refs'):
        from .dependent_care import guardian_care_release_history
        guardian_care_release_history(world)
    if period.get('guardian_release_time_use_refs') or any(p.get('company_course_option_ref') or p.get('ordinary_own_course_option_ref') for p in period['processes']):
        from .released_care_time import release_time_use_history
        release_time_use_history(world,actors)
    return period


def resolve_plural_practice_application(world, period_ref, source_ref):
    """Read one historically settled plural contribution, not a future offer.

    Separate the enduring personal project from the particular roster and
    common realized course. Reconstruct only from the existing registry,
    settled period, matched sources and finite bodily reserve receipts.
    This is an objective reader; no perception, assent or motive follows.
    An absent/unsettled source returns None rather than borrowing another
    participant's or another group's actual practice.
    """
    from .routine_sources import LIVED_CLASS
    def exact(rows, predicate, label):
        found=[r for r in rows if predicate(r)]
        if len(found)!=1:raise ValueError('PLURAL_APPLICATION_'+label)
        return found[0]
    periods=[p for p in world.get('historical_periods',[]) if p['id']==period_ref]
    if not periods:return None
    if len(periods)!=1:raise ValueError('PLURAL_APPLICATION_PERIOD_NOT_UNIQUE')
    period=periods[0];start,end=period['start'],period['end']
    own=[p for p in period['processes'] if p.get('source_ref')==source_ref]
    if not own:return None
    if len(own)!=1:raise ValueError('PLURAL_APPLICATION_SOURCE_NOT_UNIQUE')
    own=own[0];group=own.get('plural_routine_group_ref')
    if group is None:return None
    members=own['coactivity_group'];site=own['location']
    rows=[p for p in period['processes'] if p.get('plural_routine_group_ref')==group]
    refs=sorted(p['source_ref'] for p in rows)
    if (members!=sorted(set(members)) or len(members)<3 or len(members)>5
            or sorted(p['actor'] for p in rows)!=members or len(set(refs))!=len(refs)):
        raise ValueError('PLURAL_APPLICATION_GROUP_DIVERGENCE')
    registry=world['routine_source_registry'];basis=[]
    allocation=exact(world.get('historical_time_allocations',[]),
        lambda a:a['id']==period['qualified_material_time_allocation_ref'],'ALLOCATION_NOT_UNIQUE')
    if ((allocation['start_clock'],allocation['end_clock'])!=(start,end)
            or allocation['supported_practice_doses']!=period['supported_practice_doses']):
        raise ValueError('PLURAL_APPLICATION_ALLOCATION_DIVERGENCE')
    claims=[];doses=[]
    for p in rows:
        s=registry.get(p['source_ref'],{});q=s.get('process',{})
        fields=('actor','location','operation','routine_project_ref','coactivity_group','source_ref','mode','kind')
        if (s.get('evidence_class')!=LIVED_CLASS or s.get('id')!=p['source_ref']
                or s.get('actor')!=p['actor'] or s.get('location')!=site or s.get('operation')!=p['operation']
                or not s['from_clock']<=start<end<=s['through_clock']
                or any(q.get(k)!=p.get(k) for k in fields)
                or p['coactivity_group']!=members or p['location']!=site
                or p['mode']!='PLURAL_COMPONENT_PRACTICE' or p['kind']!='QUALIFIED_ROUTINE_PRACTICE'
                or p['matched_group_source_refs']!=[r for r in refs if r!=p['source_ref']]):
            raise ValueError('PLURAL_APPLICATION_SOURCE_DIVERGENCE')
        anchors=s['basis_event_refs']
        if len(anchors)!=3 or len(set(anchors))!=3:raise ValueError('PLURAL_APPLICATION_ANCHOR_DIVERGENCE')
        basis.append(set(anchors))
        c=exact(allocation['simultaneous_body_reserve_claims'],lambda c:c['id']==claim_key(p),'CLAIM_NOT_UNIQUE')
        if (c['actor'],c['source_ref'],c['kind'])!=(p['actor'],p['source_ref'],p['kind']):
            raise ValueError('PLURAL_APPLICATION_CLAIM_DIVERGENCE')
        claims.append(c)
        d=exact(period['supported_practice_doses'],lambda d:d['source_ref']==p['source_ref'],'DOSE_NOT_UNIQUE')
        if ((d['actor'],d['operation'],d['start_clock'],d['end_clock'],d['own_reserve_claim_ref'])!=
                (p['actor'],p['operation'],start,end,c['id']) or d['id']!=stable_id('supported_period_practice',
                    {k:v for k,v in d.items() if k not in ('id','actual_practice_exposure_ref')})):
            raise ValueError('PLURAL_APPLICATION_DOSE_DIVERGENCE')
        doses.append((p,d))
    common=sorted(set.intersection(*basis))
    if len(common)!=3 or group!=stable_id('plural_routine_group',{'sources':refs,'shared_exercises':common}):
        raise ValueError('PLURAL_APPLICATION_ANCHOR_DIVERGENCE')
    required=sorted(c['id'] for c in claims);coverage=min(c['reserve_coverage'] for c in claims)
    nutrition=doses[0][1].get('required_nutrition_support',[])
    coverage=min(coverage,_nutrition_coverage(nutrition,[c['actor'] for c in claims],world,allocation,start,end-start))
    for p,d in doses:
        if d.get('required_nutrition_support',[])!=nutrition:raise ValueError('PLURAL_APPLICATION_NUTRITION_DIVERGENCE')
        fraction=p['provisional_exposure_fraction'];effective=fraction*coverage
        if (d['required_reserve_claim_refs']!=required or d['source_qualified_exposure_fraction']!=fraction
                or d['supported_exposure_fraction']!=effective
                or d['source_qualified_hours']!=round((end-start)*fraction*p['hours_per_active_day'],5)
                or d['supported_hours']!=round((end-start)*effective*p['hours_per_active_day'],5)):
            raise ValueError('PLURAL_APPLICATION_DOSE_DIVERGENCE')
    dose=next(d for p,d in doses if p['source_ref']==source_ref)
    return {'period_ref':period_ref,'allocation_ref':allocation['id'],'source_ref':source_ref,
            'actor':own['actor'],'project_ref':own['routine_project_ref'],'operation':own['operation'],
            'location':site,'roster':copy(members),'group_ref':group,'own_supported_practice_ref':dose['id'],
            'own_supported_hours':dose['supported_hours'],'from_clock':start,'through_clock':end,
            'not_personal_receipt_or_future_assent':True}
