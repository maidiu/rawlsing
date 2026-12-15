"""SORACLE R13 — explicit, scoped source registry for modeled ordinary lives.

A string labeled 'source_ref' is not itself a warrant for hundreds of
fictional training/care/work days. The research runner may explicitly declare
a sourcefree scenario envelope (who, which ongoing practice, where, how many
hours, during what window); the world keeps that declaration and subsequent
aggregate usage separately. It does NOT thereby become PYAT source authority,
proof of events, an independent coactor's consent, or scientific evidence.
"""
from .types import stable_id, copy, GRADE
from .organism import eligible
from math import isfinite
from .mediated_efficacy import preproject_exercise_basis, qualified_project_exercise_basis

KINDS=frozenset({'QUALIFIED_ROUTINE_PRACTICE',
                 'QUALIFIED_REPRODUCTIVE_CARE',
                 'QUALIFIED_WAGE_LABOR',
                 'QUALIFIED_MATERIAL_FEEDING',
                 'QUALIFIED_OTHER_OBLIGATION'})
SCENARIO_CLASS='EXPLICIT_SOURCEFREE_HISTORICAL_FIXTURE'
LIVED_CLASS='SOURCEFREE_ACTOR_LIVED_ROUTINE_PROPOSAL'
ADULT_TRIAL_CLASS='SOURCEFREE_ADULT_BOUNDED_PROSPECTIVE_TRIAL'
ADULT_TRIAL_MAX_DAYS=7
from .material_provisioning import STOCK_KIND
ROUTINE_OPS={'CARE':'QUALIFIED_REPRODUCTIVE_CARE','FEED':'QUALIFIED_MATERIAL_FEEDING',
             'WORK':'QUALIFIED_WAGE_LABOR','EAT':'QUALIFIED_SELF_MEAL','BUY_FOOD':'QUALIFIED_FOOD_PURCHASE',
             'PRACTICE':'QUALIFIED_ROUTINE_PRACTICE','SING':'QUALIFIED_ROUTINE_PRACTICE'}
# A personally enacted rest course can qualify bounded modeled recovery.
# No authored fixture kind or mere unclaimed hours grant recovery.
REST_RECOVERY_KIND='QUALIFIED_REST_RECOVERY'
SUPPLEMENTAL_FEEDING_POLICY='SOURCEFREE_OWN_FOOD_FIRST_SUPPLEMENT_R1'
ROUTINE_OPS['REST']=REST_RECOVERY_KIND
MAX_ROUTINE_WINDOW=90
# Bounded existing world-defined cooperative contributions, not a general
# teamwork law. Common prior event identities still required for each pair.
JOINT_ROUTINE_COMPLEMENTS={
    'SING':{'SING','JOIN','MAKE_SPACE'},'PRACTICE':{'JOIN','MAKE_SPACE'},
    'JOIN':{'PRACTICE','SING','MAKE_SPACE'},'MAKE_SPACE':{'SING','PRACTICE','JOIN'},
    'SIGNAL':{'CARE','FEED'},'CARE':{'SIGNAL'},'FEED':{'SIGNAL'}}


def register_sourcefree_period_envelope(world,actors,spec):
    if type(spec) is not dict or spec.get('kind') not in KINDS:
        raise ValueError('ROUTINE_SOURCE_UNKNOWN_KIND')
    actor=spec.get('actor')
    location=spec.get('location')
    if actor not in actors or type(location) is not str or not location:
        raise ValueError('ROUTINE_SOURCE_UNREGISTERED_ACTOR_OR_SITE')
    if (world.get('positions',{}).get(actor)!=location
            or actors[actor].get('location')!=location):
        raise ValueError('ROUTINE_SOURCE_NOT_CURRENT_ACTOR_SITE')
    start=spec.get('start_clock')
    end=spec.get('end_clock')
    max_daily=spec.get('max_hours_per_active_day')
    if (type(start) is not int or type(end) is not int
            or start<world['clock'] or end<=start or end-start>3650):
        raise ValueError('ROUTINE_SOURCE_INVALID_TIME_WINDOW')
    if (type(max_daily) not in (int,float) or
            not 0<max_daily<=16):
        raise ValueError('ROUTINE_SOURCE_INVALID_HOUR_CEILING')
    if type(spec.get('description')) is not str or not spec['description'].strip():
        raise ValueError('ROUTINE_SOURCE_MISSING_EXPLICIT_PROPOSAL')
    developmental={}
    if 'preproject_exercise_ref' in spec:
        ref=spec['preproject_exercise_ref']
        op=spec.get('operation')
        if (spec['kind']!='QUALIFIED_ROUTINE_PRACTICE'
                or not preproject_exercise_basis(actors[actor],op,location,ref,world['clock'])):
            raise ValueError('PREPROJECT_SOURCE_NO_ACTUAL_OWN_EXERCISE')
        developmental={'preproject_exercise_ref':ref,'practice_operation':op}
    if 'practice_project_ref' in spec or 'project_exercise_ref' in spec:
        p=spec.get('practice_project_ref');x=spec.get('project_exercise_ref');op=spec.get('operation')
        if (developmental or spec['kind']!='QUALIFIED_ROUTINE_PRACTICE'
                or not qualified_project_exercise_basis(actors[actor],p,x,op,location,world['clock'])):
            raise ValueError('PROJECT_SOURCE_NO_ACTUAL_SELECTED_EXERCISE')
        developmental={'practice_project_ref':p,'project_exercise_ref':x,'practice_operation':op}
    if spec.get('operation')=='SING' and spec['kind']=='QUALIFIED_WAGE_LABOR' or 'remunerated_project_ref' in spec or 'prior_contribution_claim_index' in spec:
        from .labor_dependency import remunerated_contribution_basis,historical_remunerated_contribution
        pid=spec.get('remunerated_project_ref');index=spec.get('prior_contribution_claim_index')
        if developmental or spec['kind']!='QUALIFIED_WAGE_LABOR' or spec.get('operation')!='SING' or not isinstance(pid,str):
            raise ValueError('REMUNERATED_PERIOD_UNQUALIFIED_SOURCE_SCOPE')
        current=remunerated_contribution_basis(world,actors[actor],pid)
        prior=historical_remunerated_contribution(world,actor,index,actors[actor])
        if (not current or not prior or prior['site']!=location or prior['contract_ref']!=current['contract_ref']
                or world['material_claims'][index-1]['actual_acquired_contribution_basis']['project_ref']!=pid):
            raise ValueError('REMUNERATED_PERIOD_REQUIRES_ACTUAL_PRIOR_CONTRIBUTION')
        developmental={'remunerated_wage_source':{'project_ref':pid,'prior_contribution':prior,
            'registration_basis':current,'not_an_actor_election_of_future_daily_work':True}}
    # An explicitly bounded supplementary course is not inferred from age,
    # capacity, affection, or another actor's admission. It is a separate
    # fictional world premise, confined to one actual recipient and site.
    if 'feeding_policy' in spec:
        recipient=spec.get('recipient')
        if (spec['kind']!='QUALIFIED_MATERIAL_FEEDING'
                or spec['feeding_policy']!=SUPPLEMENTAL_FEEDING_POLICY
                or type(recipient) is not str or recipient==actor
                or recipient not in actors or world.get('positions',{}).get(recipient)!=location
                or actors[recipient].get('location')!=location):
            raise ValueError('SUPPLEMENTAL_FEEDING_UNQUALIFIED_SOURCE_SCOPE')
        developmental.update(feeding_policy=SUPPLEMENTAL_FEEDING_POLICY,
                             supplemental_recipient=recipient)
    key=stable_id('routine_sourcefree_envelope',{
        'world':world['id'],'actor':actor,'kind':spec['kind'],
        'location':location,'start':start,'end':end,
        'max_hours':float(max_daily) if 'remunerated_wage_source' in developmental else max_daily,'description':spec['description'],**developmental})
    if key in world.setdefault('routine_source_registry',{}):
        raise ValueError('ROUTINE_SOURCE_DUPLICATE')
    record={
        'id':key,'actor':actor,'location':location,
        'kind':spec['kind'],'from_clock':start,'through_clock':end,
        'max_hours_per_active_day':float(max_daily),
        'description':spec['description'],
        'evidence_class':SCENARIO_CLASS,
        'not_observed_daily_events':True,
        'does_not_authorize_PYAT_source_or_native_psyche':True,
        'coactor_willingness_not_proved':True,
        'no_actual_history_until_qualified_period_executed':True,
        'registered_at_world_clock':world['clock'],'grade':GRADE,**developmental,
    }
    world['routine_source_registry'][key]=record
    return record


