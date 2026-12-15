"""Actor-local semantic election of prospective aggregate courses.

A derived option is not a motive, current action, promise or actual future
performance. Existing psychic composition gates options before semantic
choice; the existing period owner alone settles material support.
"""
from .types import copy, stable_id, digest
from .constitution import actor_access, materialize, compose
from .release_course_election import (release_course_options, company_course_options,
    resolve_release_course_election, resolve_company_course_election,
    ordinary_own_course_options, resolve_ordinary_own_course_election)
from .released_care_time import course_slot
from .routine_sources import ADULT_TRIAL_CLASS,register_elected_adult_trial
from .semantics import HeuristicSemanticProvider

TASK='prospective_course_election'


def particular_symbolic_care_currents(world,actor,situated,option,situated_option):
    """Project only already recruited exact particular CARE currents.

    The existing course option, actual routine owner and situated alternative
    remain the sole practical gates. This is analytic context for optional
    election, never a new period source, a child's experience or a vote.
    """
    if (option.get('operation')!='CARE' or option.get('kind')!='QUALIFIED_REPRODUCTIVE_CARE'
            or option.get('actor')!=actor['id'] or situated.actor!=actor['id']
            or situated.clock!=world['clock'] or option.get('start_clock')!=situated.clock):
        return []
    source=world.get('routine_source_registry',{}).get(option.get('source_ref'),{})
    process=source.get('process',{});recipient=process.get('recipient')
    pid=option.get('project_ref');site=option.get('location')
    if (source.get('actor')!=actor['id'] or source.get('location')!=site
            or source.get('operation')!='CARE' or process.get('kind')!=option['kind']
            or process.get('routine_project_ref')!=pid or not isinstance(recipient,str)
            or not recipient or recipient==actor['id']):
        return []
    alts=[a for a in situated_option.get('practical_alternatives',[])
          if a.get('actor')==actor['id'] and a.get('as_of_clock')==situated.clock
          and a.get('operation')=='CARE' and a.get('project_id')==pid
          and a.get('grounds_status')=='AVAILABLE_SINGLE_PROJECT_COURSE'
          and a.get('binding_status')=='QUALIFIED_AS_PRESENT'
          and a.get('world_request',{}).get('addressed_party_ref')==recipient]
    if len(alts)!=1:return []
    active={f['id']:f for f in situated.recruited}
    rows=[];seen=set()
    for current in situated.currents:
        ref=current.get('form_ref');pol=current.get('polarity')
        if (current.get('kind')!='ACQUIRED_ACTION_CURRENT' or current.get('action')!='CARE'
                or pol not in ('APPROACH','WITHHOLD') or ref not in active or (ref,pol) in seen):
            continue
        f=active[ref];b=(f.get('historical_formation') or {}).get('symbolic_participation_basis') or {}
        care=b.get('receiving_care') or {}
        if (f.get('actor')!=actor['id'] or f.get('kind')!='TENSION'
                or b.get('receiving_operation')!='CARE' or b.get('location')!=site
                or care.get('target')!=recipient or care.get('project_ref')!=pid
                or type(b.get('clock')) is not int or b['clock']>situated.clock
                or f.get('scope')!={'locations':[site],'counterpart':recipient}
                or not any(t.get('action')=='CARE' and t.get('polarity')==pol for t in f.get('tendencies',[]))
                or not isinstance(b.get('id'),str)):
            continue
        seen.add((ref,pol))
        rows.append({'form_ref':ref,'symbolic_participation_ref':b['id'],
            'origin_event_ref':b.get('event_ref'),'personal_meaning':f.get('content'),
            'polarity':pol,'operation':'CARE','recipient_ref':recipient,
            'project_ref':pid,'source_practical_option_ref':alts[0]['option_id'],
            'not_self_account_future_delivery_or_recipient_experience':True})
    return sorted(rows,key=lambda row:(row['form_ref'],row['polarity']))


