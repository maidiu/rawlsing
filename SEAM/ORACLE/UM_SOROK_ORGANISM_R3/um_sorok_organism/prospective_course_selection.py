"""Actor-local semantic election of prospective aggregate courses.

A derived option is not a motive, current action, promise or actual future
performance. Existing psychic composition gates options before semantic
choice; the existing period owner alone settles material support.
"""
from dataclasses import asdict
from .types import copy, stable_id, digest
from .constitution import actor_access, materialize, compose
from .release_course_election import (release_course_options, company_course_options,
    resolve_release_course_election, resolve_company_course_election,
    ordinary_own_course_options, resolve_ordinary_own_course_election)
from .released_care_time import course_slot
from .routine_sources import ADULT_TRIAL_CLASS,register_elected_adult_trial
from .semantics import HeuristicSemanticProvider

TASK='prospective_course_election'


def _particular_caregiver_affect(actor,aff,option,process):
    """A narrow same-operation, same-recipient, same-material-source read.

    A generic undertaking's affect does not automatically qualify every
    means of caring. Reuse actual participation and routine-exercise
    receipts, not a new history or a claim of conscious self-knowledge.
    """
    from .expectation_afterlife import _affect_history
    from .historical_symbolic_means import performed_episode
    b=aff.get('basis',{});pid=option['project_ref'];op=option['operation']
    ex=[e for e in actor.get('expectations',[]) if e.get('id')==aff.get('expectation_ref')]
    if (len(ex)!=1 or b.get('formation_source') is not None or not _affect_history(actor,ex[0],aff)
            or aff.get('project_ref')!=pid or b.get('location')!=option['location']):return False
    aid=actor['id'];recipient=process['recipient'];site=option['location']
    origin=process.get('supply_origin') if op=='FEED' else None
    refs=[b.get(k) for k in ('origin_event_ref','appraisal_event_ref','current_event_ref')]
    if None in refs or len(set(refs))!=3:return False
    for ev in refs:
        eps=[e for e in actor.get('lived_genesis_episodes',[]) if e.get('event_ref')==ev
             and e.get('actor')==aid and e.get('location')==site
             and e.get('actor_felt_attempt')==op and e.get('selected_project_refs')==[pid]
             and e.get('selected_addressed_party_ref')==recipient
             and e.get('selection_source')=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE']
        if len(eps)!=1 or not performed_episode(actor,eps[0]):return False
        paths=[x for x in actor.get('evidence_paths',[]) if x.get('event')==ev
               and x.get('experience_ref')==eps[0].get('experience_ref')]
        if len(paths)!=1:return False
        r=paths[0].get('routine_exercise_analytic_only') or {}
        if (r.get('actor'),r.get('project_ref'),r.get('operation'),r.get('location'),
            r.get('recipient'),r.get('food_origin'),r.get('event_ref'),r.get('experience_ref'))!=(
            aid,pid,op,site,recipient,origin,ev,eps[0].get('experience_ref')):return False
        if op=='FEED':
            feeds=[f for f in actor.get('performed_feeding_events',[]) if f.get('event_ref')==ev
                   and f.get('giver')==aid and f.get('recipient')==recipient and f.get('site')==site
                   and f.get('original_action_was_actor_selected') is True and f.get('material_food_source')==origin]
            if len(feeds)!=1:return False
    return True


def _course_constitution(actor,option,situated_option,scope,*,care_process=None,situated=None):
    """Read the very same qualified undertaking and affect as a situated act.

    No new state, score, motive or power; distinct modes of the same physical
    operation must not borrow one another's acquired significance.
    """
    o=situated_option;pid=option['project_ref']
    out={'project_courses':[copy(p) for p in o.get('project_courses',[]) if p['project_id']==pid],
         'not_conscious_self_account_or_future_exercise':True}
    if option.get('remunerated_period_basis'):
        for k in ('singing_course_context','course_affective_organizations','course_historical_currents',
                  'particular_remunerated_care_status'):
            if k in option:out[k]=copy(option[k])
    elif scope=='ORDINARY_OWN' and option['operation']=='SING' and option['kind']=='QUALIFIED_ROUTINE_PRACTICE':
        # Only exact solo unpaid alternatives. No addressed or ensemble
        # participant's affect is transplanted into aggregate own practice.
        alts=[a for a in o.get('practical_alternatives',[])
              if a.get('project_id')==pid and a.get('grounds_status')=='AVAILABLE_SINGLE_PROJECT_COURSE'
              and a.get('singing_course_context')=={'kind':'UNPAID_SINGING'}
              and a.get('world_request',{}).get('addressed_party_ref') is None
              and a.get('world_request',{}).get('material_object_ref') is None]
        if len(alts)==1:
            alt=copy(alts[0])
            from .expectation_afterlife import annotate_singing_context
            annotate_singing_context(actor,alt,option['location'])
            for k in ('singing_course_context','course_affective_organizations','affective_course_status','prior_actor_appraisals'):
                if k in alt:out[k]=copy(alt[k])
    elif care_process is not None:
        from .historical_work_care import particular_remunerated_care_currents
        op=option['operation'];recipient=care_process['recipient']
        out['particular_care_course_context']={'recipient_ref':recipient,'operation':op,
            **({'supply_origin':care_process['supply_origin']} if op=='FEED' else {})}
        # Only a presently recruited, historically qualified own valuation
        # of this particular way of caring. No cross-recipient borrowing.
        alts=[a for a in o.get('practical_alternatives',[]) if a.get('project_id')==pid
              and a.get('operation')==op and a.get('world_request',{}).get('addressed_party_ref')==recipient
              and a.get('world_request',{}).get('material_object_ref') is None
              and a.get('grounds_status')=='AVAILABLE_SINGLE_PROJECT_COURSE']
        if len(alts)==1:
            affs=[copy(a) for a in alts[0].get('course_affective_organizations',[])
                  if _particular_caregiver_affect(actor,a,option,care_process)]
            if affs:
                out['course_affective_organizations']=affs
                out['affective_course_status']=('OPPOSED_AFFECTIVE_ORIENTATIONS'
                    if {'APPROACH','WITHHOLD'}<={a['course_orientation'] for a in affs}
                    else 'DIFFERENTIATED_AFFECTIVE_SIGNIFICANCE')
        currents=particular_remunerated_care_currents(situated,op,pid,recipient)
        if currents:
            out['course_historical_currents']=currents
            if {a['polarity'] for a in currents}=={'APPROACH','WITHHOLD'}:
                out['particular_remunerated_care_status']='UNRESOLVED_CONTRADICTION'
    return out


def prospective_course_packet(world,actor,days):
    access=actor_access(actor,world)
    situated=compose(materialize(actor,world),access)
    situated_view=asdict(situated)
    surviving={o['action']:o for o in situated.candidate_actions}
    offered=[]
    for scope,options in [('RELEASE',release_course_options(world,actor,days)),
                          ('ORDINARY_COMPANY',company_course_options(world,actor,days)),
                          ('ORDINARY_OWN',ordinary_own_course_options(world,actor,days))]:
        for q in options:
            o=surviving.get(q['operation'])
            project_free_maintenance=(scope=='ORDINARY_OWN' and q.get('source_grade')==ADULT_TRIAL_CLASS
                                      and q['operation'] in ('REST','EAT') and q['project_ref'] is None)
            if not o or (not project_free_maintenance and not any(p['project_id']==q['project_ref'] for p in o.get('project_courses',[]))):continue
            from .prospective_course_statement import received_course_history,received_predecessor_remunerated_courses
            history=received_course_history(world,actor,q['location'],q['source_ref'])
            predecessor=received_predecessor_remunerated_courses(world,actor,q) if q.get('remunerated_period_basis') else []
            particular={};care_process=None
            if q['operation'] in ('CARE','FEED') and q['kind'] in ('QUALIFIED_REPRODUCTIVE_CARE','QUALIFIED_MATERIAL_FEEDING'):
                # The option already qualifies against the actual own project
                # and its recipient. Do not disclose the child's own history.
                source=world.get('routine_source_registry',{}).get(q['source_ref'],{})
                recipient=source.get('process',{}).get('recipient')
                if (source.get('actor')!=actor['id'] or type(recipient) is not str
                        or not recipient or recipient==actor['id']):
                    raise ValueError('PROSPECTIVE_PARTICULAR_CARE_SOURCE')
                particular={'particular_care_recipient_ref':recipient};care_process=source['process']
            offered.append({'scope':scope,'option':copy(q),**particular,
                            'course_constitution':_course_constitution(actor,q,o,scope,care_process=care_process,situated=situated_view),
                            'psychodynamic_status':o.get('psychodynamic_status','NO_RECORDED_OPPOSED_CURRENT'),
                            'opposed_currents':copy(o.get('opposed_currents',{})),
                            **({'own_received_course_history':history} if history else {}),
                            **({'own_received_related_remunerated_history':predecessor} if predecessor else {})})
    return {'actor':{'id':actor['id'],'role':actor['role'],'body':copy(actor['body'])},
            'clock':world['clock'],'days':days,'options':offered,
            'accessible':{k:v for k,v in asdict(access).items() if k!='inaccessible_count'},
            # Preserve active, dormant and contradictory structure. Do not
            # expose other actors' private states or duplicate unissued acts
            # as additional available period courses.
            'situated':{k:v for k,v in asdict(situated).items() if k!='candidate_actions'},
            'analytic_recruitment_not_actor_transparent_self_knowledge':True,
            'no_future_material_support_or_counterpart_assent_inferred':True,
            'not_individually_observed_future_actions':True}


def elect_prospective_courses(world,actor,days,semantic):
    packet=prospective_course_packet(world,actor,days)
    available={q['option']['option_id']:q for q in packet['options']}
    if len(available)!=len(packet['options']):raise ValueError('PROSPECTIVE_DUPLICATE_OPTION')
    if not available:
        selected=[];grade='NO_ISSUED_COURSES'
    elif isinstance(semantic.provider,HeuristicSemanticProvider):
        selected=[];grade='HEURISTIC_ABSTENTION_NO_LLM'
    else:
        response=semantic.proposal(TASK,copy(packet))
        if set(response)!={'task','selected_option_ids'} or response['task']!=TASK:raise ValueError('PROSPECTIVE_INVALID_RESPONSE')
        selected=response['selected_option_ids'];grade='INJECTED_SEMANTIC_PROVIDER_ELECTION'
        if type(selected) is not list or len(selected)>8 or any(type(x) is not str for x in selected) or len(set(selected))!=len(selected):raise ValueError('PROSPECTIVE_INVALID_SELECTION')
        if any(x not in available for x in selected):raise ValueError('PROSPECTIVE_UNISSUED_OPTION')
    rows=[];slots=set();sources=set()
    for ref in selected:
        q=available[ref]
        resolver={'RELEASE':resolve_release_course_election,'ORDINARY_COMPANY':resolve_company_course_election,
                  'ORDINARY_OWN':resolve_ordinary_own_course_election}[q['scope']]
        row,=resolver(world,actor,days,[ref]);slot=course_slot(row)
        if slot in slots or row['source_ref'] in sources:raise ValueError('PROSPECTIVE_DUPLICATE_COURSE')
        slots.add(slot);sources.add(row['source_ref']);rows.append(row)
    receipt={'actor':actor['id'],'clock':world['clock'],'days':days,'packet_digest':digest(packet),
             'issued_options':copy(packet['options']),'selected_option_ids':copy(selected),'grade':grade,
             'not_actor_attested_self_report_or_performance':True}
    receipt['id']=stable_id('prospective_policy_election',receipt)
    return rows,receipt


def elect_period_courses(world,actors,days,baseline,actor_ids,semantic):
    """One immutable entry cut; other actors' choices never enter a packet."""
    if type(actor_ids) is not list or len(actor_ids)>16 or any(type(a) is not str or a not in actors for a in actor_ids) or len(set(actor_ids))!=len(actor_ids):raise ValueError('PROSPECTIVE_INVALID_ACTORS')
    rows=copy(baseline or []);receipts=[];sources={p['source_ref'] for p in rows}
    # Receive AG89/AG90: the semantic entry cannot accept a caller's already
    # elected or raw release-contingent course, even with an empty roster.
    # The separate explicitly authored historical entry remains available.
    election_fields={'contingent_on_guardian_release','release_course_option_ref',
        'company_course_option_ref','ordinary_own_course_option_ref',
        'release_course_election_basis','company_course_election_basis',
        'ordinary_own_course_election_basis'}
    if any(election_fields.intersection(p) for p in rows):
        raise ValueError('PROSPECTIVE_BASELINE_EXTERNAL_ELECTION_AUTHORITY')
    for aid in sorted(actor_ids):
        chosen,receipt=elect_prospective_courses(world,actors[aid],days,semantic)
        # Externally authored baseline may still model care and obligations.
        # It cannot supply a policy-issued course for the electing actor.
        issued_sources={q['option']['source_ref'] for q in receipt['issued_options']}
        # Also reject externally supplied eligible but inhibited course sources.
        issued_sources.update(q['source_ref'] for q in release_course_options(world,actors[aid],days)+company_course_options(world,actors[aid],days)+ordinary_own_course_options(world,actors[aid],days))
        if any(p['actor']==aid and p['source_ref'] in issued_sources for p in rows):raise ValueError('PROSPECTIVE_BASELINE_DUPLICATES_POLICY_DOMAIN')
        # In the new independently elected care domain, a separately authored
        # envelope must not replace the same particular acquired caregiver
        # course merely because its source ID differs or it was inhibited.
        from .routine_sources import LIVED_CLASS
        care_slots={(q['location'],q['process'].get('recipient')) for q in world.get('routine_source_registry',{}).values()
            if q.get('evidence_class')==LIVED_CLASS and q.get('actor')==aid and q.get('kind')=='QUALIFIED_REPRODUCTIVE_CARE'
            and q['from_clock']<=world['clock']<q['through_clock'] and not q['process'].get('coactivity_partner') and not q['process'].get('coactivity_group')}
        if any(p['actor']==aid and p['kind']=='QUALIFIED_REPRODUCTIVE_CARE' and (p['location'],p.get('recipient')) in care_slots for p in rows):
            raise ValueError('PROSPECTIVE_BASELINE_DUPLICATES_ACQUIRED_CARE_SLOT')
        # Acquired particular feeding is likewise not an authored substitute
        # for the electing actor's own choice. The supply relation belongs
        # to the slot: a genuinely different recipient, provider or source
        # of food remains an independently qualified historical process.
        feeding_slots={(q['location'],q['process'].get('recipient'),q['process'].get('supply_origin'))
            for q in world.get('routine_source_registry',{}).values()
            if q.get('evidence_class')==LIVED_CLASS and q.get('actor')==aid and q.get('kind')=='QUALIFIED_MATERIAL_FEEDING'
            and q['from_clock']<=world['clock']<q['through_clock']}
        if any(p['actor']==aid and p['kind']=='QUALIFIED_MATERIAL_FEEDING'
                and (p['location'],p.get('recipient'),p.get('supply_origin')) in feeding_slots for p in rows):
            raise ValueError('PROSPECTIVE_BASELINE_DUPLICATES_ACQUIRED_FEEDING_SLOT')
        # No authored replacement of a paid window in the actor-election
        # entry, even if a current contradiction suppresses its option.
        paid_slots={q['location'] for q in world.get('routine_source_registry',{}).values()
            if q.get('actor')==aid and q.get('remunerated_wage_source')
            and q['from_clock']<=world['clock']<q['through_clock']}
        if any(p['actor']==aid and p['kind']=='QUALIFIED_WAGE_LABOR' and p.get('operation')=='SING'
                and p['location'] in paid_slots for p in rows):
            raise ValueError('PROSPECTIVE_BASELINE_DUPLICATES_REMUNERATED_WINDOW')
        trial_slots={course_slot(p) for p in chosen if any(q['option'].get('source_grade')==ADULT_TRIAL_CLASS and q['option']['source_ref']==p['source_ref'] for q in receipt['issued_options'])}
        if any(course_slot(p) in trial_slots for p in rows):raise ValueError('ADULT_TRIAL_DUPLICATE_BASELINE_SLOT')
        for p in chosen:
            if p['source_ref'] in sources:raise ValueError('PROSPECTIVE_DUPLICATE_SOURCE')
            sources.add(p['source_ref']);rows.append(p)
        receipts.append(receipt)
    # Register only after all elections used the same immutable entry cut.
    for receipt in receipts:
        for q in receipt['issued_options']:
            opt=q['option']
            if opt.get('source_grade')!=ADULT_TRIAL_CLASS or opt['option_id'] not in receipt['selected_option_ids']:continue
            matches=[p for p in rows if p.get('ordinary_own_course_option_ref')==opt['option_id']]
            if len(matches)!=1:raise ValueError('ADULT_TRIAL_ELECTION_CARDINALITY')
            register_elected_adult_trial(world,actors[receipt['actor']],days,matches[0],receipt)
    return rows,receipts


def settle_policy_elections(world,period,receipts):
    """Join actual period allocation to the exact own policy decision.

    Analyst-only settlement: no experienced refusal, recollection, acquired
    intention, or daily occurrence follows from these aggregate records.
    The prior election is never retroactively changed by non-support.
    """
    from decimal import Decimal
    allocation=[a for a in world['historical_time_allocations'] if a['id']==period['qualified_material_time_allocation_ref']]
    if len(allocation)!=1:raise ValueError('PROSPECTIVE_SETTLEMENT_ALLOCATION')
    allocation=allocation[0];out=[];seen=set()
    for receipt in receipts:
        aid=receipt['actor'];offered=receipt['issued_options'];selected=receipt['selected_option_ids']
        available={q['option']['option_id']:q for q in offered}
        if (aid in seen or len(available)!=len(offered) or not set(selected)<=set(available)
                or len(set(selected))!=len(selected) or receipt['clock']!=period['start']
                or receipt['days']!=period['end']-period['start']
                or receipt['id']!=stable_id('prospective_policy_election',{k:v for k,v in receipt.items() if k!='id'})):
            raise ValueError('PROSPECTIVE_SETTLEMENT_RECEIPT')
        seen.add(aid);outcomes=[]
        for ref,off in sorted(available.items()):
            q=off['option'];source=q['source_ref']
            if q['actor']!=aid:raise ValueError('PROSPECTIVE_SETTLEMENT_FOREIGN_OPTION')
            row={'option_id':ref,'source_ref':source,'scope':off['scope'],'operation':q['operation']}
            if ref not in selected:
                row['status']='NOT_ELECTED';outcomes.append(row);continue
            matches=[p for p in period['processes'] if p.get('actor')==aid and p.get('source_ref')==source]
            holds=[(k,p) for k in ('structurally_withheld_processes','bodily_withheld_processes','situationally_withheld_processes')
                   for p in allocation.get(k,[]) if p.get('actor')==aid and p.get('source_ref')==source]
            if len(matches)+len(holds)!=1:raise ValueError('PROSPECTIVE_SETTLEMENT_SOURCE_NOT_UNIQUE')
            if holds:
                k,p=holds[0];row.update(status='ELECTED_BUT_WITHHELD',withheld_family=k,withheld_digest=digest(p))
            else:
                p=matches[0];field={'RELEASE':'release_course_option_ref','ORDINARY_COMPANY':'company_course_option_ref','ORDINARY_OWN':'ordinary_own_course_option_ref'}[off['scope']]
                if p.get(field)!=ref:raise ValueError('PROSPECTIVE_SETTLEMENT_OPTION_MISMATCH')
                hours=Decimal(str(p['hours_per_active_day']))*Decimal(str(p['provisional_exposure_fraction']))*receipt['days']
                row.update(status='ELECTED_AND_ALLOCATED',effective_modeled_hours=float(hours),settled_process_digest=digest(p))
                if off['scope']=='RELEASE':
                    uses=[u for u in allocation.get('guardian_release_time_uses',[]) if u['actor']==aid and u['source_ref']==source]
                    if len(uses)!=1 or uses[0]['release_course_option_ref']!=ref:raise ValueError('PROSPECTIVE_SETTLEMENT_RELEASE_MISMATCH')
                    row['release_time_use_ref']=uses[0]['id']
                if p['kind']=='QUALIFIED_ROUTINE_PRACTICE':
                    doses=[d for d in period['supported_practice_doses'] if d['actor']==aid and d['source_ref']==source]
                    if len(doses)!=1:raise ValueError('PROSPECTIVE_SETTLEMENT_PRACTICE_MISMATCH')
                    row.update(supported_practice_ref=doses[0]['id'],supported_practice_hours=doses[0]['supported_hours'])
            outcomes.append(row)
        result={'actor':aid,'policy_election_ref':receipt['id'],'period_ref':period['id'],'allocation_ref':allocation['id'],
                'outcomes':outcomes,'no_issued_courses':not offered,'analyst_only_not_experienced_occurrence':True}
        result['id']=stable_id('prospective_policy_material_settlement',result);out.append(result)
    return out