def verify_qualified_period_envelope(world,process,start_clock,days):
    source=world.get('routine_source_registry',{}).get(
        process.get('source_ref'))
    if type(source) is not dict or source.get('evidence_class') not in (SCENARIO_CLASS,LIVED_CLASS,ADULT_TRIAL_CLASS):
        raise ValueError('HISTORICAL_PROCESS_UNREGISTERED_SOURCE_ENVELOPE')
    if (source.get('actor')!=process.get('actor')
            or source.get('kind')!=process.get('kind')
            or source.get('location')!=process.get('location')):
        raise ValueError('HISTORICAL_PROCESS_SOURCE_SCOPE_MISMATCH')
    if (start_clock<source['from_clock'] or
            start_clock+days>source['through_clock']):
        raise ValueError('HISTORICAL_PROCESS_SOURCE_TIME_OVERREACH')
    if source['evidence_class'] in (LIVED_CLASS,ADULT_TRIAL_CLASS):
        expected=source['process']
        actual={k:v for k,v in process.items() if k!='routine_window_application'}
        if actual!=expected:
            raise ValueError('LIVED_ROUTINE_SOURCE_PROCESS_MISMATCH')
    request=process.get('hours_per_active_day')
    if (type(request) not in (int,float) or
            request>source['max_hours_per_active_day']):
        raise ValueError('HISTORICAL_PROCESS_SOURCE_HOUR_OVERREACH')
    developmental={}
    if source.get('preproject_exercise_ref') is not None:
        if (process.get('preproject_exercise_ref')!=source['preproject_exercise_ref']
                or process.get('operation')!=source.get('practice_operation')
                or process.get('mode')!='SOLO_COMPONENT_PRACTICE'):
            raise ValueError('PREPROJECT_ROUTINE_SOURCE_SCOPE_MISMATCH')
        developmental={'preproject_exercise_ref':source['preproject_exercise_ref'],
                       'practice_operation':source['practice_operation']}
    elif 'preproject_exercise_ref' in process:
        raise ValueError('PREPROJECT_ROUTINE_UNREGISTERED_BASIS')
    if source.get('practice_project_ref') is not None:
        if (developmental or process.get('practice_project_ref')!=source['practice_project_ref']
                or process.get('project_exercise_ref')!=source['project_exercise_ref']
                or process.get('operation')!=source.get('practice_operation')
                or process.get('mode')!='SOLO_COMPONENT_PRACTICE'):
            raise ValueError('PROJECT_ROUTINE_SOURCE_SCOPE_MISMATCH')
        developmental={'practice_project_ref':source['practice_project_ref'],
                       'project_exercise_ref':source['project_exercise_ref'],
                       'practice_operation':source['practice_operation']}
    elif 'practice_project_ref' in process or 'project_exercise_ref' in process:
        raise ValueError('PROJECT_ROUTINE_UNREGISTERED_BASIS')
    if source.get('remunerated_wage_source') is not None:
        from .labor_dependency import qualified_remunerated_period_source
        scope=qualified_remunerated_period_source(world,source['id'])
        if (not scope or process.get('operation')!='SING' or process.get('remunerated_project_ref')!=scope['project_ref']
                or process.get('prior_contribution_claim_index')!=scope['prior_contribution']['claim_index']):
            raise ValueError('REMUNERATED_PERIOD_SOURCE_SCOPE_MISMATCH')
        developmental['remunerated_wage_source']=scope
    elif (source['kind']=='QUALIFIED_WAGE_LABOR' and process.get('operation')=='SING' or 'remunerated_project_ref' in process or 'prior_contribution_claim_index' in process):
        raise ValueError('REMUNERATED_PERIOD_UNREGISTERED_SOURCE')
    if 'remunerated_wage_source' in process or 'remunerated_wage_opening' in process:raise ValueError('REMUNERATED_PERIOD_BASIS_MUST_BE_OWNER_DERIVED')
    if source.get('feeding_policy') is not None:
        if (source['evidence_class']!=SCENARIO_CLASS
                or source['kind']!='QUALIFIED_MATERIAL_FEEDING'
                or source['feeding_policy']!=SUPPLEMENTAL_FEEDING_POLICY
                or process.get('recipient')!=source.get('supplemental_recipient')):
            raise ValueError('SUPPLEMENTAL_FEEDING_SOURCE_SCOPE_MISMATCH')
        developmental.update(feeding_policy=SUPPLEMENTAL_FEEDING_POLICY,
                             supplemental_recipient=source['supplemental_recipient'])
    if 'feeding_policy' in process or 'supplemental_recipient' in process:
        raise ValueError('SUPPLEMENTAL_FEEDING_POLICY_MUST_BE_SOURCE_OWNED')
    return {
        **developmental,'source_ref':source['id'],
        'source_grade':source['evidence_class'],
        'source_recorded_at':source['registered_at_world_clock'],
        'author_permission':('ADMITTED_ACTOR_LOCAL_SOURCEFREE_PROPOSAL_ONLY'
                             if source['evidence_class']==LIVED_CLASS
                             else 'ACTOR_ELECTED_ADULT_BOUNDED_TRIAL_ONLY' if source['evidence_class']==ADULT_TRIAL_CLASS
                             else 'EXPLICIT_SOURCEFREE_SCENARIO_ONLY'),
        'not_an_empirical_PYAT_warrant':True,
    }


SELF_MEAL_OUTCOMES={'ATE_OWNED_FOOD':'GIVER_HELD_FOOD',
    'ATE_INDEPENDENT_FOOD_COMMONS':'MUTUAL_AID_FOOD',
    'ATE_SHARED_HOUSEHOLD_FOOD':'SHARED_SITE_FOOD'}


def _adult_trial_meal_outcome(world,actor,site,e,path,event):
    """Actual personally received own meal; no public inference of private stock."""
    from .ordinary_occasions import _personally_lived_occurrence
    aid=actor['id'];clock=e['clock']
    own=_personally_lived_occurrence(world,actor,event,'EAT',site)
    if (own is None or own['episode_ref']!=e['id']
            or own['event_ref']!=path['event'] or own['experience_ref']!=path['experience_ref']):return None
    outcome=event.get('outcome')
    if outcome in SELF_MEAL_OUTCOMES:return outcome
    if outcome!='ATE_FOOD':return None
    selected=path.get('selected_self_meal_analytic_only')
    if type(selected) is not dict:return None
    origin=selected.get('food_source')
    if (selected.get('actor')!=aid or selected.get('clock')!=clock
            or selected.get('location')!=site or origin not in SELF_MEAL_OUTCOMES.values()
            or selected.get('option_ref')!=path.get('practical_option_ref')
            or not selected.get('option_ref')
            or selected.get('receipt_ref')!=stable_id('selected_self_meal',{'world':world['id'],
                'actor':aid,'clock':clock,'location':site,'source':origin})):return None
    return next(k for k,v in SELF_MEAL_OUTCOMES.items() if v==origin)


def _adult_trial_actual_sources(world,actor,site,now):
    """Existing own receipt and independent settlement; no three-event claim."""
    from .historical_symbolic_means import performed_episode
    from .types import digest
    aid=actor['id'];paths=actor.get('evidence_paths',[])
    episodes=actor.get('lived_genesis_episodes',[])
    for e in reversed(episodes):
        op=e.get('actor_felt_attempt');t=e.get('clock')
        if (e.get('actor')!=aid or e.get('location')!=site or op not in ('WORK','REST','EAT','BUY_FOOD')
                or type(t) is not int or not 0<=t<=now
                or e.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
                or e.get('selected_addressed_party_ref') is not None or e.get('selected_possible_end_trial_ref')
                or not performed_episode(actor,e)):continue
        event=e.get('event_ref');exp=e.get('experience_ref')
        if sum(x.get('event_ref')==event for x in episodes)!=1:continue
        ps=[p for p in paths if p.get('event')==event and p.get('experience_ref')==exp]
        if len(ps)!=1:continue
        path=ps[0]
        events=[x for x in world.get('public_history',[]) if x.get('actor')==aid
                and x.get('clock')==t and x.get('action')==op and x.get('status')=='PERFORMED']
        if len(events)!=1:continue
        outcome=events[0].get('outcome')
        if op=='WORK' and outcome=='MATERIAL_STOCK_PRODUCED' and events[0].get('controllerless_stock_group_ref'):
            from .material_provisioning import actual_controllerless_stock_beat
            if actual_controllerless_stock_beat(world,aid,t) is None:continue
        if op=='EAT':
            outcome=_adult_trial_meal_outcome(world,actor,site,e,path,events[0])
            if outcome is None:continue
        if op in ('REST','EAT') and path.get('purpose_status')=='ACTOR_POLICY_NO_ATTESTED_PROJECT_PURPOSE':
            if path.get('selected_project_ref') is not None or path.get('selected_project_refs')!=[]:continue
            if op=='REST' and outcome!='BODY_RESTED':continue
            project=None;origin=SELF_MEAL_OUTCOMES.get(outcome) if op=='EAT' else None;seller=None
        else:
            row=path.get('routine_exercise_analytic_only')
            # Pre-H285 actual controllerless work had no specialized analytic
            # receipt. Reuse the actual existing own episode, selection and
            # operational/lived project history; never backfill an event.
            if (row is None and op=='WORK' and outcome=='MATERIAL_STOCK_PRODUCED'
                    and path.get('purpose_status')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
                    and type(path.get('selected_project_ref')) is str
                    and path.get('selected_project_refs')==[path['selected_project_ref']]):
                row={'actor':aid,'operation':op,'location':site,'clock':t,
                     'event_ref':event,'experience_ref':exp,'project_ref':path['selected_project_ref'],
                     'recipient':None,'food_origin':None,'controllerless_work_anchor':True}
            if (type(row) is not dict or any(row.get(k)!=v for k,v in
                    {'actor':aid,'operation':op,'location':site,'clock':t,
                     'event_ref':event,'experience_ref':exp}.items())
                    or row.get('recipient') is not None or row.get('coactivity_partner') or row.get('coactivity_group')
                    or path.get('purpose_status')!='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
                    or path.get('selected_project_ref')!=row.get('project_ref')):continue
            project=row['project_ref']
            matches=[p for p in actor.get('projects',[]) if p.get('id')==project]
            if len(matches)!=1:continue
            p=matches[0]
            if p.get('status','active')!='active' or op not in p.get('means',[]):continue
            from .bounded_adult_history import adult_basis_available
            if not adult_basis_available(actor,p.get('adult_historical_basis')):continue
            rows=[x for x in p.get('operational_history',[]) if x.get('event')==event
                  and x.get('operation')==op and x.get('performed_status')=='PERFORMED'
                  and x.get('intent_attribution')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
                  and x.get('objective_outcome')==outcome]
            lived=[x for x in p.get('lived_attempt_history',[]) if x.get('event')==event and x.get('attempted_operation')==op]
            if len(rows)!=1 or len(lived)!=1:continue
            origin=row.get('food_origin');seller=row.get('market_seller')
        if op=='WORK' and outcome not in ('PRODUCED_GOODS_CONTROLLED_BY_OTHER','MATERIAL_STOCK_PRODUCED'):continue
        if op=='REST' and outcome!='BODY_RESTED':continue
        if op=='EAT' and (origin not in ('GIVER_HELD_FOOD','MUTUAL_AID_FOOD','SHARED_SITE_FOOD') or {'ATE_OWNED_FOOD':'GIVER_HELD_FOOD','ATE_INDEPENDENT_FOOD_COMMONS':'MUTUAL_AID_FOOD',
                'ATE_SHARED_HOUSEHOLD_FOOD':'SHARED_SITE_FOOD'}.get(outcome)!=origin):continue
        if op=='BUY_FOOD' and (outcome!='FOOD_PURCHASED' or type(seller) is not str or seller==aid):continue
        yield {'operation':op,'project_ref':project,'origin':origin,'seller':seller,
               **({'work_outcome':outcome} if op=='WORK' else {}),
               'source':{'kind':'ONE_ACTUAL_OWN_EXERCISE_NOT_RECURRENT_ROUTINE','event_ref':event,
                    'experience_ref':exp,'episode_ref':e['id'],'path_digest':digest(path),
                    'public_event_digest':digest(events[0]),'clock':t}}