def _particular_company_history(world,actor,q):
    """Actor-local historical source for one exact acquired plural course.

    Reuse actual ensemble qualification and personally performed episodes.
    A roster is neither current presence nor assent. An accessible memory of
    an occasion is not a verified explanation of the group or its members.
    """
    from .routine_sources import LIVED_CLASS,_qualify_plural_course_anchors
    from .historical_symbolic_means import performed_episode
    from .historical_memory_access import restored_access_qualified
    aid=actor['id'];now=world['clock'];company=q.get('known_company_refs',[])
    if (type(company) is not list or not 2<=len(company)<=4
            or any(type(x) is not str or not x or x==aid for x in company)
            or company!=sorted(set(company)) or q.get('actor')!=aid
            or q.get('start_clock')!=now or q.get('operation')!='SING'
            or q.get('kind')!='QUALIFIED_ROUTINE_PRACTICE'):return None
    group=sorted([aid,*company]);ref=q.get('source_ref');pid=q.get('project_ref')
    src=world.get('routine_source_registry',{}).get(ref,{})
    process=src.get('process',{})
    if (src.get('id')!=ref or src.get('actor')!=aid or src.get('operation')!='SING'
            or src.get('location')!=q.get('location') or src.get('evidence_class')!=LIVED_CLASS
            or process.get('source_ref')!=ref or process.get('actor')!=aid
            or process.get('routine_project_ref')!=pid or process.get('operation')!='SING'
            or process.get('location')!=q.get('location')
            or process.get('mode')!='PLURAL_COMPONENT_PRACTICE'
            or process.get('coactivity_group')!=group):return None
    rows=[r for p in actor.get('projects',[]) if p.get('id')==pid
          for r in p.get('recurrent_routines',[]) if r.get('id')==ref]
    if len(rows)!=1:return None
    r=rows[0];basis=r.get('basis',{});exercises=basis.get('exercises',[])
    if (r.get('actor')!=aid or r.get('project_ref')!=pid or r.get('operation')!='SING'
            or r.get('location')!=q.get('location') or r.get('coactivity_group')!=group
            or basis.get('coactivity_group')!=group
            or [x.get('event_ref') for x in exercises]!=src.get('basis_event_refs')
            or r.get('admitted_clock')!=src.get('from_clock')
            or r.get('through_clock')!=src.get('through_clock')
            or type(q.get('days')) is not int or not 1<=q['days']
            or not src['from_clock']<=now<now+q['days']<=src['through_clock']):return None
    try:_qualify_plural_course_anchors(world,r)
    except (KeyError,ValueError,TypeError,AttributeError):return None
    occasions=[]
    for x in exercises:
        ev=x['event_ref'];ex=x['experience_ref'];clock=x['clock']
        paths=[p for p in actor.get('evidence_paths',[]) if p.get('event')==ev
               and p.get('experience_ref')==ex]
        episodes=[e for e in actor.get('lived_genesis_episodes',[]) if e.get('event_ref')==ev
                  and e.get('experience_ref')==ex]
        if len(paths)!=1 or len(episodes)!=1:return None
        path,ep=paths[0],episodes[0]
        if (path.get('routine_exercise_analytic_only')!=x
                or ep.get('actor')!=aid or ep.get('clock')!=clock or clock>now
                or ep.get('location')!=r['location'] or ep.get('actor_felt_attempt')!='SING'
                or ep.get('selected_project_refs')!=[pid]
                or ep.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
                or not performed_episode(actor,ep)):return None
        received=set(path.get('received_cue_refs',[]))&set(ep.get('received_sign_refs',[]))
        signs=[s for s in path.get('lived_affect_signs_analytic_only',[])
               if s.get('ref') in received and s.get('source_actor') in company
               and s.get('kind') in ('performed_sing','performed_ensemble_sing',
                                     'performed_ensemble_join','performed_ensemble_make_space')]
        if {s['source_actor'] for s in signs}!=set(company):return None
        tags={str(t).casefold() for s in signs for t in s.get('tags',[])}
        # Only the exact personally lived occasion and accessible retained
        # meaning. Generic solo/dyadic affect is not recast as group affect.
        memories=[]
        for m in reversed(actor.get('memories',[])):
            if (m.get('origin')!=[ev] or m.get('experience')!=ex
                    or m.get('status')!='ACTOR_ACCESSIBLE' or type(m.get('id')) is not str
                    or type(m.get('content')) is not str or not m['content'].strip()
                    or any(k in m for k in ('received_event_memory','private_product_memory',
                                            'private_motif_memory','ordinary_affect_memory'))
                    or not tags.intersection(str(t).casefold() for t in m.get('cue_terms',[]))
                    or not restored_access_qualified(actor,m,now)):continue
            memories.append({'memory_ref':m['id'],'remembered_content_hypothesis':m['content']})
            break
        occasions.append({'own_episode_ref':ep['id'],'clock':clock,
                          'received_member_refs':copy(company),
                          **({'accessible_occasion_memories':memories} if memories else {})})
    return {'own_course_ref':ref,'known_company_refs':copy(company),
            'own_particular_occasions':occasions,
            'not_present_perception_shared_motive_or_future_assent':True}


def _particular_care_expectation_origin(actor,q,recipient,expectation_ref,food_origin):
    """Particular actual own exercise, not an inferred meaning of food ownership."""
    owners=[e for e in actor.get('expectations',[]) if e.get('id')==expectation_ref
            and e.get('project_id')==q['project_ref'] and e.get('actor')==actor['id']]
    if len(owners)!=1:return None
    exp=owners[0]
    paths=[p for p in actor.get('evidence_paths',[]) if p.get('event')==exp.get('origin_event')
           and p.get('experience_ref')==exp.get('origin_experience_ref')]
    if len(paths)!=1:return None
    path=paths[0];ex=path.get('routine_exercise_analytic_only',{})
    if (path.get('purpose_status')!='ACTOR_POLICY_SELECTED_PROJECT_COURSE'
            or path.get('selected_project_refs')!=[q['project_ref']]
            or path.get('practical_option_ref')!=exp.get('practical_option_id')
            or ex.get('actor')!=actor['id'] or ex.get('project_ref')!=q['project_ref']
            or ex.get('operation')!=q['operation'] or ex.get('recipient')!=recipient
            or ex.get('location')!=q.get('location') or ex.get('event_ref')!=path.get('event')
            or ex.get('experience_ref')!=path.get('experience_ref')):return None
    if q['operation']=='FEED':
        if food_origin not in ('GIVER_HELD_FOOD','SHARED_SITE_FOOD','MUTUAL_AID_FOOD') or ex.get('food_origin')!=food_origin:return None
        feeds=[f for f in actor.get('performed_feeding_events',[]) if f.get('event_ref')==path['event']
               and f.get('giver')==actor['id'] and f.get('recipient')==recipient
               and f.get('site')==q['location'] and f.get('original_action_was_actor_selected') is True]
        if len(feeds)!=1 or feeds[0].get('material_food_source')!=food_origin:return None
    return exp


def _qualified_particular_care_affects(actor,q,alt,recipient,food_origin=None):
    """Read exact acquired CARE/FEED significance without substituting means.

    Keep expectation origin, actual selected recipient and material feeding
    source distinct. The semantic meaning is still a hypothesis about the
    actor, not an appraisal of the objective supply or a future meal.
    """
    from .expectation_afterlife import _affect_history
    if alt.get('grounds_status')!='AVAILABLE_SINGLE_PROJECT_COURSE':return []
    rows=[]
    for aff in alt.get('course_affective_organizations',[]):
        if aff.get('basis',{}).get('singing_course_context') is not None:continue
        exp=_particular_care_expectation_origin(actor,q,recipient,aff.get('expectation_ref'),food_origin)
        if exp is not None and _affect_history(actor,exp,aff):rows.append(copy(aff))
    return rows