def adult_trial_course_options(world,actor,days):
    """First compressed trial, from own actual or constructed antecedents.

    Existing recurrent sources take precedence at the same local operation.
    This is not a new acquired routine; the period writer owns actual material
    results. The bounded hour alternatives are provisional research doses,
    not inferred hours of past work or an empirical physiological law.
    """
    if type(days) is not int or not 1<=days<=ADULT_TRIAL_MAX_DAYS or actor.get('role')!='adult':return []
    aid=actor['id'];now=world['clock'];site=world.get('positions',{}).get(aid)
    if site not in world.get('sites',{}) or actor.get('location')!=site:return []
    from .bounded_adult_history import fictional_adult_practice_sources,adult_basis_available
    from .types import digest
    from .world import _effective_material_controller
    from .labor_dependency import work_permission
    from .material_provisioning import current_feeding_sources
    blocked_ops={r.get('operation') for r in world.get('routine_source_registry',{}).values()
                 if r.get('evidence_class')==LIVED_CLASS and r.get('actor')==aid and r.get('location')==site
                 and r['from_clock']<=now<r['through_clock']}
    candidates={}
    for row in _adult_trial_actual_sources(world,actor,site,now):
        key=(row['operation'],row['project_ref'],row['origin'],row['seller'],row.get('work_outcome'))
        candidates.setdefault(key,row)
    # Constructed aggregate WORK is a fictional antecedent, not a forged
    # event. Only the present independently existing wage relation can fund it.
    practice=[r for r in fictional_adult_practice_sources(actor) if r['operation']=='WORK' and r['location']==site]
    if practice:
        for p in actor.get('projects',[]):
            if (p.get('status','active')=='active' and 'WORK' in p.get('means',[])
                    and adult_basis_available(actor,p.get('adult_historical_basis'))):
                candidates.setdefault(('WORK',p['id'],None,None,None),
                    {'operation':'WORK','project_ref':p['id'],'origin':None,'seller':None,
                     'source':{'kind':'CONSTRUCTED_AGGREGATE_ANTECEDENT_NOT_ACTUAL_EVENT',
                        'practice_sources':[{'ref':r['id'],'digest':digest(r)} for r in practice]}})
    out=[]
    for row in candidates.values():
        op=row['operation'];project=row['project_ref']
        if op in blocked_ops or not eligible(actor['body'],op)[0]:continue
        controller,error=_effective_material_controller(world,site,world['sites'][site])
        kind=ROUTINE_OPS[op];stock_basis=None
        if op=='WORK':
            if row.get('work_outcome')=='MATERIAL_STOCK_PRODUCED':
                from .material_provisioning import controllerless_stock_opening
                from .material_conjunction import qualify_aggregate_material_gate
                stock_basis=controllerless_stock_opening(world,aid,site)
                if stock_basis is None:continue
                gate=qualify_aggregate_material_gate(world,aid,site,'WORK',now,days)
                if gate is not None and gate['decision'] in ('BLOCKED','UNRESOLVED'):continue
                kind=STOCK_KIND
            elif (error or not controller or controller==aid or world['institutions'].get(controller,{}).get('controls')!=site
                    or world['sites'][site].get('controller')!=controller
                    or work_permission(world,aid,site) not in ('QUALIFIED_WORK_CONTRACT_ACTIVE','NO_ADDITIONAL_CONTRACT_REGIME')):continue
        if op=='EAT' and row['origin'] not in current_feeding_sources(world,aid,site,self_meal=True):continue
        if op=='BUY_FOOD' and (error or controller!=row['seller']):continue
        hours=(1.,2.,4.) if op in ('WORK','REST') else (.5,1.)
        for h in hours:
            q={'actor':aid,'location':site,'operation':op,'project_ref':project,
               'kind':kind,'start_clock':now,'days':days,
               **({'controllerless_stock_contract_basis':copy(stock_basis)} if stock_basis is not None else {}),
               'hours_per_active_day':h,'provisional_exposure_fraction':1.,
               'adult_trial_basis':copy(row['source']),
               'ordinary_own_basis_status':'BOUNDED_ADULT_TRIAL_NOT_ACQUIRED_REPETITION',
               'future_release_and_material_success_not_guaranteed':True,
               'source_grade':ADULT_TRIAL_CLASS,
               **({'supply_origin':row['origin'],'food_units_per_active_day':1.} if op in ('EAT','BUY_FOOD') else {}),
               **({'market_seller':row['seller']} if op=='BUY_FOOD' else {})}
            q['source_ref']=stable_id('adult_trial_source',q)
            q['option_id']=stable_id('prospective_ordinary_own_course',q)
            out.append(q)
    return out


def adult_trial_process(option):
    q=option
    p={'kind':q['kind'],'actor':q['actor'],'location':q['location'],'source_ref':q['source_ref'],
       'routine_project_ref':q['project_ref'],'hours_per_active_day':q['hours_per_active_day'],
       'provisional_exposure_fraction':q['provisional_exposure_fraction']}
    for key in ('supply_origin','food_units_per_active_day','market_seller','controllerless_stock_contract_basis'):
        if key in q:p[key]=q[key]
    return p