def _situated_course_context(world, actor, q, option):
    """Carry actual composed purpose and scoped significance into election.

    This is an actor-local read, not another source of course availability,
    future assent, or a claim that the entire history is consciously known.
    A plural course does not inherit a solo or dyadic alternative.
    """
    pid=q.get('project_ref')
    if pid is None:return {}
    projects=[p for p in option.get('project_courses',[]) if p['project_id']==pid]
    if len(projects)!=1:return {}
    result={'available_project_course':copy(projects[0])}
    company=q.get('known_company_refs',[])
    if len(company)>1:
        history=_particular_company_history(world,actor,q)
        if history is not None:
            result['own_particular_company_history']=history
            from .expectation_afterlife import prospective_ensemble_affects
            from .collective_interruption import qualified_interruption_refs
            affects=prospective_ensemble_affects({**actor,'qualified_collective_interruption_refs':
                                                   qualified_interruption_refs(world,actor)},q)
            if affects:result['particular_company_affective_organizations']=affects
        return result
    target=company[0] if company else None
    food_origin=None
    if q['operation'] in ('CARE','FEED'):
        src=world.get('routine_source_registry',{}).get(q['source_ref'],{})
        p=src.get('process',{})
        if (src.get('actor')!=actor['id'] or p.get('routine_project_ref')!=pid
                or p.get('source_ref')!=q['source_ref'] or not p.get('recipient')):
            return result
        target=p['recipient']
        result['particular_care_recipient_ref']=target
        if q['operation']=='FEED':
            food_origin=p.get('supply_origin')
            if food_origin not in ('GIVER_HELD_FOOD','SHARED_SITE_FOOD','MUTUAL_AID_FOOD'):return result
            result['particular_feeding_means']={'recipient_ref':target,'material_food_source':food_origin,
                'not_future_availability_or_actor_knowledge_of_supply':True}
    selected=[]
    for a in option.get('practical_alternatives',[]):
        req=a.get('world_request',{})
        if (a.get('actor')!=actor['id'] or a.get('as_of_clock')!=world['clock']
                or a.get('project_id')!=pid or a.get('operation')!=q['operation']
                or req.get('operation')!=q['operation']
                or req.get('addressed_party_ref')!=target
                or req.get('material_object_ref') is not None
                or a.get('binding_status')!=('QUALIFIED_AS_PRESENT' if target else 'NO_ADDRESSED_PARTY')):
            continue
        if target and a.get('singing_course_context') is not None:continue
        fields=('option_id','binding_status','anticipated_difference',
                'beneficiary_as_apprehended','course_historical_currents',
                'course_psychodynamic_status','course_affective_organizations',
                'affective_course_status','prior_actor_appraisals','mediated_practice_affective_organizations')
        row={k:copy(a[k]) for k in fields if k in a}
        if q['operation'] in ('CARE','FEED'):
            # No unqualified project-wide affect passes through the older
            # generic field when projecting an exact particular care course.
            row.pop('course_affective_organizations',None);row.pop('affective_course_status',None)
            rows=_qualified_particular_care_affects(actor,q,a,target,food_origin)
            if q['operation']=='FEED':
                appraisals=[x for x in a.get('prior_actor_appraisals',[])
                            if _particular_care_expectation_origin(actor,q,target,x.get('expectation_ref'),food_origin) is not None]
                row.pop('prior_actor_appraisals',None)
                if appraisals:row['prior_actor_appraisals']=copy(appraisals)
            if rows:
                row['course_affective_organizations']=rows
                row['affective_course_status']=('OPPOSED_AFFECTIVE_ORIENTATIONS' if
                    {'APPROACH','WITHHOLD'}<={x['course_orientation'] for x in rows}
                    else 'DIFFERENTIATED_AFFECTIVE_SIGNIFICANCE')
        selected.append(row)
    if selected:
        result['situated_course_alternatives']=selected
        result['present_significance_not_future_permission_or_selected_intent']=True
    return result


def prospective_course_packet(world,actor,days):
    situated=compose(materialize(actor,world),actor_access(actor,world))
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
            symbolic_care=particular_symbolic_care_currents(world,actor,situated,q,o) if scope=='ORDINARY_OWN' else []
            offered.append({'scope':scope,'option':copy(q),
                            **({'particular_symbolic_care_currents':symbolic_care} if symbolic_care else {}),
                            'psychodynamic_status':o.get('psychodynamic_status','NO_RECORDED_OPPOSED_CURRENT'),
                            'opposed_currents':copy(o.get('opposed_currents',{})),
                            **_situated_course_context(world,actor,q,o),
                            **({'own_received_course_history':history} if history else {}),
                            **({'own_received_related_remunerated_history':predecessor} if predecessor else {})})
    return {'actor':{'id':actor['id'],'role':actor['role'],'body':copy(actor['body'])},
            'clock':world['clock'],'days':days,'options':offered,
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