def register_elected_adult_trial(world,actor,days,process,receipt):
    """Called only after all actors elect on the common immutable entry cut."""
    ref=process.get('ordinary_own_course_option_ref')
    options=[q for q in adult_trial_course_options(world,actor,days) if q['option_id']==ref]
    if len(options)!=1 or receipt.get('actor')!=actor['id'] or ref not in receipt['selected_option_ids']:
        raise ValueError('ADULT_TRIAL_UNISSUED_ELECTION')
    q=options[0];p=adult_trial_process(q)
    if (process!={**p,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE','ordinary_own_course_option_ref':ref}
            or receipt.get('id')!=stable_id('prospective_policy_election',{k:v for k,v in receipt.items() if k!='id'})
            or not any(o.get('scope')=='ORDINARY_OWN' and o.get('option')==q for o in receipt['issued_options'])):
        raise ValueError('ADULT_TRIAL_ELECTION_DIVERGENCE')
    registry=world.setdefault('routine_source_registry',{})
    if q['source_ref'] in registry:raise ValueError('ADULT_TRIAL_DUPLICATE_SOURCE')
    registry[q['source_ref']]={'id':q['source_ref'],'actor':q['actor'],'location':q['location'],
        'kind':q['kind'],'operation':q['operation'],'from_clock':q['start_clock'],
        'through_clock':q['start_clock']+q['days'],'max_hours_per_active_day':q['hours_per_active_day'],
        'process':p,'adult_trial_option':copy(q),'policy_election_ref':receipt['id'],
        'evidence_class':ADULT_TRIAL_CLASS,'registered_at_world_clock':world['clock'],
        'not_observed_daily_events':True,'no_actual_history_until_qualified_period_executed':True,'grade':GRADE}


def adult_trial_envelope_matches(world,process):
    """The selected distinct trial source, never a LIVED_CLASS impersonation."""
    src=world.get('routine_source_registry',{}).get(process.get('source_ref'),{})
    q=process.get('ordinary_own_course_election_basis')
    if (src.get('evidence_class')!=ADULT_TRIAL_CLASS or type(q) is not dict
            or not {'kind','actor','location','source_ref','project_ref','operation','start_clock','days','hours_per_active_day','provisional_exposure_fraction'}<=set(q)
            or type(q.get('start_clock')) is not int or type(q.get('days')) is not int or not 1<=q['days']<=ADULT_TRIAL_MAX_DAYS
            or q.get('ordinary_own_basis_status')!='BOUNDED_ADULT_TRIAL_NOT_ACQUIRED_REPETITION'
            or src.get('adult_trial_option')!=q or process.get('ordinary_own_course_option_ref')!=q.get('option_id')
            or q.get('source_grade')!=ADULT_TRIAL_CLASS
            or q.get('option_id')!=stable_id('prospective_ordinary_own_course',{k:v for k,v in q.items() if k!='option_id'})
            or q.get('source_ref')!=stable_id('adult_trial_source',{k:v for k,v in q.items() if k not in ('source_ref','option_id')})
            or src.get('id')!=q.get('source_ref') or src.get('process')!=adult_trial_process(q)
            or type(src.get('policy_election_ref')) is not str
            or src.get('registered_at_world_clock')!=q.get('start_clock')
            or src.get('from_clock')!=q.get('start_clock')
            or src.get('through_clock')!=q.get('start_clock')+q.get('days')
            or any(process.get(k)!=v for k,v in src['process'].items() if k not in ('hours_per_active_day','provisional_exposure_fraction'))
            or process.get('contingent_on_guardian_release') or process.get('release_course_option_ref')
            or process.get('company_course_option_ref')):return False
    actual=(process.get('hours_per_active_day'),process.get('provisional_exposure_fraction'))
    expected=(q['hours_per_active_day'],q['provisional_exposure_fraction'])
    if process.get('aggregate_work_capacity') and q['operation']=='WORK':
        return all(type(v) in (int,float) and isfinite(v) and v>0 for v in actual) and actual[0]*actual[1]<=expected[0]*expected[1]
    return actual==expected


def routine_exercise_receipt(actor,experience,event_ref):
    """Conserve the actual actor-selected particular course, not a model's diary.

    The operation must be performed, its purpose selected, and the same
    project must have its real operational and personally lived receipt.
    An assisted exercise cannot establish an independently reproducible
    solitary routine. Care is unilateral contribution, not recipient consent.
    """
    aid=actor['id'];op=experience.get('own_action');clock=experience.get('clock')
    sel=experience.get('own_practical_selection') or {}
    refs=sel.get('selected_project_refs',[])
    partner=experience.get('reciprocated_partner')
    group=experience.get('own_ensemble_group_basis')
    # An ensemble cannot become a solitary or dyadic routine through an
    # incomplete sensory receipt or an independently refused contribution.
    if experience.get('own_ensemble_occasion') and not group:return None
    if (experience.get('actor')!=aid or (op not in ROUTINE_OPS and not (op in JOINT_ROUTINE_COMPLEMENTS and partner)
            and not (group and op in ('SING','JOIN','MAKE_SPACE')))
            or experience.get('status')!='PERFORMED'
            or experience.get('participated') is not True
            or type(clock) is not int or clock<0
            or sel.get('actor')!=aid
            or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
            or len(refs)!=1 or sel.get('possible_end_trial') is not None):
        return None
    site=experience.get('location')
    if not isinstance(site,str) or not site:return None
    project=next((p for p in actor.get('projects',[]) if p['id']==refs[0]),None)
    if not project or project.get('status','active')!='active' or op not in project.get('means',[]):
        return None
    rows=[x for x in project.get('operational_history',[]) if x.get('event')==event_ref
          and x.get('operation')==op and x.get('performed_status')=='PERFORMED'
          and x.get('intent_attribution')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE']
    if len(rows)!=1:return None
    if op=='WORK' and rows[0].get('objective_outcome') not in ('PRODUCED_GOODS_CONTROLLED_BY_OTHER','MATERIAL_STOCK_PRODUCED'):
        return None
    if op=='REST' and rows[0].get('objective_outcome')!='BODY_RESTED':
        return None
    felt=experience.get('felt_enactment') or {}
    if felt.get('attempted_operation')!=op or felt.get('objective_result_not_inferred') is not True:
        return None
    recipient=(sel.get('world_request') or {}).get('addressed_party_ref')
    if group:
        members=group.get('members')
        if (partner is not None or recipient is not None or project.get('addressed_party_ref') is not None
                or op not in ('SING','JOIN','MAKE_SPACE')
                or type(members) is not list or not 3<=len(members)<=5 or members!=sorted(set(members))
                or aid not in members or type(group.get('ensemble_occurrence_ref')) is not str
                or rows[0].get('objective_outcome')!='PLURAL_VOCAL_ACTIVITY_PERFORMED'):
            return None
    elif partner is not None:
        # An actual independently selected addressed project and personally
        # encountered coactivity, not an invitation, presence or support label.
        if (op not in JOINT_ROUTINE_COMPLEMENTS or type(partner) is not str
                or partner==aid or recipient!=partner
                or project.get('addressed_party_ref')!=partner
                or not any(c.get('kind')=='coactor_present' and c.get('source_actor')==partner
                           for c in experience.get('perceived_cues',[]))):
            return None
    elif op in ('CARE','FEED'):
        if type(recipient) is not str or recipient==aid or project.get('addressed_party_ref')!=recipient:
            return None
    elif recipient is not None:return None
    origin=None;market_seller=None
    if op=='BUY_FOOD':
        purchase=rows[0].get('object_transformation',{}).get('material_purchase_basis')
        if (rows[0].get('objective_outcome')!='FOOD_PURCHASED' or not purchase
                or purchase.get('buyer')!=aid or purchase.get('site')!=site
                or purchase.get('kind')!='FOOD_PURCHASE'
                or purchase.get('goods_transferred')!=1
                or type(purchase.get('seller')) is not str or purchase['seller']==aid):
            return None
        market_seller=purchase['seller'];origin='SITE_MARKET_PURCHASE'
    if op=='EAT':
        # Existing operational history records the actual world outcome of
        # the actor's selected project. No future ownership or food inferred.
        origin={'ATE_OWNED_FOOD':'GIVER_HELD_FOOD',
                'ATE_INDEPENDENT_FOOD_COMMONS':'MUTUAL_AID_FOOD',
                'ATE_SHARED_HOUSEHOLD_FOOD':'SHARED_SITE_FOOD'}.get(rows[0].get('objective_outcome'))
        if origin is None or (origin=='SHARED_SITE_FOOD' and site!='home'):return None
    if op=='FEED':
        if 'CARE' not in project.get('means',[]):return None
        feeds=[x for x in actor.get('performed_feeding_events',[])
               if x.get('event_ref')==event_ref and x.get('giver')==aid
               and x.get('recipient')==recipient and x.get('site')==site
               and x.get('original_action_was_actor_selected') is True]
        if len(feeds)!=1:return None
        origin=feeds[0].get('material_food_source')
        if origin not in ('GIVER_HELD_FOOD','MUTUAL_AID_FOOD','SHARED_SITE_FOOD'):return None
    return {'actor':aid,'project_ref':project['id'],'operation':op,'location':site,
            **({'controllerless_work_anchor':True} if op=='WORK' and rows[0]['objective_outcome']=='MATERIAL_STOCK_PRODUCED' else {}),
            'recipient':recipient,'food_origin':origin,
            **({'market_seller':market_seller} if market_seller else {}),
            **({'coactivity_group':copy(group['members']),
                'ensemble_occurrence_ref':group['ensemble_occurrence_ref']} if group else {}),
            **({'coactivity_partner':partner} if partner else {}),'event_ref':event_ref,'experience_ref':experience['ref'],
            'clock':clock,'not_future_undertaking_or_observed_daily_history':True}


def possible_recurrent_routines(actor,experience,event_ref):
    """A repeated lived course licenses a bounded semantic nomination.

    It does not force the actor into a routine or infer future repetition.
    Distinct sources, same particular project/operation/site/recipient.
    Renewal needs fresh actual repetitions after the prior admission.
    """
    current=routine_exercise_receipt(actor,experience,event_ref)
    if current is None:return []
    project=next(p for p in actor['projects'] if p['id']==current['project_ref'])
    # A practical course is situated: an actual local series can establish
    # a distinct practice at a second site while the original course stands.
    # This is not transfer of competence, permission, assent or prior hours.
    # The existing source receipt/period gate only executes the occupied site.
    # Limit this construction to component practice. Work, care, provisioning
    # and recovery retain their prior exclusions and material source rules.
    # Distinct particular reciprocal/plural relationships at one site keep
    # their existing separation; same-site duplicate admission stays refused.
    all_routines=[row for p in actor['projects'] for row in p.get('recurrent_routines',[])
                  if row.get('operation')==current['operation']
                  and not (current['operation'] in ('PRACTICE','SING','JOIN','MAKE_SPACE')
                           and type(row.get('location')) is str
                           and row['location']!=current['location'])
                  # Distinct solo practice projects are distinct acquired purposes.
                  # Admission does not elect either course or widen the shared time slot.
                  and not (current['operation']=='PRACTICE'
                           and row.get('project_ref')!=current['project_ref']
                           and not any(x.get(k) for x in (row,current)
                                       for k in ('coactivity_partner','coactivity_group','recipient')))
                  and not (row.get('project_ref')!=current['project_ref']
                           and current.get('coactivity_partner') and row.get('coactivity_partner')
                           and row['coactivity_partner']!=current['coactivity_partner'])
                  # An enduring purpose can recruit a newly exercised roster.
                  # Same roster still excludes duplicate standing courses;
                  # each different roster needs its own three actual anchors.
                  and not (current['operation'] in ('SING','JOIN','MAKE_SPACE')
                           and current.get('coactivity_group') and row.get('coactivity_group')
                           and row['coactivity_group']!=current['coactivity_group'])]
    clock=current['clock']
    # A retired claim has no future standing. A new course requires three
    # new particular exercises after retirement, not revival of its source.
    if any(x.get('through_clock',0)>clock and
           effective_routine_dose(x)['state']!='RETIRED' for x in all_routines):return []
    last=max((max(x.get('admitted_clock',-1),
                  x['revisions'][-1]['clock'] if x.get('revisions') and
                  effective_routine_dose(x)['state']=='RETIRED' else -1)
              for x in all_routines),default=-1)
    keys=('actor','project_ref','operation','location','recipient','food_origin')
    if current.get('controllerless_work_anchor'):keys+=('controllerless_work_anchor',)
    if current.get('coactivity_partner'):keys+=('coactivity_partner',)
    if current.get('market_seller'):keys+=('market_seller',)
    if current.get('coactivity_group'):keys+=('coactivity_group',)
    paths=actor.get('evidence_paths',[])
    prior=[]
    for path in reversed(paths):
        row=path.get('routine_exercise_analytic_only')
        if (not isinstance(row,dict) or bool(row.get('controllerless_work_anchor'))!=bool(current.get('controllerless_work_anchor')) or not all(row.get(k)==current[k] for k in keys)
                or row.get('coactivity_partner')!=current.get('coactivity_partner')
                or row.get('coactivity_group')!=current.get('coactivity_group')
                or row.get('event_ref')!=path.get('event')
                or row.get('experience_ref')!=path.get('experience_ref')
                or type(row.get('clock')) is not int
                or not last<row['clock']<clock):
            continue
        event=row['event_ref']
        if not any(x.get('event')==event and x.get('operation')==current['operation']
                   and x.get('performed_status')=='PERFORMED'
                   and x.get('intent_attribution')=='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
                   for x in project.get('operational_history',[])):
            continue
        if not any(x.get('event')==event and x.get('attempted_operation')==current['operation']
                   for x in project.get('lived_attempt_history',[])):
            continue
        if not any(x['event_ref']==event for x in prior):prior.append(row)
        if len(prior)==2:break
    if len(prior)<2:return []
    basis={k:current[k] for k in keys}
    basis.update({'exercises':copy(list(reversed(prior))+[current]),
                  'admission_event_ref':event_ref})
    return [{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':basis,
             'maximum_window_days':MAX_ROUTINE_WINDOW,
             'maximum_hours_per_active_day':4.,
             **({'maximum_food_units_per_active_day':1.} if current['operation'] in ('FEED','EAT','BUY_FOOD') else {}),
             'not_actor_self_report_or_proof_of_future_repetition':True}]


def admit_recurrent_routine(actor,experience,event_ref,candidate):
    """Typed admission into the existing particular project, not a new psyche."""
    basis=candidate.get('basis')
    if not isinstance(basis,dict):raise ValueError('LIVED_ROUTINE_CANDIDATE_CONTRACT')
    fields={'kind','basis','window_days','hours_per_active_day','provisional_exposure_fraction'}
    if basis.get('operation') in ('FEED','EAT','BUY_FOOD'):fields.add('food_units_per_active_day')
    if set(candidate)!=fields:raise ValueError('LIVED_ROUTINE_CANDIDATE_CONTRACT')
    if not any(x['basis']==basis for x in possible_recurrent_routines(actor,experience,event_ref)):
        raise ValueError('LIVED_ROUTINE_UNQUALIFIED_BASIS')
    days=candidate['window_days'];hours=candidate['hours_per_active_day']
    fraction=candidate['provisional_exposure_fraction']
    if (type(days) is not int or not 1<=days<=MAX_ROUTINE_WINDOW
            or type(hours) not in (int,float) or not isfinite(hours) or not 0<hours<=4
            or type(fraction) not in (int,float) or not isfinite(fraction) or not 0<fraction<=1):
        raise ValueError('LIVED_ROUTINE_UNQUALIFIED_DOSE')
    food=candidate.get('food_units_per_active_day')
    if food is not None and (type(food) not in (int,float) or not isfinite(food)
                              or not 0<food<=1 or round(food,5)!=food):
        raise ValueError('LIVED_ROUTINE_UNQUALIFIED_FOOD_DOSE')
    if basis['operation'] in ('FEED','EAT','BUY_FOOD') and food is None:
        raise ValueError('LIVED_ROUTINE_UNQUALIFIED_FOOD_DOSE')
    project=next(p for p in actor['projects'] if p['id']==basis['project_ref'])
    clock=experience['clock']
    ref=stable_id('lived_routine',{'actor':actor['id'],'event':event_ref,'candidate':candidate})
    row={'id':ref,'actor':actor['id'],'project_ref':project['id'],
         'operation':basis['operation'],'location':basis['location'],
         'recipient':basis['recipient'],'food_origin':basis['food_origin'],
         **({'controllerless_work_anchor':True} if basis.get('controllerless_work_anchor') else {}),
         **({'market_seller':basis['market_seller']} if basis.get('market_seller') else {}),
         **({'coactivity_partner':basis['coactivity_partner']} if basis.get('coactivity_partner') else {}),
         **({'coactivity_group':copy(basis['coactivity_group'])} if basis.get('coactivity_group') else {}),
         **({'food_units_per_active_day':food} if food is not None else {}),'admitted_clock':clock,'through_clock':clock+days,
         'hours_per_active_day':hours,'provisional_exposure_fraction':fraction,
         'basis':copy(basis),'grade':LIVED_CLASS,
         'future_coverage_requires_actual_qualification':True}
    project.setdefault('recurrent_routines',[]).append(row)
    return {'kind':'ACQUIRE_RECURRENT_ROUTINE','status':'ADMITTED_SOURCEFREE_FICTIONAL',
            'routine_ref':ref,'project_ref':project['id'],'grade':LIVED_CLASS}


def _qualify_plural_course_anchors(world, row):
    """The same particular group must remain bound to its actual occasions.

    A second ensemble is a different course, not a substitute member set.
    Reuse the recorded actor-owned admission and world occurrence; neither
    the roster label nor a fabricated shared event identity can license time.
    """
    group=row['coactivity_group'];aid=row['actor'];op=row['operation'];site=row['location']
    exercises=row['basis']['exercises']
    if (type(group) is not list or not 3<=len(group)<=5 or group!=sorted(set(group))
            or aid not in group or len(exercises)!=3
            or len({x.get('event_ref') for x in exercises})!=3
            or len({x.get('ensemble_occurrence_ref') for x in exercises})!=3):
        raise ValueError('LIVED_PLURAL_ROUTINE_WORLD_ANCHOR_MISMATCH')
    for exercise in exercises:
        if (exercise.get('actor')!=aid or exercise.get('operation')!=op
                or exercise.get('location')!=site or exercise.get('coactivity_group')!=group
                or exercise.get('project_ref')!=row['project_ref']):
            raise ValueError('LIVED_PLURAL_ROUTINE_WORLD_ANCHOR_MISMATCH')
        rows=[q for q in world.get('ensemble_occurrences',[])
              if q['id']==exercise.get('ensemble_occurrence_ref')]
        if len(rows)!=1:raise ValueError('LIVED_PLURAL_ROUTINE_WORLD_ANCHOR_MISMATCH')
        occurrence=rows[0]
        contributions=occurrence['actual_contributions']
        joined=sorted(x['actor'] for x in contributions if x['status']=='PERFORMED' and x['action']!='REFUSE')
        if (occurrence['joined_actor_refs']!=group or joined!=group
                or occurrence['location']!=site or occurrence['clock']!=exercise['clock']
                or occurrence['id']!=stable_id('ensemble_occurrence',{'world':world['id'],
                    'clock':occurrence['clock'],'principal':occurrence['principal'],'contributions':contributions})
                or not any(c['actor']==aid and c['status']=='PERFORMED' and c['action']==op for c in contributions)):
            raise ValueError('LIVED_PLURAL_ROUTINE_WORLD_ANCHOR_MISMATCH')


def _controllerless_work_anchors(world,actor,row):
    """Requalify three actually selected works, never three modeled periods."""
    from .types import digest
    basis=row['basis'];aid=actor['id'];site=row['location'];project=row['project_ref']
    exercises=basis['exercises'];anchors=[]
    if (row.get('controllerless_work_anchor') is not True or basis.get('controllerless_work_anchor') is not True
            or len(exercises)!=3 or len({x.get('event_ref') for x in exercises})!=3):
        raise ValueError('STOCK_ROUTINE_ANCHOR_ESTATE')
    for x in exercises:
        if (x.get('actor'),x.get('location'),x.get('operation'),x.get('project_ref'),x.get('controllerless_work_anchor'))!=(aid,site,'WORK',project,True):
            raise ValueError('STOCK_ROUTINE_ANCHOR_SCOPE')
        paths=[p for p in actor.get('evidence_paths',[]) if p.get('event')==x['event_ref'] and p.get('experience_ref')==x['experience_ref']
               and p.get('routine_exercise_analytic_only')==x]
        events=[e for e in world.get('public_history',[]) if e.get('actor')==aid and e.get('clock')==x['clock']
                and e.get('action')=='WORK' and e.get('status')=='PERFORMED' and e.get('outcome')=='MATERIAL_STOCK_PRODUCED']
        if len(paths)!=1 or len(events)!=1:raise ValueError('STOCK_ROUTINE_ACTUAL_OWN_ANCHOR_MISSING')
        if events[0].get('controllerless_stock_group_ref'):
            from .material_provisioning import actual_controllerless_stock_beat
            if actual_controllerless_stock_beat(world,aid,x['clock']) is None:raise ValueError('STOCK_ROUTINE_DETAILED_SETTLEMENT_DIVERGENCE')
        anchors.append({'event_ref':x['event_ref'],'clock':x['clock'],'experience_ref':x['experience_ref'],
                        'path_digest':digest(paths[0]),'public_event_digest':digest(events[0])})
    if [q['clock'] for q in anchors]!=sorted({q['clock'] for q in anchors}) or anchors[-1]['clock']!=row['admitted_clock']:
        raise ValueError('STOCK_ROUTINE_ANCHOR_CHRONOLOGY')
    return anchors


def register_admitted_routine(world,actor,report,event_ref):
    """Register the exact admitted course in the EXISTING world source registry.

    Called inside the same runtime transaction, not from a visitor or external
    author API. The source asserts an aggregate research premise only.
    No new event, actor consent, institutional permission or witnessed day.
    """
    project=next((p for p in actor['projects'] if p['id']==report['project_ref']),None)
    rows=[] if project is None else [x for x in project.get('recurrent_routines',[])
                                      if x['id']==report['routine_ref']]
    if len(rows)!=1:raise ValueError('LIVED_ROUTINE_NO_ADMITTED_RECORD')
    row=rows[0];op=row['operation'];aid=actor['id'];site=row['location']
    if (row['basis']['admission_event_ref']!=event_ref or row['admitted_clock']!=world['clock']
            or world.get('positions',{}).get(aid)!=site
            or actor['location']!=site or op not in project.get('means',[])):
        raise ValueError('LIVED_ROUTINE_SOURCE_BOUNDARY_MISMATCH')
    if (op in ('CARE','FEED') or row.get('coactivity_partner')) and world.get('positions',{}).get(row['recipient'])!=site:
        raise ValueError('LIVED_ROUTINE_CARE_RECIPIENT_NOT_PRESENT')
    ref=row['id']
    registry=world.setdefault('routine_source_registry',{})
    if ref in registry:raise ValueError('LIVED_ROUTINE_DUPLICATE_SOURCE')
    process={'kind':ROUTINE_OPS.get(op,'QUALIFIED_ROUTINE_PRACTICE'),'actor':aid,'location':site,'source_ref':ref,
             'routine_project_ref':project['id'],'hours_per_active_day':row['hours_per_active_day'],
             'provisional_exposure_fraction':row['provisional_exposure_fraction']}
    stock_anchors=None
    if row.get('controllerless_work_anchor'):
        stock_anchors=_controllerless_work_anchors(world,actor,row)
        process['kind']=STOCK_KIND
    if row.get('coactivity_partner'):process['coactivity_partner']=row['coactivity_partner']
    if row.get('coactivity_group'):
        group=row['coactivity_group']
        _qualify_plural_course_anchors(world,row)
        process['coactivity_group']=copy(group)
    if op in ('CARE','FEED'):process['recipient']=row['recipient']
    if op in ('FEED','EAT','BUY_FOOD'):process.update({'supply_origin':row['food_origin'],
                            'food_units_per_active_day':row['food_units_per_active_day']})
    if op=='BUY_FOOD':process['market_seller']=row['market_seller']
    if process['kind']=='QUALIFIED_ROUTINE_PRACTICE':
        process.update({'operation':op,'mode':'SOLO_COMPONENT_PRACTICE'})
        if row.get('coactivity_group'):
            process['mode']='PLURAL_COMPONENT_PRACTICE'
        if row.get('coactivity_partner'):
            process.update({'mode':'RECIPROCAL_COMPONENT_PRACTICE',
                            'coactivity_partner':row['coactivity_partner']})
    record={'id':ref,'actor':aid,'location':site,'kind':process['kind'],
            'from_clock':row['admitted_clock'],'through_clock':row['through_clock'],
            'max_hours_per_active_day':row['hours_per_active_day'],
            'description':'Bounded actor-history-conditioned ordinary-life premise',
            'evidence_class':LIVED_CLASS,'process':process,'operation':op,
            'admission_event_ref':event_ref,
            'basis_event_refs':[x['event_ref'] for x in row['basis']['exercises']],
            **({'controllerless_work_anchors':stock_anchors} if stock_anchors is not None else {}),
            'registered_at_world_clock':world['clock'],
            'not_observed_daily_events':True,'coactor_willingness_not_proved':True,
            'does_not_authorize_PYAT_source_or_native_psyche':True,
            'no_actual_history_until_qualified_period_executed':True,'grade':GRADE}
    registry[ref]=record
    return ref


def acquired_routine_processes(world):
    """Read bounded future/active premises from the existing source registry."""
    clock=world['clock']
    return [copy(x['process']) for _,x in sorted(world.get('routine_source_registry',{}).items())
            if x.get('evidence_class')==LIVED_CLASS and x.get('through_clock',0)>clock]


def live_routine_situational_reason(world,actors,process):
    """Check exact continuing project, body and institutional circumstances.

    The existing aggregate allocator still owns all time, labor and material
    settlement. A withheld premise is neither a failure experienced by its
    actor nor an assertion that future relief or consent is impossible.
    """
    row=world['routine_source_registry'][process['source_ref']]
    if row['evidence_class']!=LIVED_CLASS:return None
    a=actors[process['actor']];op=row['operation']
    matches=[p for p in a.get('projects',[]) if p['id']==process['routine_project_ref']]
    if len(matches)!=1:return 'PARTICULAR_PROJECT_NOT_AVAILABLE'
    project=matches[0]
    if project.get('status','active')!='active' or op not in project.get('means',[]):
        return 'PARTICULAR_PROJECT_NO_LONGER_RECRUITS_OPERATION'
    # Typed source standing, including an earlier aggregate, is not a
    # permanent permit for an otherwise invalid current routine.
    ends=[e for e in a.get('possible_ends',[]) if e.get('id')==project.get('possible_end_ref')]
    if ((project.get('takeup_evidence') or {}).get('ordinary_course_takeup_basis') is not None
            or any(e.get('ordinary_course_end_basis') is not None for e in ends)):
        from .ordinary_course_formation import ordinary_project_world_available
        if not ordinary_project_world_available(world,a,project,process['location'],world['clock']):
            return 'PARTICULAR_ORDINARY_PROJECT_SOURCE_UNAVAILABLE' 
    receipts=[x for x in project.get('recurrent_routines',[]) if x.get('id')==row['id']]
    if (len(receipts)!=1 or receipts[0]['through_clock']!=row['through_clock']
            or receipts[0]['basis']['admission_event_ref']!=row['admission_event_ref']):
        raise ValueError('LIVED_ROUTINE_ACTOR_WORLD_SOURCE_DIVERGENCE')
    if row['kind']==STOCK_KIND:
        from .material_provisioning import controllerless_stock_opening
        anchors=_controllerless_work_anchors(world,a,receipts[0])
        if row.get('controllerless_work_anchors')!=anchors:
            raise ValueError('STOCK_ROUTINE_ACTOR_WORLD_ANCHOR_DIVERGENCE')
        if controllerless_stock_opening(world,a['id'],process['location']) is None:
            return 'CURRENT_CONTROLLERLESS_STOCK_OPENING_UNAVAILABLE'
    if row['kind']=='QUALIFIED_ROUTINE_PRACTICE':
        admitted=receipts[0];basis=admitted['basis'];exercises=basis['exercises']
        expected={'actor':a['id'],'project_ref':project['id'],'operation':op,
                  'location':process['location']}
        if (not all(admitted.get(k)==v and basis.get(k)==v for k,v in expected.items())
                or row.get('location')!=process['location']
                or len(exercises)!=3 or len({x.get('event_ref') for x in exercises})!=3
                or [x.get('event_ref') for x in exercises]!=row['basis_event_refs']
                or any(not all(x.get(k)==v for k,v in expected.items()) for x in exercises)):
            raise ValueError('LIVED_PRACTICE_LOCAL_SOURCE_DIVERGENCE')
    if receipts[0].get('revisions',[])!=row.get('revisions',[]):
        raise ValueError('LIVED_ROUTINE_REVISION_ACTOR_WORLD_DIVERGENCE')
    if row.get('revisions'):
        statement_revisions=[rev for rev in row['revisions'] if rev.get('basis',{}).get('own_course_statement_basis') is not None]
        if statement_revisions:
            from .prospective_course_statement import statement_revision_standing
            if any(not statement_revision_standing(world,a,rev) for rev in statement_revisions):
                return 'ACTOR_ROUTINE_OWN_STATEMENT_BASIS_UNAVAILABLE'
        state=row['revisions'][-1]['effective_dose']['state']
        if state!='ACTIVE':return 'ACTOR_ROUTINE_'+state
    if row['process'].get('coactivity_group'):
        if project.get('addressed_party_ref') is not None:
            return 'PARTICULAR_PLURAL_PROJECT_NO_LONGER_UNADDRESSED'
        admitted=receipts[0];basis=admitted['basis']
        if (admitted.get('coactivity_group')!=row['process']['coactivity_group']
                or basis.get('coactivity_group')!=row['process']['coactivity_group']
                or [x['event_ref'] for x in basis['exercises']]!=row['basis_event_refs']):
            raise ValueError('LIVED_PLURAL_ROUTINE_ACTOR_WORLD_SOURCE_DIVERGENCE')
        _qualify_plural_course_anchors(world,admitted)
    if row['process'].get('coactivity_partner'):
        if project.get('addressed_party_ref')!=row['process']['coactivity_partner']:
            return 'PARTICULAR_COACTIVITY_COUNTERPART_CHANGED'
    if op in ('CARE','FEED') and project.get('addressed_party_ref')!=process.get('recipient'):
        return 'PARTICULAR_CARE_RECIPIENT_CHANGED'
    if op=='BUY_FOOD':
        from .world import _effective_material_controller
        seller,error=_effective_material_controller(world,process['location'],world['sites'][process['location']])
        if error or seller!=process.get('market_seller') or seller==a['id']:
            return 'PARTICULAR_PURCHASE_SELLER_NOT_AVAILABLE'
    if op=='WORK':
        from .labor_dependency import work_permission
        permission=work_permission(world,a['id'],process['location'])
        if permission not in ('QUALIFIED_WORK_CONTRACT_ACTIVE','NO_ADDITIONAL_CONTRACT_REGIME'):
            # The current world work owner determines the same permission.
            # An absent/unqualified contract cannot be supplied by a routine.
            return 'CURRENT_WORK_PERMISSION_NOT_QUALIFIED:'+str(permission)
    return None


def lived_work_permission_boundaries(world,actor,site,start,end,*,operation='WORK'):
    """The existing wage-regime owner's inclusive sanctions are temporal facts.

    Only actual permission changes at known boundaries matter. This avoids
    assuming access over a compressed span merely because work was possible
    at its first instant. No new institution or actor interpretation.
    """
    from .labor_dependency import work_permission,recurring_work_capacity_boundaries
    regime=world.get('work_regimes',{}).get(site)
    if not regime:return []
    times=set()
    for item in regime.get('suspensions',[]):
        if item.get('worker')==actor:
            for t in (item.get('start_clock'),item.get('through_clock',-1)+1):
                if type(t) is int and start<t<=end:times.add(t)
    permission_changes={t for t in times
            if work_permission({**world,'clock':t-1},actor,site,operation=operation)!=
               work_permission({**world,'clock':t},actor,site,operation=operation)}
    # Exact capacity-source transitions require the same temporal split,
    # even if two consecutive windows happen to have equal ceilings.
    return sorted(permission_changes|set(recurring_work_capacity_boundaries(world,actor,site,start,end)))


def effective_routine_dose(row):
    """Derive continuing dose without overwriting the original source."""
    revisions=row.get('revisions',[])
    if revisions:return copy(revisions[-1]['effective_dose'])
    return {'state':'ACTIVE','hours_per_active_day':row['hours_per_active_day'],
            'provisional_exposure_fraction':row['provisional_exposure_fraction'],
            **({'food_units_per_active_day':row['food_units_per_active_day']}
               if row['operation'] in ('FEED','EAT','BUY_FOOD') else {})}


def possible_routine_revisions(actor,experience,event_ref,*,local_replay=False,world=None):
    """Actual current lived occasion, optional reconstitution of own routine.

    No analyst-only absence, hidden resource fact or other person's motive
    may be installed as a reason. The actor's own embodied attempt, explicit
    selection and personally received directed act are distinct witnesses.
    The semantic proposal can alter a prospective modeled dose, not the past.
    """
    from .attention_field import personally_received_directed_act
    aid=actor['id'];clock=experience.get('clock')
    if experience.get('actor')!=aid or type(clock) is not int:return []
    paths=[p for p in actor.get('evidence_paths',[])
           if p.get('event')==event_ref and p.get('experience_ref')==experience.get('ref')]
    if len(paths)!=1:return []
    path=paths[0];site=experience.get('location')
    selected=experience.get('own_practical_selection') or {}
    own=experience.get('own_action')
    felt=experience.get('felt_enactment') or {}
    own_witness=(selected.get('status')=='ACTOR_POLICY_PRACTICAL_ATTEMPT'
                 and selected.get('actor')==aid
                 and experience.get('participated') is True
                 and own==felt.get('attempted_operation')
                 and felt.get('objective_result_not_inferred') is True
                 and own==path.get('own_action')
                 and selected.get('option_id')==path.get('practical_option_ref')
                 and selected.get('possible_end_trial') is None)
    directed=personally_received_directed_act(experience)
    if directed and directed!=path.get('directed_encounter'):directed=None
    if not own_witness and not directed:return []
    statement_inquiry=any('own_course_statement' in c for c in experience.get('perceived_cues',[]))
    out=[]
    for project in actor.get('projects',[]):
        for row in project.get('recurrent_routines',[]):
            if (row.get('actor')!=aid or row.get('project_ref')!=project['id']
                    or row.get('admitted_clock',clock)>=clock
                    or row.get('through_clock',0)<=clock
                    or row.get('location')!=site):continue
            if any(x.get('event_ref')==event_ref for x in row.get('revisions',[])):continue
            dose=effective_routine_dose(row)
            if dose['state']=='RETIRED':continue
            # Do not make every observed micro-event a general review of
            # every historical routine. A directed act must concern the
            # actual counterpart; an own attempt is a present lived choice.
            if not own_witness and (not directed or directed['counterpart_ref']!=row.get('recipient')):
                continue
            statement_bases=[None]
            if statement_inquiry:
                from .prospective_course_statement import statement_revision_variants
                statement_bases=statement_revision_variants(actor,experience,event_ref,row['id'])
                if not statement_bases:continue
            basis={'actor':aid,'routine_ref':row['id'],'project_ref':project['id'],
                   'operation':row['operation'],'location':site,'event_ref':event_ref,
                   'experience_ref':experience['ref'],'clock':clock,
                   'prior_revision_ref':row.get('revisions',[{}])[-1].get('id') if row.get('revisions') else None,
                   'prior_effective_dose':dose,
                   'recent_modeled_own_course_analytic_only':copy(row.get('modeled_course_receipts',[])[-3:]),
                   'own_attempt':({'operation':own,'status':experience.get('status'),
                                    'selected_project_refs':copy(selected.get('selected_project_refs',[])),
                                    'option_ref':selected.get('option_id')} if own_witness else None),
                   'received_directed_act':copy(directed) if directed else None}
            original_basis=basis
            for statement_basis in statement_bases:
                basis=copy(original_basis)
                if statement_basis is not None:
                    basis.pop('recent_modeled_own_course_analytic_only',None)
                    basis['own_course_statement_basis']=statement_basis
                # Re-establish a paused commitment at a new bounded dose
                # without a fictional intermediate full-dose commitment.
                modes=['RETIRE','RESUME','RESIZE'] if dose['state']=='PAUSED' else ['PAUSE','RETIRE','RESIZE']
                from .historical_routine_reorganization import available_methods
                current_statement_qualified=False
                if statement_basis is not None and world is not None:
                    from .prospective_course_statement import statement_revision_standing
                    try:
                        current_statement_qualified=statement_revision_standing(world,actor,{'basis':basis,'event_ref':event_ref,'clock':clock})
                    except (KeyError,ValueError,TypeError):pass
                methods=available_methods(actor,basis,local_replay=local_replay,current_statement_qualified=current_statement_qualified)
                out.append({'kind':'REVISE_RECURRENT_ROUTINE','basis':basis,'allowed_modes':modes,
                            **({'historically_available_regulatory_methods':methods} if methods else {}),
                            'original_ceiling':effective_routine_dose({k:v for k,v in row.items() if k!='revisions'}),
                            'through_clock':row['through_clock'],
                            'not_conscious_self_report_or_proof_of_future_action':True})
    return out[:16]


def admit_routine_revision(actor,experience,event_ref,candidate,*,issued_statement_method_applications=()):
    offers=possible_routine_revisions(actor,experience,event_ref,local_replay=True)
    q=next((x for x in offers if x['basis']==candidate.get('basis')),None)
    if q is None:raise ValueError('LIVED_ROUTINE_REVISION_UNQUALIFIED_BASIS')
    # Choosing the already acquired method can reproduce its retained meaning
    # without generating another explanation. Explicit novel interpretation
    # remains an equal route. A separately selected prior settled application
    # can supply the numerical pattern too, against the fresh current offer.
    method=candidate.get('regulatory_method_ref')
    selected=None;application=None;retained=None
    if 'regulatory_method_ref' in candidate:
        selected=next((m for m in q.get('historically_available_regulatory_methods',[])
                       if m['method_ref']==method),None)
        if selected is None:raise ValueError('LIVED_ROUTINE_REVISION_UNQUALIFIED_METHOD')
        if selected.get('world_backed_statement_origin') and not any(x.get('basis')==q['basis'] and selected in x.get('historically_available_regulatory_methods',[]) for x in issued_statement_method_applications):
            raise ValueError('LIVED_ROUTINE_REVISION_UNISSUED_STATEMENT_METHOD')
    original=candidate
    if 'reuse_application_ref' in candidate:
        if set(candidate)!={'kind','basis','regulatory_method_ref','reuse_application_ref'}:
            raise ValueError('LIVED_ROUTINE_REVISION_INVALID_FIELDS')
        ref=candidate['reuse_application_ref']
        from .historical_routine_reorganization import reusable_method_applications
        matches=[x for x in reusable_method_applications(actor,actor['forms'][method],q['basis'])
                 if x['application_ref']==ref] if selected else []
        if len(matches)!=1:raise ValueError('LIVED_ROUTINE_REVISION_UNQUALIFIED_APPLICATION')
        application=matches[0]
        candidate={k:copy(v) for k,v in candidate.items() if k!='reuse_application_ref'}
        candidate.update(mode=application['mode'],dose=copy(application['dose']))
    mode=candidate.get('mode')
    if mode not in q['allowed_modes']:raise ValueError('LIVED_ROUTINE_REVISION_INVALID_MODE')
    fields={'kind','basis','mode'}
    if selected:fields.add('regulatory_method_ref')
    prior=copy(q['basis']['prior_effective_dose'])
    ceiling=q['original_ceiling']
    if 'interpretive_hypothesis' in candidate:
        fields.add('interpretive_hypothesis');meaning=candidate['interpretive_hypothesis']
    elif selected:
        from .historical_routine_reorganization import retained_method_meaning
        form=actor['forms'][method];meaning=form['content'];retained=retained_method_meaning(form)
    else:meaning=None
    if type(meaning) is not str or not meaning.strip() or len(meaning)>512:
        raise ValueError('LIVED_ROUTINE_REVISION_INVALID_MEANING')
    if mode=='RESIZE':
        fields.add('dose')
        dose=candidate.get('dose')
        expected={k for k in ceiling if k!='state'}
        if type(dose) is not dict or set(dose)!=expected:
            raise ValueError('LIVED_ROUTINE_REVISION_INVALID_DOSE')
        for k,v in dose.items():
            if type(v) not in (int,float) or not isfinite(v) or not 0<v<=ceiling[k]:
                raise ValueError('LIVED_ROUTINE_REVISION_INVALID_DOSE')
            if k=='food_units_per_active_day' and round(v,5)!=v:
                raise ValueError('LIVED_ROUTINE_REVISION_INVALID_DOSE')
        effective={'state':'ACTIVE',**copy(dose)}
        if dose=={k:v for k,v in prior.items() if k!='state'}:raise ValueError('LIVED_ROUTINE_REVISION_NO_CHANGE')
    else:
        effective={**prior,'state':{'PAUSE':'PAUSED','RESUME':'ACTIVE','RETIRE':'RETIRED'}[mode]}
    if set(candidate)!=fields:raise ValueError('LIVED_ROUTINE_REVISION_INVALID_FIELDS')
    basis=q['basis'];project=next(p for p in actor['projects'] if p['id']==basis['project_ref'])
    row=next(x for x in project['recurrent_routines'] if x['id']==basis['routine_ref'])
    revision={'id':stable_id('routine_revision',{'event':event_ref,'candidate':original}),
              'event_ref':event_ref,'clock':experience['clock'],'mode':mode,
              'basis':copy(basis),'effective_dose':effective,
              'interpretive_hypothesis':meaning,'not_retroactive_or_actor_self_report':True,
              **({'regulatory_method_ref':method} if method is not None else {})}
    if retained is not None:revision['retained_regulatory_meaning']=retained
    if application is not None:revision['reused_regulatory_application']=copy(application)
    if method is not None:
        form=actor['forms'][method]
        if form['routine_reorganization_basis']['location']!=basis['location']:
            from .historical_routine_reorganization import cross_setting_method_basis
            transfer=cross_setting_method_basis(actor,form,basis)
            if transfer is None:raise ValueError('LIVED_ROUTINE_REVISION_UNQUALIFIED_METHOD_TRANSFER')
            revision['regulatory_method_transfer_basis']=transfer
    row.setdefault('revisions',[]).append(revision)
    return {'kind':'REVISE_RECURRENT_ROUTINE','status':'ADMITTED_SOURCEFREE_FICTIONAL',
            'routine_ref':row['id'],'project_ref':project['id'],'revision_ref':revision['id'],
            'grade':LIVED_CLASS}


def register_routine_revision(world,actor,report,event_ref):
    """Atomic existing world registry projection; retain original process."""
    p=next((p for p in actor['projects'] if p['id']==report['project_ref']),None)
    row=next((x for x in (p or {}).get('recurrent_routines',[])
              if x['id']==report['routine_ref']),None)
    src=world.get('routine_source_registry',{}).get(report['routine_ref'])
    if row is None or src is None or src.get('actor')!=actor['id'] or src.get('evidence_class')!=LIVED_CLASS:
        raise ValueError('LIVED_ROUTINE_REVISION_SOURCE_MISMATCH')
    rev=row['revisions'][-1]
    if (rev['id']!=report['revision_ref'] or rev['event_ref']!=event_ref
            or rev['clock']!=world['clock']
            or src.get('revisions',[])!=row['revisions'][:-1]):
        raise ValueError('LIVED_ROUTINE_REVISION_HISTORY_MISMATCH')
    if rev.get('basis',{}).get('own_course_statement_basis') is not None:
        from .prospective_course_statement import statement_revision_standing
        if not statement_revision_standing(world,actor,rev):raise ValueError('LIVED_ROUTINE_OWN_STATEMENT_BASIS_DIVERGENCE')
    if rev.get('regulatory_method_ref') is not None:
        from .historical_routine_reorganization import method_world_standing
        form=actor.get('forms',{}).get(rev['regulatory_method_ref'])
        if not form or not method_world_standing(world,actor,form):raise ValueError('LIVED_ROUTINE_METHOD_WORLD_BASIS_DIVERGENCE')
    # This is internal analyst provenance, not a new visible actor cue.
    src.setdefault('revisions',[]).append(copy(rev))
    return src['id']


def realized_lived_process(world,process):
    """Use only current admitted dose, AFTER original process verification.

    The original source may be supplied by an explicit caller, but the
    caller cannot restore a suspended/retired routine or its old dose.
    """
    source=world['routine_source_registry'][process['source_ref']]
    if source.get('evidence_class')!=LIVED_CLASS or not source.get('revisions'):
        return process
    revision=source['revisions'][-1]
    dose=revision['effective_dose']
    if dose['state']!='ACTIVE':raise ValueError('LIVED_ROUTINE_INACTIVE_REALIZATION')
    return {**process,**{k:v for k,v in dose.items() if k!='state'},
            'routine_revision_ref':revision['id']}


def conserve_routine_period(world,actors,period,allocation):
    """Retain actor-local references to actual aggregate coverage and costs.

    This is a compact derived analytic carrier on the existing acquired
    routine, not a second history or a recollection of daily activity.
    Do not assign another's nutrition, private account or objective reason
    for withholding to this actor's conscious evidence. The full receipt
    remains in the existing world history.
    """
    registry=world.get('routine_source_registry',{})
    start=period['start'];end=period['end']
    held=[x for key in ('structurally_withheld_processes','bodily_withheld_processes',
                        'situationally_withheld_processes')
          for x in allocation.get(key,[])]
    effective={x['source_ref']:x for x in period['processes']
               if isinstance(x,dict) and x.get('source_ref') in registry
               and registry[x['source_ref']].get('evidence_class')==LIVED_CLASS}
    refs=set(effective)|{x['source_ref'] for x in held
                         if registry.get(x.get('source_ref'),{}).get('evidence_class')==LIVED_CLASS}
    for ref in sorted(refs):
        source=registry[ref];aid=source['actor'];proc=source['process']
        actor=actors[aid]
        p=next((x for x in actor.get('projects',[]) if x['id']==proc['routine_project_ref']),None)
        rows=[] if p is None else [x for x in p.get('recurrent_routines',[]) if x['id']==ref]
        if len(rows)!=1:
            # A missing project is a qualified withholding, not evidence
            # of a surviving actor-owned routine to which to attach receipt.
            if ref in effective:raise ValueError('LIVED_ROUTINE_EFFECT_WITHOUT_ACTOR_SOURCE')
            continue
        row=rows[0];actual=effective.get(ref)
        receipt={'period_ref':period['id'],'allocation_ref':allocation['id'],
                 'from_clock':start,'through_clock':end,
                 'coverage':'AGGREGATE_MODELED' if actual else 'NOT_QUALIFIED_FOR_MODELED_COVERAGE',
                 'own_modeled_hours':round((end-start)*actual['hours_per_active_day']*
                                    actual['provisional_exposure_fraction'],5) if actual else 0.,
                 'routine_revision_ref':(actual or {}).get('routine_revision_ref'),
                 'not_individual_experience_or_conscious_reason':True}
        if actual:
            own_refs=[]
            for key in ('reproductive_labor_periods','wage_labor_periods','material_provisioning_periods','material_self_meal_periods','material_purchase_periods','controllerless_stock_periods'):
                for effect in reversed(world.get(key,[])):
                    if effect.get('end_clock',-1)<end:break
                    if effect.get('source_ref')!=ref or effect.get('end_clock')!=end:continue
                    if effect.get('giver',effect.get('worker',effect.get('buyer')))!=aid:continue
                    own_refs.append(effect['id'])
                    if key=='wage_labor_periods':
                        receipt['own_wage_paid_model']=effect['actual_paid_model']
                        receipt['own_wage_arrears_model']=effect['wage_arrears']
                        receipt['own_work_rest_expenditure_model']=effect['worker_rest_expenditure_model']
                    elif key=='reproductive_labor_periods':
                        receipt['own_nominal_care_rest_expenditure_model']=effect['giver_rest_expenditure_model']
                    elif key=='material_provisioning_periods':
                        receipt['own_provisioning_food_contribution_model']=effect['consumed_food_units']
                    elif key=='material_self_meal_periods':
                        receipt['own_self_meal_consumption_model']=effect['consumed_food_units']
                        receipt['own_self_meal_nutrition_gain_model']=effect['actual_recipient_nutrition_gain']
                    elif key=='controllerless_stock_periods':
                        receipt['own_stock_production_model']=effect['stock_units_produced']
                    elif key=='material_purchase_periods':
                        receipt['own_purchased_food_units_model']=effect['purchased_food_units']
                        receipt['own_purchase_paid_model']=effect['actual_paid_model']
            # Recovery is a period-boundary effect, not remembered episodes.
            for effect in allocation.get('rest_recovery_periods',[]):
                if effect['source_ref']==ref and effect['actor']==aid:
                    own_refs.append(effect['id'])
                    receipt['own_rest_recovery_model']=effect['actual_rest_recovery_model']
            own_refs.extend(x['id'] for x in actor.get('practice_exposures',[])
                            if x.get('source_ref')==ref and x.get('end_clock')==end)
            # Nominal time is not independently realized joint practice. The
            # period owner has already intersected all required body claims.
            # Retain this person's own dose, never the other bearers' reserves.
            doses=[x for x in allocation.get('supported_practice_doses',[])
                   if x['source_ref']==ref and x['actor']==aid]
            if actual['kind']=='QUALIFIED_ROUTINE_PRACTICE':
                if len(doses)!=1:raise ValueError('LIVED_ROUTINE_MISSING_OWN_SUPPORTED_DOSE')
                dose=doses[0]
                receipt['own_supported_practice_hours']=dose['supported_hours']
                receipt['own_supported_practice_fraction']=dose['supported_exposure_fraction']
                receipt['own_supported_practice_ref']=dose['id']
                if dose.get('actual_practice_exposure_ref') is not None:
                    if dose['actual_practice_exposure_ref'] not in own_refs:
                        raise ValueError('LIVED_ROUTINE_UNBOUND_SUPPORTED_EXPOSURE')
            for load in allocation.get('lived_practice_loads',[]):
                if load['actor']!=aid:continue
                claim=next((x for x in load['claims'] if x['source_ref']==ref),None)
                if claim is None:continue
                own_refs.append(load['id'])
                receipt['own_practice_nominal_rest_expenditure_model']=claim['nominal_rest_expenditure_model']
                # Saturation is borne by the body once across its claims.
                # No invented attribution of the actual depletion among
                # overlapping commitments or other people's bodies.
                receipt['own_combined_practice_load_ref']=load['id']
            receipt['own_aggregate_effect_refs']=own_refs
        # Preserve a revision's material afterlife even when withheld.
        # A PAUSE is not an unqualified absence; an independent denial is
        # not its achievement. This world/analytic join is NOT personal receipt.
        if source.get('revisions') or row.get('revisions'):
            if source.get('revisions',[])!=row.get('revisions',[]):
                raise ValueError('LIVED_ROUTINE_REVISION_ACTOR_WORLD_DIVERGENCE')
            revision=source['revisions'][-1]
            if revision['clock']>start:
                raise ValueError('LIVED_ROUTINE_REVISION_AFTER_PERIOD_START')
            matching=[x for x in held if x['source_ref']==ref]
            if actual:
                if matching or actual.get('routine_revision_ref')!=revision['id']:
                    raise ValueError('LIVED_ROUTINE_REVISION_APPLICATION_MISMATCH')
                disposition='REVISED_DOSE_SETTLED'
            else:
                if len(matching)!=1:
                    raise ValueError('LIVED_ROUTINE_REVISION_APPLICATION_MISMATCH')
                reason=matching[0].get('reason')
                state=revision['effective_dose']['state']
                disposition=('INACTIVE_BY_OWN_REVISION' if state in ('PAUSED','RETIRED')
                             and reason=='ACTOR_ROUTINE_'+state else
                             'WITHHELD_UNDER_INDEPENDENT_OR_OTHER_CONDITION')
            application={'actor':aid,'routine_ref':ref,'project_ref':p['id'],
                         'revision_ref':revision['id'],'revision_event_ref':revision['event_ref'],
                         'period_ref':period['id'],'allocation_ref':allocation['id'],
                         'from_clock':start,'through_clock':end,
                         'standing_effective_dose':copy(revision['effective_dose']),
                         'disposition':disposition,'own_modeled_hours':receipt['own_modeled_hours'],
                         'own_aggregate_effect_refs':copy(receipt.get('own_aggregate_effect_refs',[])),
                         'not_counterfactual_causation_or_personal_receipt':True}
            application['id']=stable_id('routine_revision_material_application',application)
            period.setdefault('routine_revision_material_applications',[]).append(application)
            receipt['standing_revision_ref']=revision['id']
            receipt['revision_material_application_ref']=application['id']
        records=row.setdefault('modeled_course_receipts',[])
        if any(x.get('period_ref')==period['id'] for x in records):
            raise ValueError('LIVED_ROUTINE_DUPLICATE_PERIOD_RECEIPT')
        records.append(receipt)


def resolve_routine_revision_material_application(world,actor,application_ref):
    """Read an exact already settled application for the *owner* only.

    This is objective evidence for a later consumer to join to actual
    actor-local reception. It is not permission to present the receipt as
    memory, to infer subjective significance, or to select a future dose.
    Historical periods predating this feature need not have an application.
    """
    hits=[(p,a) for p in world.get('historical_periods',[])
          for a in p.get('routine_revision_material_applications',[])
          if a.get('id')==application_ref]
    if not hits:return None
    if len(hits)!=1:raise ValueError('LIVED_ROUTINE_APPLICATION_NOT_UNIQUE')
    period,app=hits[0]
    if app['actor']!=actor['id']:
        raise ValueError('LIVED_ROUTINE_APPLICATION_WRONG_ACTOR')
    source=world.get('routine_source_registry',{}).get(app['routine_ref'],{})
    rows=[r for p in actor.get('projects',[]) if p['id']==app['project_ref']
          for r in p.get('recurrent_routines',[]) if r['id']==app['routine_ref']]
    if (len(rows)!=1 or source.get('evidence_class')!=LIVED_CLASS
            or source.get('actor')!=actor['id'] or source.get('process',{}).get('routine_project_ref')!=app['project_ref']
            or rows[0].get('revisions',[])!=source.get('revisions',[])):
        raise ValueError('LIVED_ROUTINE_APPLICATION_SOURCE_DIVERGENCE')
    row=rows[0]
    revisions=[v for v in row['revisions'] if v['clock']<=period['start']]
    receipts=[r for r in row.get('modeled_course_receipts',[]) if r['period_ref']==period['id']]
    allocations=[a for a in world.get('historical_time_allocations',[]) if a['id']==app['allocation_ref']]
    if (not revisions or len(receipts)!=1 or len(allocations)!=1
            or app['id']!=stable_id('routine_revision_material_application',{k:v for k,v in app.items() if k!='id'})
            or app['period_ref']!=period['id'] or app['allocation_ref']!=period['qualified_material_time_allocation_ref']
            or (app['from_clock'],app['through_clock'])!=(period['start'],period['end'])
            or (allocations[0]['start_clock'],allocations[0]['end_clock'])!=(period['start'],period['end'])
            or app['revision_ref']!=revisions[-1]['id'] or app['revision_event_ref']!=revisions[-1]['event_ref']
            or app['standing_effective_dose']!=revisions[-1]['effective_dose']
            or receipts[0].get('revision_material_application_ref')!=app['id']
            or receipts[0].get('standing_revision_ref')!=app['revision_ref']
            or receipts[0]['allocation_ref']!=app['allocation_ref']
            or receipts[0]['own_modeled_hours']!=app['own_modeled_hours']
            or receipts[0].get('own_aggregate_effect_refs',[])!=app['own_aggregate_effect_refs']):
        raise ValueError('LIVED_ROUTINE_APPLICATION_RECEIPT_DIVERGENCE')
    return copy(app)


def match_reciprocal_routine_claims(world,claims):
    """Match independently admitted present claims, not a third collective will.

    Input claims have already passed exact source, actor, body, location,
    material and prospective revision qualification. Two separate actor-local
    admissions must derive from the same three actual shared event identities.
    Common coverage is conservatively bounded by BOTH doses; surplus is
    unmodeled. No repeated individual consent or daily scene is reconstructed.
    Returns per-index effective process replacements and withheld reasons.
    """
    registry=world.get('routine_source_registry',{})
    joint={i:raw for i,raw,lived,_ in claims
           if lived and raw.get('coactivity_partner')}
    matched={};held={}
    edges={}
    for i,a in joint.items():
        sa=registry[a['source_ref']]
        options=[]
        for j,b in joint.items():
            if j==i:continue
            sb=registry[b['source_ref']]
            # CARE and FEED are typed material process kinds; only practice
            # carries an operation field. Use the exact admitted source.
            if (b['actor']!=a['coactivity_partner'] or b['coactivity_partner']!=a['actor']
                    or a['location']!=b['location']
                    or sb['operation'] not in JOINT_ROUTINE_COMPLEMENTS.get(sa['operation'],set())
                    or sa['operation'] not in JOINT_ROUTINE_COMPLEMENTS.get(sb['operation'],set())):
                continue
            common=sorted(set(sa['basis_event_refs']) & set(sb['basis_event_refs']))
            if len(common)>=3:options.append((j,common))
        edges[i]=options
    for i,a in sorted(joint.items()):
        if i in matched:continue
        if len(edges[i])!=1:
            held[i]='NO_UNAMBIGUOUS_INDEPENDENT_RECIPROCAL_ROUTINE';continue
        j,common=edges[i][0];b=joint[j]
        # Both degrees computed on the original graph, not a graph shrunk
        # by iteration order. An ambiguous source cannot become eligible
        # merely because a competitor was withheld first.
        if len(edges[j])!=1 or edges[j][0][0]!=i:
            held[i]='NO_UNAMBIGUOUS_INDEPENDENT_RECIPROCAL_ROUTINE';continue
        hours=min(a['hours_per_active_day'],b['hours_per_active_day'])
        fraction=min(a['provisional_exposure_fraction'],b['provisional_exposure_fraction'])
        pair=stable_id('reciprocal_routine_pair',{'sources':sorted([a['source_ref'],b['source_ref']]),
                                                 'shared_exercises':common})
        for k,own,other in ((i,a,b),(j,b,a)):
            matched[k]={**own,'hours_per_active_day':hours,'provisional_exposure_fraction':fraction,
                        'reciprocal_routine_pair_ref':pair,
                        'matched_counterpart_source_ref':other['source_ref'],
                        'unmatched_own_claim_hours_per_day':round(
                            own['hours_per_active_day']*own['provisional_exposure_fraction']-hours*fraction,5),
                        'not_future_individual_assent_or_synchronized_daily_occurrence':True}
    for i in joint:
        if i not in matched:held.setdefault(i,'NO_UNAMBIGUOUS_INDEPENDENT_RECIPROCAL_ROUTINE')
    # Distinct plural contributions must all independently stand, with
    # the same roster, site and at least three exact common actual occasions.
    # Do not reinterpret a missing member as two bilateral courses.
    groups={}
    for i,raw,lived,_ in claims:
        if lived and raw.get('coactivity_group'):
            key=(raw['location'],tuple(raw['coactivity_group']))
            groups.setdefault(key,[]).append((i,raw))
    for (site,members),rows in sorted(groups.items()):
        by_actor={}
        for i,raw in rows:by_actor.setdefault(raw['actor'],[]).append((i,raw))
        sources=[registry[raw['source_ref']] for _,raw in rows]
        common=set.intersection(*(set(q['basis_event_refs']) for q in sources))
        if (set(by_actor)!=set(members) or any(len(v)!=1 for v in by_actor.values())
                or len(common)<3 or not any(q['operation']=='SING' for q in sources)
                or any(q['operation'] not in ('SING','JOIN','MAKE_SPACE') for q in sources)):
            for i,_ in rows:held[i]='NO_COMPLETE_INDEPENDENT_PLURAL_ROUTINE'
            continue
        hours=min(raw['hours_per_active_day'] for _,raw in rows)
        fraction=min(raw['provisional_exposure_fraction'] for _,raw in rows)
        refs=sorted(raw['source_ref'] for _,raw in rows)
        group_ref=stable_id('plural_routine_group',{'sources':refs,'shared_exercises':sorted(common)})
        for i,raw in rows:
            matched[i]={**raw,'hours_per_active_day':hours,'provisional_exposure_fraction':fraction,
                'plural_routine_group_ref':group_ref,
                'matched_group_source_refs':[q for q in refs if q!=raw['source_ref']],
                'unmatched_own_claim_hours_per_day':round(raw['hours_per_active_day']*
                    raw['provisional_exposure_fraction']-hours*fraction,5),
                'not_future_individual_assent_or_synchronized_daily_occurrence':True}
    return matched,held
