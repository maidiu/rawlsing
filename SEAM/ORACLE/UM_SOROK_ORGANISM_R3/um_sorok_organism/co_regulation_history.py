"""SORACLE R14: material co-regulation becomes acquired, fallible practical orientation.

One aggregate period of historically scoped care CAN be material for later
development without inventing individual care scenes. Objective care hours do
not equal love, recognized benefactor, attachment certainty, the caregiver's
future consent, or a conscious autobiographical memory.

Constitution is an actor-owned read; the only psychological writer is the
existing development.admit transaction. A later ACTUALLY SENSED co-presence
can qualify a fictional semantic proposal to seek this particular person.
The world then independently decides whether that person participates.
"""
from .types import GRADE, stable_id, copy, digest
from .organism import eligible
from .plural_care_paths import _delta


def conserve_received_period_care(recipient, period):
    """Persist one potential lived bodily condition, not scenes or affection."""
    if type(period) is not dict or period.get('recipient')!=recipient.get('id'):
        raise ValueError('COREGULATION_WRONG_RECIPIENT')
    if not (period.get('id') and period.get('giver') and
            period.get('source_ref') and
            period.get('grade')=='SOURCEFREE_QUALIFIED_AGGREGATE_CARE'):
        raise ValueError('COREGULATION_UNQUALIFIED_PERIOD')
    hours=period.get('modeled_labor_hours')
    effect=period.get('recipient_comfort_effect_model')
    if type(hours) not in (int,float) or type(effect) not in (int,float):
        raise ValueError('COREGULATION_INVALID_PERIOD_MAGNITUDE')
    if hours<=0 or effect<=0:return None
    if recipient['body']['sensor']<.05:
        # The world may model material care without inferring that the person
        # registered its social source through this sensory system.
        return None
    ident=stable_id('undergone_care_period',{
        'actor':recipient['id'],'world_ref':period['id']})
    records=recipient.setdefault('undergone_care_periods',[])
    if any(x.get('id')==ident for x in records):
        raise ValueError('COREGULATION_DUPLICATE_PERIOD_EXPOSURE')
    row={
        'id':ident,'actor':recipient['id'],'caregiver_ref':period['giver'],
        'world_period_ref':period['id'],'source_ref':period['source_ref'],
        'location':period['site'],'from_clock':period['start_clock'],
        'through_clock':period['end_clock'],
        'aggregate_modeled_care_hours':round(hours,3),
        'aggregate_modeled_bodily_relief':round(effect,5),
        'historical_exposure_kind':'MODELED_BODILY_CO_REGULATION',
        'caregiver_consent_at_individual_unrendered_times':'NOT_PROVED',
        'actor_identified_source_of_relief':'NOT_ESTABLISHED',
        'attachment_or_trust':'NOT_ESTABLISHED',
        'conscious_memories_of_each_episode':'NOT_GENERATED',
        'grade':GRADE}
    records.append(row)
    return row


def conserve_received_period_provision(recipient,period):
    """Bodily nutrition history, NOT a claim of personally recognized care."""
    if period.get('recipient')!=recipient.get('id') or period.get('grade')!=(
            'SOURCEFREE_QUALIFIED_MATERIAL_PROVISIONING'):
        raise ValueError('COREGULATION_UNQUALIFIED_PROVISION_PERIOD')
    gain=period['actual_recipient_nutrition_gain']
    hours=period['modeled_labor_hours']
    if gain<=0 or hours<=0 or recipient['body']['sensor']<.05:return None
    ident=stable_id('undergone_provision_period',{'actor':recipient['id'],
                                                  'world_ref':period['id']})
    records=recipient.setdefault('undergone_care_periods',[])
    if any(x.get('id')==ident for x in records):
        raise ValueError('COREGULATION_DUPLICATE_PERIOD_EXPOSURE')
    row={'id':ident,'actor':recipient['id'],'caregiver_ref':period['giver'],
         'world_period_ref':period['id'],'source_ref':period['source_ref'],
         'location':period['location'],'from_clock':period['start_clock'],
         'through_clock':period['end_clock'],'aggregate_modeled_care_hours':hours,
         'aggregate_modeled_nutrition_gain':gain,
         'historical_exposure_kind':'MODELED_BODILY_PROVISIONING',
         'actor_identified_source_of_relief':'NOT_ESTABLISHED',
         'caregiver_consent_at_individual_unrendered_times':'NOT_PROVED',
         'attachment_or_trust':'NOT_ESTABLISHED',
         'conscious_memories_of_each_episode':'NOT_GENERATED','grade':GRADE}
    records.append(row)
    return row


def relational_period_eligible(actor,row,experience):
    """Aggregate nutrition alone cannot tell a child who fed them.

    A separately lived positive nutrition event from this person and a
    later actual encounter are required before this bounded model can
    use the aggregate as material for actor-local relational formation.
    """
    clock=experience.get('clock',-1)
    if row.get('through_clock',float('inf'))>clock:return False
    if row.get('historical_exposure_kind')!='MODELED_BODILY_PROVISIONING':
        return True
    if (experience.get('own_action') in ('RECEIVED_CARE','RECEIVED_FEEDING')
            or row.get('actor')!=actor.get('id')
            or row.get('aggregate_modeled_nutrition_gain',0)<=0):return False
    return any(x.get('actor')==actor.get('id')
               and x.get('giver_ref')==row.get('caregiver_ref')
               and type(x.get('clock')) is int and x['clock']<clock
               and x.get('received_cue_ref')
               and x.get('actual_felt_body_change_model',{}).get('nutrition',0)>0
               for x in actor.get('experienced_care_events',[]))


def possible_acquired_regulation(actor,experience,event_ref):
    """Current received co-presence is required to reinterpret a prior period."""
    if actor.get('id')!=experience.get('actor') or not event_ref:
        raise ValueError('COREGULATION_FOREIGN_EXPERIENCE')
    received={c['id']:c for c in experience.get('perceived_cues',[])
              if type(c) is dict and type(c.get('id')) is str
              and c.get('kind')=='coactor_present'
              and type(c.get('source_actor')) is str}
    if not received:return []
    known={x.get('caregiver_ref') for x in
           actor.get('co_regulation_orientations',[])
           if x.get('status')=='ACTIVE'}
    results=[]
    for partner in sorted({c['source_actor'] for c in received.values()}):
        if partner in known:continue
        history=[x for x in actor.get('undergone_care_periods',[])
                 if x.get('caregiver_ref')==partner and
                 x.get('aggregate_modeled_care_hours',0)>0 and
                 relational_period_eligible(actor,x,experience)]
        if not history:continue
        cues=[c for c in received.values() if c['source_actor']==partner]
        results.append({
            'kind':'POSSIBLE_ACQUIRED_CO_REGULATION',
            'source_care_period_refs':[x['id'] for x in history[-24:]],
            'caregiver_ref':partner,'current_perceived_cue_ref':cues[0]['id'],
            'candidate_operations':['SIGNAL','ORIENT','NO_NEW_ORIENTATION'],
            'readiness':'PARTICULAR_HISTORICAL_RELATIONAL_POSSIBILITY',
            'psychic_valuation':'NOT_YET_ADMITTED',
            'not_a_conscious_attribution_of_care':True,
            'caregiver_future_behavior':'INDEPENDENT_UNKNOWN',
            'no_fictitious_microepisode':True,'grade':GRADE})
    return results[:6]


def admit_co_regulation(actor,experience,event_ref,proposal):
    if actor.get('id')!=experience.get('actor'):
        raise ValueError('COREGULATION_ADMISSION_FOREIGN_ACTOR')
    partner=proposal.get('caregiver_ref')
    cue_id=proposal.get('perceived_cue_ref')
    if type(partner) is not str or not partner or partner==actor['id']:
        raise ValueError('COREGULATION_ADMISSION_INVALID_CAREGIVER')
    matches=[c for c in experience.get('perceived_cues',[])
             if type(c) is dict and c.get('id')==cue_id and
             c.get('kind')=='coactor_present' and
             c.get('source_actor')==partner]
    if len(matches)!=1:
        raise ValueError('COREGULATION_ADMISSION_NO_LIVED_COPRESENCE')
    referenced=proposal.get('period_refs',[])
    lived_refs=proposal.get('lived_care_event_refs',[])
    if (type(referenced) is not list or type(lived_refs) is not list or
            not 1<=len(referenced)+len(lived_refs)<=40 or
            len(referenced)>24 or len(lived_refs)>16 or
            any(type(x) is not str for x in referenced+lived_refs) or
            len(set(referenced+lived_refs))!=len(referenced)+len(lived_refs)):
        raise ValueError('COREGULATION_ADMISSION_NO_QUALIFIED_SOURCES')
    personal={x['id']:x for x in actor.get('undergone_care_periods',[])
              if x.get('caregiver_ref')==partner
              and relational_period_eligible(actor,x,experience)}
    lived={x['id']:x for x in actor.get('experienced_care_events',[])
           if x.get('giver_ref')==partner and
           x.get('event_ref')!=event_ref and
           type(x.get('clock')) is int and
           type(experience.get('clock')) is int and
           x['clock']<experience['clock']}
    if (any(x not in personal for x in referenced) or
            any(x not in lived for x in lived_refs)):
        raise ValueError('COREGULATION_ADMISSION_FOREIGN_CARE_HISTORY')
    if any(x.get('caregiver_ref')==partner and x.get('status')=='ACTIVE'
           for x in actor.get('co_regulation_orientations',[])):
        raise ValueError('COREGULATION_ADMISSION_ALREADY_ACTIVE')
    ident=stable_id('acquired_coregulation',{
        'actor':actor['id'],'partner':partner,'event':event_ref,
        'periods':referenced,'lived_events':lived_refs,'cue':cue_id})
    row={
        'id':ident,'actor':actor['id'],'caregiver_ref':partner,
        'origin_event':event_ref,'experience_ref':experience.get('ref'),
        'current_perceived_cue_ref':cue_id,
        'source_care_period_refs':copy(referenced),
        'source_lived_care_event_refs':copy(lived_refs),
        'possible_operation':'SIGNAL','status':'ACTIVE',
        'scope_location':experience.get('location'),
        'origin_event_clock':experience.get('clock'),
        'actor_identifies_help_as_social_power':'NOT_ESTABLISHED',
        'caregiver_will_respond':'NOT_ASSUMED',
        'affection_and_moral_merit':'NOT_INFERRED',
        'conscious_actor_reason':'NOT_INFERRED',
        'hypothesis':'ACQUIRED_PARTICULAR_CO_REGULATION_ORIENTATION',
        'grade':GRADE}
    actor.setdefault('co_regulation_orientations',[]).append(row)
    return {'kind':'ACQUIRE_CO_REGULATION_ORIENTATION',
            'orientation_ref':ident,'source_periods':len(referenced),
            'source_lived_events':len(lived_refs),
            'recipient':actor['id'],'caregiver_ref':partner,'grade':GRADE}


def require_issued_care_candidates(actor,candidates,*,issued_co_regulation=(),issued_plural_care=(),
                                   issued_reopened_care=(),issued_co_regulation_revision=()):
    """Preserve semantic choice, but only within the actual owner's issued basis.

    Aggregate-derived admission cannot use a personal receipt alone. Lived-only
    acquisition/revision keeps its existing owner checks. This is used in
    native atomic admit, including scratch replay of the exact issuer roster.
    """
    for c in candidates:
        kind=c.get('kind')
        if kind=='ACQUIRE_CO_REGULATION_ORIENTATION' and c.get('period_refs'):
            refs=c['period_refs'];lived=c.get('lived_care_event_refs',[])
            if (type(refs) is not list or type(lived) is not list
                    or any(type(x) is not str for x in refs+lived)):
                raise ValueError('COREGULATION_UNISSUED_AGGREGATE_SOURCE')
            partner=c.get('caregiver_ref');cue=c.get('perceived_cue_ref')
            own=any(q.get('caregiver_ref')==partner and q.get('current_perceived_cue_ref')==cue
                    and not lived and set(refs)<=set(q.get('source_care_period_refs',[]))
                    for q in issued_co_regulation)
            plural=any(q.get('caregiver_ref')==partner and q.get('perceived_cue_ref')==cue
                    and set(refs)<=set(q.get('aggregate_care_refs',[]))
                    and set(lived)<=set(q.get('high_resolution_care_refs',[])) for q in issued_plural_care)
            if not (own or plural):raise ValueError('COREGULATION_UNISSUED_AGGREGATE_SOURCE')
        elif kind in ('REOPEN_CO_REGULATION_ORIENTATION','REVISE_CO_REGULATION_ORIENTATION'):
            rows=[q for q in actor.get('co_regulation_orientations',[]) if q.get('id')==c.get('orientation_ref')]
            if len(rows)!=1 or not rows[0].get('source_care_period_refs'):continue
            if kind=='REOPEN_CO_REGULATION_ORIENTATION':
                allowed=any(q.get('orientation_ref')==rows[0]['id']
                    and q.get('source_personally_lived_care_ref')==c.get('care_event_ref')
                    and q.get('received_source_cue_ref')==c.get('perceived_cue_ref') for q in issued_reopened_care)
            else:
                allowed=any(q.get('orientation_ref')==rows[0]['id']
                    and q.get('recent_nonresponse_ref')==c.get('latest_response_ref') for q in issued_co_regulation_revision)
            if not allowed:raise ValueError('COREGULATION_UNISSUED_AGGREGATE_AFTERLIFE')


def sourcefree_co_regulation_proposal(possibilities):
    """One uniquely sourced prior caregiver, not a universal care reflex."""
    if len(possibilities)!=1:return []
    p=possibilities[0]
    return [{'kind':'ACQUIRE_CO_REGULATION_ORIENTATION',
             'caregiver_ref':p['caregiver_ref'],
             'period_refs':p['source_care_period_refs'],
             'perceived_cue_ref':p['current_perceived_cue_ref'],
             'sourcefree_no_conscious_knowledge':True}]


def recruit_co_regulation(constitution,access):
    if constitution.actor!=access.actor:
        raise ValueError('COREGULATION_RECRUITMENT_FOREIGN_ACTOR')
    present={x.get('source_actor') for x in access.cues
             if type(x) is dict and x.get('kind')=='coactor_present'}
    offered=[];readset=[]
    if not eligible(constitution.body,'SIGNAL')[0]:
        return {'offered':offered,'readset':readset}
    # A corresponding caregiver is *present*, but can still decline to act.
    suspended=[]
    for record in constitution.co_regulation_orientations:
        if record.get('status')!='ACTIVE' or record.get('caregiver_ref') not in present:
            continue
        if record.get('scope_location') not in (None,access.location):
            continue
        if record.get('interpretation_phase')=='UNRESOLVED_AFTER_NONRESPONSE':
            # Prior care still happened; a later unsuccessful call can
            # destabilize THIS fallback without erasing material history.
            readset.append(record['id'])
            suspended.append({'orientation_ref':record['id'],
                'previous_caregiver_ref':record['caregiver_ref'],
                'history_not_deleted':True,
                'does_not_identify_caregiver_intention':True,
                'grade':GRADE})
            continue
        personally_sensed_support=[
            {'response_ref':x['id'],
             'event_clock':x.get('event_clock'),
             'bodily_regulation_sensed':True}
            for x in record.get('response_history',[])
            if x.get('felt_bodily_relief_on_this_call',False) is True
            and type(x.get('event_clock')) is int
            and x['event_clock']<=constitution.clock]
        personally_sensed_support += [
            {'response_ref':x['id'],'event_clock':x.get('clock'),
             'bodily_regulation_sensed':True}
            for x in getattr(constitution,'experienced_care_events',[])
            if x.get('giver_ref')==record['caregiver_ref']
            and type(x.get('clock')) is int
            and record.get('origin_event_clock') is not None
            and record['origin_event_clock']<=x['clock']<=constitution.clock]
        offered.append({
            'personally_sensed_support_history':sorted(
                personally_sensed_support,key=lambda x:x['event_clock']),
            'caregiver_ref':record['caregiver_ref'],
            'orientation_ref':record['id'],
            'source_care_period_refs':copy(record['source_care_period_refs']),
            'interpretation_phase':record.get('interpretation_phase','PROVISIONAL'),
            'reopened_after_actual_contradiction':(
                record.get('interpretation_phase')
                =='OPEN_AFTER_LIVED_CARE_NOT_SETTLED_TRUST'
                and any(x.get('after')=='UNRESOLVED_AFTER_NONRESPONSE'
                        for x in record.get('interpretation_history',[]))),
            'prior_unfinished_personally_sensed_call_count':len([
                x for x in record.get('response_history',[])
                if x.get('analyst_qualified_experience_class')==
                   'UNFINISHED_ATTEMPT_WITH_RECEIVED_SIGN']),
            'action':'SIGNAL',
            'score':.22,
            'historical_ground':'SOURCEFREE_LIVED_CO_REGULATION_HISTORY',
            'not_child_conscious_causal_theory':True,
            'coactor_consent':'INDEPENDENT_UNDECIDED',
            'grade':GRADE})
        readset.append(record['id'])
    return {'offered':offered,'readset':readset,
            'suspended_after_contradiction':suspended,'grade':GRADE}


def addressed_signal_alternatives(constitution,access,option,*,active_forms=None):
    if option.get('action')!='SIGNAL':return []
    history=recruit_co_regulation(constitution,access)
    alternatives=[{
        'option_id':stable_id('historically_addressed_signal',{
            'actor':constitution.actor,'clock':constitution.clock,
            'partner':p['caregiver_ref'],'orientation':p['orientation_ref']}),
        'actor':constitution.actor,'as_of_clock':constitution.clock,
        'operation':'SIGNAL','project_id':None,
        'grounds_status':'HISTORICALLY_ACQUIRED_CO_REGULATION',
        'anticipated_difference':None,
        'beneficiary_as_apprehended':'NOT_INFERRED',
        'world_request':{
            'operation':'SIGNAL',
            'addressed_party_ref':p['caregiver_ref'],
            'material_object_ref':None},
        'binding_status':'HISTORICALLY_ADDRESSED_PARTNER_PRESENT',
        'origin_orientation_ref':p['orientation_ref'],
        'source_period_refs':p['source_care_period_refs'],
        'personally_sensed_support_history':copy(
            p.get('personally_sensed_support_history',[])),
        'reopened_after_actual_contradiction':p.get(
            'reopened_after_actual_contradiction',False),
        'prior_unfinished_personally_sensed_call_count':p.get(
            'prior_unfinished_personally_sensed_call_count',0),
        'caregiver_participation_not_required_or_assumed':True,
        'not_a_conscious_reason_or_love_claim':True,
        'source_grade':GRADE}
        for p in history['offered']]
    # Only the already-standing, presently recruited particular valuation
    # may qualify an existing addressed course. No new SIGNAL power or
    # caregiver permission follows from affect, nor is affect a scalar vote.
    for alt in alternatives:
        giver=alt['world_request']['addressed_party_ref']
        currents=[]
        for fid,form in sorted((active_forms or {}).items()):
            affect=form.get('lived_affect') or {};basis=affect.get('basis') or {}
            if (basis.get('source_kind') not in ('RECEIVED_PARTICULAR_CARE','RECONSTITUTED_PARTICULAR_CARE','PARTICULAR_CALL_NONRESPONSE_AFFECT','PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT')
                    or basis.get('received_care_affect_scope')!={'giver_ref':giver,'location':access.location}):continue
            currents.append({'form_ref':fid,'affect_digest':digest(affect),
                'orientation':affect['course_orientation'],'source_kind':basis['source_kind'],
                **({'own_received_care_ref':basis['received_care_affect_source']['care_event_ref']} if basis.get('received_care_affect_source') else {'own_unfinished_call_response_ref':basis['particular_call_nonresponse_source']['response_ref']} if basis.get('particular_call_nonresponse_source') else {'own_responded_call_care_ref':basis['particular_call_relief_source']['care_ref']}),
                'parent_affect_ref':basis.get('object_affect_ref')})
        if currents:
            orientations={q['orientation'] for q in currents}
            alt['particular_care_affective_currents_analytic_only']={
                'giver_ref':giver,'location':access.location,'currents':currents,
                'status':('UNRESOLVED_PARTICULAR_CONTRADICTION' if len(orientations)>1 else next(iter(orientations))),
                'not_automatic_selection_or_other_consent':True}
    return alternatives


def choose_historically_situated_signal(options,body):
    """Fallible fallback: a need-bearing actor can *try* to summon a prior carer.

    This is not a universal infant reflex; it only operates if an already
    admitted orientation and the person's actual current availability match.
    A project, contrary pressure or ambiguous eligible caregivers defeats it.
    """
    if type(body) is not dict:
        return None
    # The child can seek a historically constituted caregiver amid hunger,
    # exhaustion or discomfort. No universal 'want affection' score is
    # manufactured, and no independent Other is precommitted to respond.
    need=(body.get('comfort',1)<.43 or body.get('nutrition',1)<.55
          or body.get('rest',1)<.40)
    if not need:
        return None
    if any(o.get('project_courses') for o in options):
        return None
    qualified=[]
    for o in options:
        if o.get('action')!='SIGNAL' or o.get('psychodynamic_status')=='UNRESOLVED_CONTRADICTION':
            continue
        for alt in o.get('practical_alternatives',[]):
            if alt.get('grounds_status')=='HISTORICALLY_ACQUIRED_CO_REGULATION':
                qualified.append(alt)
    if len(qualified)!=1:return None
    if any(q.get('particular_care_affective_currents_analytic_only',{}).get('status')
            in ('WITHHOLD','UNRESOLVED_PARTICULAR_CONTRADICTION') for q in qualified):return None
    return {
        'action':'SIGNAL','practical_option_id':qualified[0]['option_id'],
        'project_id':None,
        'selection_grade':'SOURCEFREE_RELATIONALLY_GROUNDED_CALL_ATTEMPT',
        'other_response_is_independently_settled':True}


def record_lived_co_regulation_response(actor, experience, selection, event_ref,
                                       bodily_before=None,bodily_after=None):
    """The learner's actually attempted signal acquires a fallible afterlife.

    'World did not join' is not automatically 'caregiver does not love me'.
    A sign of attempted action must be received by this actor. The partner
    must have been frozen in the *actor-selected practical alternative*,
    not supplied by a third-party retrospective narrative.
    """
    if experience.get('actor')!=actor.get('id') or not event_ref:
        raise ValueError('COREGULATION_RESPONSE_FOREIGN_ACTOR')
    selected=(selection or {}).get('source_co_regulation_orientation_ref')
    if selected is None:return None
    if experience.get('own_action')!='SIGNAL' or (
            experience.get('felt_enactment') or {}).get(
                'attempted_operation')!='SIGNAL':
        raise ValueError('COREGULATION_RESPONSE_NOT_OWN_SIGNAL')
    orientations=[x for x in actor.get('co_regulation_orientations',[])
                  if x.get('id')==selected]
    if len(orientations)!=1:
        raise ValueError('COREGULATION_RESPONSE_UNKNOWN_ORIENTATION')
    original=orientations[0]
    addressed=(selection or {}).get('world_request',{}).get('addressed_party_ref')
    if addressed!=original['caregiver_ref']:
        raise ValueError('COREGULATION_RESPONSE_NOT_SELECTED_CAREGIVER')
    signs=[c for c in experience.get('perceived_cues',[])
           if type(c) is dict and c.get('kind')=='performed_signal'
           and type(c.get('id')) is str and
           c.get('source_actor')==actor['id']]
    if len(signs)!=1:return None
    status=experience.get('status')
    if status not in ('PARTIAL','PERFORMED','BLOCKED'):
        return None
    delta=(_delta(bodily_before['comfort'],bodily_after['comfort'],
                  'RESPONDED_CALL_COMFORT')
           if bodily_before is not None and bodily_after is not None
           else 0.)
    felt_relief=(status=='PERFORMED' and delta>=.025)
    meaning=('UNFINISHED_ATTEMPT_WITH_RECEIVED_SIGN'
             if status=='PARTIAL' else
             'PERFORMED_SIGNAL_NOT_PROOF_OF_CARE'
             if status=='PERFORMED' else
             'BODILY_BLOCKED_SIGNAL_NOT_SOCIAL_REJECTION')
    ident=stable_id('lived_co_regulation_response',{
        'actor':actor['id'],'orientation':selected,'event':event_ref,
        'sign':signs[0]['id']})
    if any(x.get('id')==ident for x in original.get('response_history',[])):
        raise ValueError('COREGULATION_DUPLICATE_LIVED_RESPONSE')
    receipt={
        'id':ident,'actor':actor['id'],'orientation_ref':selected,
        'caregiver_ref':addressed,'event_ref':event_ref,
        'experience_ref':experience.get('ref'),
        'received_sign_ref':signs[0]['id'],
        'event_clock':experience.get('clock'),
        'body_comfort_difference_on_call':delta,
        'felt_bodily_relief_on_this_call':felt_relief,
        'relief_not_proof_of_other_intent':True,
        'attempted_operation':'SIGNAL',
        'actor_experienced_attempt_status':status,
        'received_sign_description':signs[0].get('description'),
        'analyst_qualified_experience_class':meaning,
        'caregiver_intention':'NOT_INFERRED_FROM_NONRESPONSE',
        'experienced_quality_of_care':'NOT_MEASURED',
        'does_not_retroactively_change_original_care':True,
        'grade':GRADE}
    original.setdefault('response_history',[]).append(receipt)
    return receipt


def qualified_unfinished_call(owner,orientation,response):
    """A failed particular solicitation is an actual lived course, not a label.

    Conserve the actor's selected address, received sign and independently
    settled unfinished activity. Never infer the recipient's motive.
    """
    aid=owner['id'] if isinstance(owner,dict) else owner.actor
    def rows(k):return owner.get(k,[]) if isinstance(owner,dict) else getattr(owner,k,[])
    other=orientation.get('caregiver_ref');clock=response.get('event_clock')
    ev=response.get('event_ref');ex=response.get('experience_ref');sign=response.get('received_sign_ref')
    if (orientation.get('actor')!=aid or response.get('actor')!=aid or response.get('orientation_ref')!=orientation.get('id')
            or response.get('caregiver_ref')!=other or response.get('attempted_operation')!='SIGNAL'
            or response.get('actor_experienced_attempt_status')!='PARTIAL'
            or response.get('analyst_qualified_experience_class')!='UNFINISHED_ATTEMPT_WITH_RECEIVED_SIGN'
            or type(clock) is not int or type(orientation.get('origin_event_clock')) is not int or clock<=orientation['origin_event_clock']
            or response.get('id')!=stable_id('lived_co_regulation_response',{'actor':aid,'orientation':orientation['id'],'event':ev,'sign':sign})):return None
    opt=stable_id('historically_addressed_signal',{'actor':aid,'clock':clock-1,'partner':other,'orientation':orientation['id']})
    paths=[p for p in rows('evidence_paths') if p.get('event')==ev and p.get('experience_ref')==ex]
    eps=[e for e in rows('lived_genesis_episodes') if e.get('actor')==aid and e.get('event_ref')==ev and e.get('experience_ref')==ex]
    parts=[p for p in rows('participation_history') if p.get('actor')==aid and p.get('event_ref')==ev and p.get('experience_ref')==ex]
    if len(paths)!=1 or len(eps)!=1 or len(parts)!=1:return None
    path,ep,part=paths[0],eps[0],parts[0]
    if (path.get('own_action')!='SIGNAL' or path.get('selected_project_refs')!=[] or path.get('practical_option_ref')!=opt
            or sign not in path.get('received_cue_refs',[]) or not any(c.get('ref')==sign and c.get('kind')=='performed_signal'
                and c.get('source_actor')==aid and 'attempt_not_completed' in c.get('tags',[]) for c in path.get('lived_affect_signs_analytic_only',[]))
            or ep.get('actor_felt_attempt')!='SIGNAL' or ep.get('clock')!=clock or ep.get('location')!=orientation.get('scope_location')
            or ep.get('selected_project_refs')!=[] or ep.get('selected_addressed_party_ref')!=other
            or ep.get('selection_source')!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE' or ep.get('selected_possible_end_trial_ref')
            or ep.get('selected_practical_option_ref')!=opt or not ep.get('unfinished_own_activity') or sign not in ep.get('received_sign_refs',[])
            or ep.get('id')!=stable_id('personally_lived_genesis_episode',{'actor':aid,'event':ev,'experience':ex})
            or part.get('own_attempted_operation')!='SIGNAL' or part.get('own_selected_addressed_party_ref')!=other
            or part.get('own_status')!='PARTIAL' or part.get('experienced_clock')!=clock or sign not in part.get('received_cue_refs',[])
            or part.get('id')!=stable_id('participation',{'actor':aid,'event':ev,'experience':ex,'operation':'SIGNAL'})):return None
    return {'response_ref':response['id'],'event_ref':ev,'clock':clock,'response_digest':digest(response),
            'episode_ref':ep['id'],'episode_digest':digest(ep),'participation_digest':digest(part),'path_digest':digest(path)}


def qualified_aggregate_regulation_origin(owner,orientation,origin_path,*,prior_nutrition=False):
    """One actor-owned aggregate origin, reusable after positive or failed calls.

    Objective producer standing is independently required by runtime issuance
    and constitution projection. No claim of remembered individual care.
    """
    def get(k):return owner.get(k,[]) if isinstance(owner,dict) else getattr(owner,k,[])
    aid=owner['id'] if isinstance(owner,dict) else owner.actor
    o=orientation;periods=o.get('source_care_period_refs',[])
    if type(periods) is not list or any(type(r) is not str for r in periods) or len(set(periods))!=len(periods):return None
    if not periods:return []
    other=o.get('caregiver_ref');origin=o.get('origin_event_clock')
    if (o.get('actor')!=aid or type(origin) is not int or not isinstance(other,str) or other==aid
            or not any(c.get('ref')==o.get('current_perceived_cue_ref') and c.get('kind')=='coactor_present'
                       and c.get('source_actor')==other for c in origin_path.get('lived_affect_signs_analytic_only',[]))):return None
    aggregate=[]
    for ref in periods:
        rows=[q for q in get('undergone_care_periods') if q.get('id')==ref]
        if len(rows)!=1:return None
        q=rows[0];kind=q.get('historical_exposure_kind')
        if (q.get('actor')!=aid or q.get('caregiver_ref')!=other
                or kind not in ('MODELED_BODILY_CO_REGULATION','MODELED_BODILY_PROVISIONING')):return None
        provision=kind=='MODELED_BODILY_PROVISIONING'
        prefix='undergone_provision_period' if provision else 'undergone_care_period'
        relief='aggregate_modeled_nutrition_gain' if provision else 'aggregate_modeled_bodily_relief'
        if (not isinstance(q.get('world_period_ref'),str) or not isinstance(q.get('source_ref'),str)
                or q.get('id')!=stable_id(prefix,{'actor':aid,'world_ref':q['world_period_ref']})
                or q.get('grade')!=GRADE or type(q.get('from_clock')) is not int
                or type(q.get('through_clock')) is not int
                or not 0<=q['from_clock']<q['through_clock']<=origin
                or any(type(q.get(key)) not in (int,float) or not 0<q[key]<float('inf')
                       for key in ('aggregate_modeled_care_hours',relief))
                or (provision and not prior_nutrition)):return None
        aggregate.append({'period_ref':ref,'period_digest':digest(q)})
    return aggregate


def qualified_initial_nonresponse_suspension(owner,orientation,clock):
    """Historical relational interruption, not an enduring verdict about the Other."""
    def get(k):return owner.get(k,[]) if isinstance(owner,dict) else getattr(owner,k,[])
    aid=owner['id'] if isinstance(owner,dict) else owner.actor
    o=orientation;hist=o.get('interpretation_history',[]);refs=o.get('source_lived_care_event_refs',[])
    periods=o.get('source_care_period_refs',[])
    origin=o.get('origin_event_clock');other=o.get('caregiver_ref');cue=o.get('current_perceived_cue_ref')
    if (not hist or type(refs) is not list or type(periods) is not list or not (refs or periods)
            or any(type(r) is not str for r in refs+periods) or len(set(refs+periods))!=len(refs)+len(periods)
            or o.get('actor')!=aid or type(origin) is not int or type(clock) is not int or origin>=clock
            or cue!='presence:'+str(other)+':'+str(origin)
            or o.get('id')!=stable_id('acquired_coregulation',{'actor':aid,'partner':other,'event':o.get('origin_event'),
                'periods':periods,'lived_events':refs,'cue':cue})):return None
    def path(ev,ex,sign):
        rows=[p for p in get('evidence_paths') if p.get('event')==ev and p.get('experience_ref')==ex and sign in p.get('received_cue_refs',[])]
        return rows[0] if len(rows)==1 else None
    op=path(o.get('origin_event'),o.get('experience_ref'),cue)
    if not op:return None
    def earlier(c):
        return (c.get('actor')==aid and c.get('giver_ref')==other and type(c.get('clock')) is int and c['clock']<origin
                and c.get('id')==stable_id('personally_experienced_care',{'actor':aid,'event':c.get('event_ref'),'care_cue':c.get('received_cue_ref')})
                and any(type(v) in (int,float) and 0<v<=1 for v in c.get('actual_felt_body_change_model',{}).values()))
    cares=[]
    for ref in refs:
        rows=[c for c in get('experienced_care_events') if c.get('id')==ref and earlier(c)]
        if len(rows)!=1:return None
        c=rows[0];cp=path(c['event_ref'],c['experience_ref'],c['received_cue_ref'])
        if not cp:return None
        cares.append({'care_ref':ref,'care_digest':digest(c),'path_digest':digest(cp)})
    aggregate=qualified_aggregate_regulation_origin(owner,o,op,prior_nutrition=any(
        earlier(c) and c.get('actual_felt_body_change_model',{}).get('nutrition',0)>0
        and path(c['event_ref'],c['experience_ref'],c['received_cue_ref']) for c in get('experienced_care_events')))
    if aggregate is None:return None
    first=hist[0];sources=first.get('qualified_nonresponse_sources',[])
    if (first.get('before')!='PROVISIONAL' or first.get('after')!='UNRESOLVED_AFTER_NONRESPONSE'
            or not 2<=len(sources)<=8 or len({q.get('response_ref') for q in sources})!=len(sources)):return None
    responses=o.get('response_history',[]);clocks=[]
    for q in sources:
        rr=[r for r in responses if r.get('id')==q.get('response_ref')]
        if len(rr)!=1 or qualified_unfinished_call(owner,o,rr[0])!=q:return None
        clocks.append(q['clock'])
    if (clocks!=sorted(set(clocks)) or clocks[-1]>clock or first.get('changed_at_event')!=sources[-1]['event_ref']
            or first.get('new_lived_response_ref')!=sources[-1]['response_ref']):return None
    # Later actual reinterpretation is compatible with this earlier exercise.
    for h in hist[1:]:
        ev=h.get('event_ref',h.get('changed_at_event'))
        cs={c['clock'] for c in get('experienced_care_events') if c.get('event_ref')==ev and type(c.get('clock')) is int}
        cs.update(r['event_clock'] for r in responses if r.get('event_ref')==ev and type(r.get('event_clock')) is int)
        if len(cs)!=1 or next(iter(cs))<=clock:return None
    return {'orientation_ref':o['id'],'caregiver_ref':other,'as_of_clock':clock,'scope_location':o.get('scope_location'),
            'origin_event_ref':o['origin_event'],'origin_path_digest':digest(op),'earlier_care_sources':cares,
            **({'original_aggregate_care_basis':aggregate} if aggregate else {}),
            'transition_digest':digest(first),'nonresponse_sources':sources,
            'not_a_claim_about_other_motive_or_permanent_availability':True}


def qualified_nonresponse_suspension(owner,orientation,clock):
    """Read a suspended relation at the actual time of its exercise.

    Keep the original first-suspension basis stable. Recurrent suspension
    adds an ordered lived chain: each new suspension follows actual fresh
    care and its own distinct unfinished calls. Later reinterpretation is
    not retrospective erasure, nor is any phase a verdict about the Other.
    """
    initial=qualified_initial_nonresponse_suspension(owner,orientation,clock)
    if initial:return initial
    def get(k):return owner.get(k,[]) if isinstance(owner,dict) else getattr(owner,k,[])
    aid=owner['id'] if isinstance(owner,dict) else owner.actor
    o=orientation;hist=o.get('interpretation_history',[]);other=o.get('caregiver_ref')
    if len(hist)<3 or type(clock) is not int:return None
    first=qualified_initial_nonresponse_suspension(owner,{**o,'interpretation_history':hist[:1]},clock)
    if not first:return None
    responses=o.get('response_history',[]);care=get('experienced_care_events')
    paths=get('evidence_paths');parts=get('participation_history')
    current=first['nonresponse_sources'];transition=first['transition_digest'];last=current[-1]['clock']
    phase='UNRESOLVED_AFTER_NONRESPONSE';prior=[];reopenings=[];previous_reopen=None
    for h in hist[1:]:
        if phase=='UNRESOLVED_AFTER_NONRESPONSE':
            if h.get('before')!=phase or h.get('after')!='OPEN_AFTER_LIVED_CARE_NOT_SETTLED_TRUST':return None
            rows=[c for c in care if c.get('id')==h.get('personally_lived_care_ref') and c.get('event_ref')==h.get('event_ref')]
            if len(rows)!=1:return None
            c=rows[0];t=c.get('clock')
            if type(t) is not int or t<=last:return None
            if t>clock:break
            ev=c['event_ref'];ex=c.get('experience_ref');sign=c.get('received_cue_ref')
            if (c.get('actor')!=aid or c.get('giver_ref')!=other or c.get('location')!=o.get('scope_location')
                    or c.get('id')!=stable_id('personally_experienced_care',{'actor':aid,'event':ev,'care_cue':sign})
                    or c.get('not_aggregate_daily_episode')!='ACTUAL_WORLD_TRANSACTION'):return None
            pp=[p for p in paths if p.get('event')==ev and p.get('experience_ref')==ex and sign in p.get('received_cue_refs',[])]
            ps=[p for p in parts if p.get('actor')==aid and p.get('event_ref')==ev and p.get('experience_ref')==ex
                and p.get('experienced_clock')==t and sign in p.get('received_cue_refs',[])]
            if len(pp)!=1 or len(ps)!=1:return None
            p=pp[0];part=ps[0];operation=part.get('own_attempted_operation')
            if part.get('id')!=stable_id('participation',{'actor':aid,'event':ev,'experience':ex,'operation':operation}):return None
            signs=[s for s in p.get('lived_affect_signs_analytic_only',[]) if s.get('ref')==sign]
            if len(signs)!=1:return None
            s=signs[0]
            if c.get('source_care_event_type')=='RECEIVED_UNSOLICITED_CARE':
                if (p.get('own_action') not in ('RECEIVED_CARE','RECEIVED_FEEDING') or operation is not None
                        or part.get('felt_effect_grade')!='SOMATIC_CARE_CANDIDATE' or part.get('own_status')!='OBSERVED'
                        or s.get('kind') not in ('performed_care','performed_feed') or s.get('source_actor')!=other):return None
            elif c.get('source_care_event_type')=='INDEPENDENT_CARE_RESPONSE_TO_SIGNAL':
                if (p.get('own_action')!='SIGNAL' or operation!='SIGNAL' or part.get('own_status')!='PERFORMED'
                        or part.get('reciprocated_partner_actor_visible')!=other or s.get('kind')!='performed_signal'
                        or s.get('source_actor')!=aid):return None
            else:return None
            delta={}
            for d in part.get('bodily_differences_objective_analytic_not_actor_beliefs',[]):
                feature=d.get('feature')
                if feature not in ('comfort','nutrition'):continue
                if (feature in delta or d.get('source')!='ACTUAL_ACTOR_BODY_DELTA'
                        or any(type(d.get(k)) not in (int,float) or not 0<=d[k]<=1 for k in ('prior','after'))):return None
                delta[feature]=round(d['after']-d['prior'],5)
            if set(delta)!={'comfort','nutrition'} or delta!=c.get('actual_felt_body_change_model') or not any(v>0 for v in delta.values()):return None
            prior.append({'transition_digest':transition,'nonresponse_sources':current})
            previous_reopen={'care_ref':c['id'],'clock':t,'care_digest':digest(c),'path_digest':digest(p),
                             'participation_digest':digest(part),'transition_digest':digest(h)}
            reopenings.append(previous_reopen);phase=h['after'];last=t
        else:
            if h.get('before')!=phase or h.get('after')!='UNRESOLVED_AFTER_NONRESPONSE':return None
            sources=h.get('qualified_nonresponse_sources',[])
            if (not 2<=len(sources)<=8 or len({q.get('response_ref') for q in sources})!=len(sources)
                    or h.get('reopened_from_lived_care_ref')!=previous_reopen['care_ref']
                    or h.get('fresh_nonresponse_refs')!=[q.get('response_ref') for q in sources]):return None
            ts=[]
            for q in sources:
                rr=[r for r in responses if r.get('id')==q.get('response_ref')]
                if len(rr)!=1 or qualified_unfinished_call(owner,o,rr[0])!=q:return None
                ts.append(q['clock'])
            if (ts!=sorted(set(ts)) or ts[0]<=last or h.get('changed_at_event')!=sources[-1]['event_ref']
                    or h.get('new_lived_response_ref')!=sources[-1]['response_ref']):return None
            if ts[-1]>clock:break
            current=sources;transition=digest(h);last=ts[-1];phase=h['after']
    if phase!='UNRESOLVED_AFTER_NONRESPONSE' or not reopenings:return None
    return {**first,'transition_digest':transition,'nonresponse_sources':current,
            'prior_suspension_sources':prior,'reopening_sources':reopenings}


def _revisable_response_course(actor, orientation):
    """A renewed relation is historically open, not immune to later failure.

    Both initial and reopened paths require actual personal settlements. For
    a reopened path, count only particular failed calls *after* the
    actual new care which reopened this same orientation. Old disappointment
    remains history, not a substitute for another lived contradiction. Neither
    a refusal nor a failed material contribution proves a private motive.
    """
    phase=orientation.get('interpretation_phase','PROVISIONAL')
    unfinished=sorted([x for x in orientation.get('response_history',[])
                       if qualified_unfinished_call(actor,orientation,x)],key=lambda x:x['event_clock'])
    if len({x['event_clock'] for x in unfinished})!=len(unfinished):return [],None
    if phase=='PROVISIONAL':
        return unfinished,None
    if phase!='OPEN_AFTER_LIVED_CARE_NOT_SETTLED_TRUST':
        return [],None
    history=orientation.get('interpretation_history',[])
    if not history:return [],None
    reopen=history[-1]
    if (reopen.get('before')!='UNRESOLVED_AFTER_NONRESPONSE' or
            reopen.get('after')!=phase):return [],None
    aid=actor['id']; other=orientation['caregiver_ref']
    care=[x for x in actor.get('experienced_care_events',[])
          if x.get('id')==reopen.get('personally_lived_care_ref')
          and x.get('event_ref')==reopen.get('event_ref')
          and x.get('actor')==aid and x.get('giver_ref')==other
          and type(x.get('clock')) is int
          and any(v>0 for v in x.get('actual_felt_body_change_model',{}).values())]
    if len(care)!=1:return [],None
    c=care[0]
    def exact_path(event,experience,sign,own=None):
        return len([p for p in actor.get('evidence_paths',[])
                    if p.get('event')==event and p.get('experience_ref')==experience
                    and sign in p.get('received_cue_refs',[])
                    and (own is None or p.get('own_action')==own)])==1
    if (c['id']!=stable_id('personally_experienced_care',{
            'actor':aid,'event':c['event_ref'],'care_cue':c['received_cue_ref']})
            or not exact_path(c['event_ref'],c['experience_ref'],c['received_cue_ref'])):
        return [],None
    recent=[]
    for x in unfinished:
        if (x.get('actor')!=aid or x.get('orientation_ref')!=orientation['id']
                or x.get('caregiver_ref')!=other
                or x.get('attempted_operation')!='SIGNAL'
                or x.get('actor_experienced_attempt_status')!='PARTIAL'
                or type(x.get('event_clock')) is not int or x['event_clock']<=c['clock']):
            continue
        if (x.get('id')!=stable_id('lived_co_regulation_response',{
                'actor':aid,'orientation':orientation['id'],'event':x['event_ref'],
                'sign':x['received_sign_ref']})
                or not exact_path(x['event_ref'],x['experience_ref'],x['received_sign_ref'],'SIGNAL')):
            continue
        recent.append(x)
    return recent,c['id']


def possible_revision_after_nonresponse(actor,experience,event_ref):
    """Recurrent actually sensed unfinished calls may destabilize a shortcut.

    No permanent rupture, rejection, pathologizing diagnosis or new motive
    is declared. The semantic developmental owner may abstain or provisionally
    suspend the automatic repeat-call policy while retaining the history.
    """
    if actor.get('id')!=experience.get('actor'):
        raise ValueError('COREGULATION_REVISION_FOREIGN_ACTOR')
    candidates=[]
    for orientation in actor.get('co_regulation_orientations',[]):
        if orientation.get('status')!='ACTIVE':continue
        recent,reopened_from=_revisable_response_course(actor,orientation)
        if (len({x['event_ref'] for x in recent})<2
                or recent[-1]['event_ref']!=event_ref):
            continue
        candidates.append({
            'kind':'POSSIBLE_REORGANIZATION_OF_CO_REGULATION',
            'orientation_ref':orientation['id'],
            'recent_nonresponse_ref':recent[-1]['id'],
            'contradicting_lived_response_refs':[x['id'] for x in recent[-8:]],
            **({'reopened_from_lived_care_ref':reopened_from} if reopened_from else {}),
            'candidate':'SUSPEND_EXCLUSIVE_CALL_SHORTCUT',
            'not_an_inference_of_lack_of_love':True,
            'not_a_child_conscious_theory':True,
            'no_permanent_loss_of_prior_lived_support':True,
            'grade':GRADE})
    return candidates


def sourcefree_revision_proposal(candidates):
    """Conservative example of real actor-relative expectation revision."""
    if len(candidates)!=1:return []
    c=candidates[0]
    return [{'kind':'REVISE_CO_REGULATION_ORIENTATION',
             'orientation_ref':c['orientation_ref'],
             'latest_response_ref':c['recent_nonresponse_ref'],
             'interpretation_phase':'UNRESOLVED_AFTER_NONRESPONSE',
             'grade':GRADE}]


def admit_co_regulation_revision(actor,experience,event_ref,proposal):
    if actor.get('id')!=experience.get('actor'):
        raise ValueError('COREGULATION_REVISE_FOREIGN_ACTOR')
    ident=proposal.get('orientation_ref')
    current=[x for x in actor.get('co_regulation_orientations',[])
             if x.get('id')==ident and x.get('status')=='ACTIVE']
    if len(current)!=1:
        raise ValueError('COREGULATION_REVISE_UNKNOWN_ACTIVE_ORIENTATION')
    orientation=current[0]
    response=[x for x in orientation.get('response_history',[])
              if x.get('id')==proposal.get('latest_response_ref')
              and x.get('event_ref')==event_ref
              and x.get('analyst_qualified_experience_class')==
                 'UNFINISHED_ATTEMPT_WITH_RECEIVED_SIGN']
    if len(response)!=1:
        raise ValueError('COREGULATION_REVISE_NO_CURRENT_LIVED_RESPONSE')
    sign={c.get('id') for c in experience.get('perceived_cues',[])
          if type(c) is dict and type(c.get('id')) is str}
    if response[0]['received_sign_ref'] not in sign:
        raise ValueError('COREGULATION_REVISE_NO_CURRENT_PERCEPTION')
    previous,reopened_from=_revisable_response_course(actor,orientation)
    if (len({x['event_ref'] for x in previous})<2 or
            previous[-1]['id']!=response[0]['id']):
        raise ValueError('COREGULATION_REVISE_LACKS_DISTINCT_HISTORY')
    phase=proposal.get('interpretation_phase')
    if phase!='UNRESOLVED_AFTER_NONRESPONSE':
        raise ValueError('COREGULATION_REVISE_UNLICENSED_PHASE')
    old=orientation.get('interpretation_phase','PROVISIONAL')
    if old==phase:
        raise ValueError('COREGULATION_REVISE_DUPLICATE_PHASE')
    orientation.setdefault('interpretation_history',[]).append({
        'before':old,'after':phase,'changed_at_event':event_ref,
        'experience_ref':experience.get('ref'),
        'new_lived_response_ref':response[0]['id'],
        'qualified_nonresponse_sources':[qualified_unfinished_call(actor,orientation,x) for x in previous[-8:]],
        **({'reopened_from_lived_care_ref':reopened_from,
            'fresh_nonresponse_refs':[x['id'] for x in previous[-8:]]}
           if reopened_from else {}),
        'could_still_seek_other_help':'UNKNOWN',
        'caregiver_moral_truth':'NOT_INFERRED',
        'grade':GRADE})
    orientation['interpretation_phase']=phase
    return {'kind':'REVISE_CO_REGULATION_ORIENTATION',
            'orientation_ref':ident,'phase':phase,'grade':GRADE}


def exercised_coregulation_sources(owner, location, before_clock, episode_refs=None):
    """A fulfilled own particular call can become material of further formation.

    Distinguish independently selected signal, personally lived positive care,
    and historical formation. The read does not infer rejection from an
    unfinished call, identify the other's reasons, or grant new permission.
    Aggregate origin is only a historical condition, never the lived call.
    Runtime filters the original orientation through its independent world
    source reader; native formation must receive the fresh exact offer.
    """
    from .historical_symbolic_means import performed_episode
    def get(k, default=None):
        return owner.get(k,default) if isinstance(owner,dict) else getattr(owner,k,default)
    aid=get('id',get('actor'))
    orientations=[o for o in get('co_regulation_orientations',[]) if o.get('response_history')]
    if not orientations or type(before_clock) is not int or type(location) is not str:return []
    paths=get('evidence_paths',[]);episodes=get('lived_genesis_episodes',[]); cares=get('experienced_care_events',[])
    view={'id':aid,'evidence_paths':paths,'participation_history':get('participation_history',[])}
    def one(rows):return rows[0] if len(rows)==1 else None
    def path(event,experience,cue):
        return one([p for p in paths if p.get('event')==event and p.get('experience_ref')==experience
                    and cue in p.get('received_cue_refs',[])])
    def qualified_care(c,other):
        return (c.get('actor')==aid and c.get('giver_ref')==other and type(c.get('clock')) is int
                and c.get('id')==stable_id('personally_experienced_care',{'actor':aid,'event':c.get('event_ref'),'care_cue':c.get('received_cue_ref')})
                and any(type(v) in (int,float) and 0<v<=1 for v in c.get('actual_felt_body_change_model',{}).values())
                and path(c.get('event_ref'),c.get('experience_ref'),c.get('received_cue_ref')) is not None)
    out=[]
    for o in orientations:
        other=o.get('caregiver_ref');origin=o.get('origin_event_clock');refs=o.get('source_lived_care_event_refs',[])
        periods=o.get('source_care_period_refs',[])
        if (o.get('actor')!=aid or type(origin) is not int or not (refs or periods)
                or type(periods) is not list or type(refs) is not list
                or any(type(x) is not str for x in periods+refs) or len(set(periods))!=len(periods)
                or len(set(refs))!=len(refs) or o.get('scope_location') not in (None,location)
                or o.get('id')!=stable_id('acquired_coregulation',{'actor':aid,'partner':other,'event':o.get('origin_event'),
                    'periods':periods,'lived_events':refs,'cue':o.get('current_perceived_cue_ref')})
                or o.get('current_perceived_cue_ref')!='presence:'+str(other)+':'+str(origin)
                or path(o.get('origin_event'),o.get('experience_ref'),o.get('current_perceived_cue_ref')) is None):continue
        original=[c for c in cares if c.get('id') in refs and qualified_care(c,other) and c['clock']<origin]
        if len(original)!=len(refs) or {c['id'] for c in original}!=set(refs):continue
        aggregate=[]
        for ref in periods:
            source=one([q for q in get('undergone_care_periods',[]) if q.get('id')==ref
                        and q.get('actor')==aid and q.get('caregiver_ref')==other
                        and type(q.get('through_clock')) is int and q['through_clock']<=origin])
            if source is None:break
            aggregate.append(source)
        if len(aggregate)!=len(periods):continue
        for r in o.get('response_history',[]):
            clock=r.get('event_clock');ev=r.get('event_ref');ex=r.get('experience_ref');sign=r.get('received_sign_ref')
            if (r.get('actor')!=aid or r.get('orientation_ref')!=o['id'] or r.get('caregiver_ref')!=other
                    or r.get('actor_experienced_attempt_status')!='PERFORMED' or r.get('attempted_operation')!='SIGNAL'
                    or type(clock) is not int or not origin<clock<before_clock
                    or r.get('id')!=stable_id('lived_co_regulation_response',{'actor':aid,'orientation':o['id'],'event':ev,'sign':sign})):continue
            c=one([c for c in cares if c.get('event_ref')==ev and c.get('experience_ref')==ex and c.get('received_cue_ref')==sign
                   and c.get('clock')==clock and c.get('location')==location
                   and c.get('source_care_event_type')=='INDEPENDENT_CARE_RESPONSE_TO_SIGNAL' and qualified_care(c,other)])
            ep=one([e for e in episodes if e.get('actor')==aid and e.get('event_ref')==ev and e.get('experience_ref')==ex
                    and e.get('clock')==clock and e.get('location')==location and e.get('actor_felt_attempt')=='SIGNAL'
                    and e.get('selection_source')=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
                    and e.get('selected_addressed_party_ref')==other and not e.get('selected_possible_end_trial_ref')
                    and e.get('id')==stable_id('personally_lived_genesis_episode',{'actor':aid,'event':ev,'experience':ex})
                    and (episode_refs is None or e.get('id') in episode_refs)])
            pp=path(ev,ex,sign)
            if not c or not ep or not pp or not performed_episode(view,ep):continue
            # Bind the positive care difference to the independent actual
            # participation receipt rather than trusting a detached label.
            part=one([q for q in view['participation_history'] if q.get('actor')==aid and q.get('event_ref')==ev
                      and q.get('experience_ref')==ex and q.get('own_attempted_operation')=='SIGNAL'
                      and q.get('own_status')=='PERFORMED' and q.get('reciprocated_partner_actor_visible')==other
                      and q.get('experienced_clock')==clock and sign in q.get('received_cue_refs',[])])
            if not part or sign not in ep.get('received_sign_refs',[]):continue
            delta={q['feature']:round(q['after']-q['prior'],5) for q in part['bodily_differences_objective_analytic_not_actor_beliefs']
                   if q.get('feature') in ('comfort','nutrition')}
            if c.get('actual_felt_body_change_model')!=delta:continue
            option=stable_id('historically_addressed_signal',{'actor':aid,'clock':clock-1,'partner':other,'orientation':o['id']})
            if ep.get('selected_practical_option_ref')!=option or pp.get('practical_option_ref')!=option:continue
            b={'actor':aid,'orientation_ref':o['id'],'caregiver_ref':other,'event_ref':ev,'experience_ref':ex,
               'episode_ref':ep['id'],'response_ref':r['id'],'care_ref':c['id'],'location':location,'clock':clock,
               'as_of_clock':before_clock,'episode_digest':digest(ep),'participation_digest':digest(part),
               'original_care_digests':[digest(x) for x in original],'response_digest':digest(r),'care_digest':digest(c),
               **({'aggregate_origin_care_refs':periods,'aggregate_origin_care_digests':[digest(x) for x in aggregate]} if periods else {}),
               'not_knowledge_of_other_motive_or_future_response':True}
            out.append({'id':stable_id('exercised_coregulation_source',b),**b})
    return sorted(out,key=lambda x:(x['clock'],x['id']),reverse=True)


def joined_particular_affect_coregulation_sources(owner,rows):
    """A formed meaning of the actual fulfilled call may enter a new activity.

    Preserve the independent unjoined exercise source. Neither a related
    affect merely in inventory nor an affect formed at a different call is
    a witness of this particular conjunction. No new form is mandated.
    """
    from .expectation_afterlife import lived_affect_standing
    forms=owner.get('forms',{}) if isinstance(owner,dict) else owner.forms
    aid=owner['id'] if isinstance(owner,dict) else owner.actor
    out=[]
    def call(q):return {k:v for k,v in q.items() if k not in ('id','as_of_clock')}
    for row in rows:
        for fid,f in sorted(forms.items()):
            a=f.get('lived_affect') or {};b=a.get('basis') or {}
            if (f.get('id')!=fid or a.get('actor')!=aid or row.get('actor')!=aid
                    or b.get('source_kind')!='PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT'
                    or b.get('current_event_ref')!=row['event_ref']
                    or b.get('current_experience_ref')!=row['experience_ref']
                    or b.get('clock')!=row['clock'] or b['clock']>=row['as_of_clock']):
                continue
            source=(b.get('particular_call_relief_source') or {}).get('exercised_coregulation_source')
            if (not isinstance(source,dict) or call(source)!=call(row)
                    or not lived_affect_standing(owner,f)):continue
            basis={**{k:copy(v) for k,v in row.items() if k!='id'},
                   'base_exercised_coregulation_ref':row['id'],
                   'joined_particular_affect':{'form_ref':fid,'affect_digest':digest(a),
                       'origin_event_ref':row['event_ref'],'origin_experience_ref':row['experience_ref'],
                       'not_causal_determination_or_future_ability':True}}
            out.append({'id':stable_id('exercised_coregulation_particular_affect_source',basis),**basis})
    return out


def joined_particular_unfinished_affect_sources(owner,location,before_clock,episode_refs=None):
    """A constituted meaning of an unfinished own call, not completed care.

    No positive relief is attributed to the call. Its received unfinished
    sign and any aggregate ancestry remain indispensable; new receiving
    means must be independently exercised.
    """
    from .expectation_afterlife import lived_affect_standing
    def get(k,default=None):
        return owner.get(k,default) if isinstance(owner,dict) else getattr(owner,k,default)
    aid=get('id',get('actor'));out=[]
    if type(before_clock) is not int or type(location) is not str:return []
    for fid,f in sorted(get('forms',{}).items()):
        a=f.get('lived_affect') or {};b=a.get('basis') or {}
        if (f.get('id')!=fid or a.get('actor')!=aid or b.get('actor')!=aid
                or b.get('source_kind')!='PARTICULAR_CALL_NONRESPONSE_AFFECT'
                or b.get('location')!=location or type(b.get('clock')) is not int
                or b['clock']>=before_clock or not lived_affect_standing(owner,f)):continue
        source=b.get('particular_call_nonresponse_source',{})
        q=source.get('qualified_unfinished_call',{})
        if (q.get('event_ref')!=b['current_event_ref'] or q.get('clock')!=b['clock']
                or (episode_refs is not None and q.get('episode_ref') not in episode_refs)):continue
        orientations=[o for o in get('co_regulation_orientations',[]) if o.get('id')==source.get('orientation_ref')
                      and o.get('actor')==aid]
        if len(orientations)!=1:continue
        o=orientations[0];rr=[r for r in o.get('response_history',[]) if r.get('id')==source.get('response_ref')
                             and r.get('experience_ref')==b['current_experience_ref']]
        if len(rr)!=1 or qualified_unfinished_call(owner,o,rr[0])!=q:continue
        aggregate=source.get('original_aggregate_care_basis',[])
        if [r['period_ref'] for r in aggregate]!=o.get('source_care_period_refs',[]):continue
        basis={'actor':aid,'orientation_ref':o['id'],'caregiver_ref':o['caregiver_ref'],
               'event_ref':b['current_event_ref'],'experience_ref':b['current_experience_ref'],
               'episode_ref':q['episode_ref'],'response_ref':rr[0]['id'],'location':location,'clock':b['clock'],
               'as_of_clock':before_clock,'particular_unfinished_call':copy(q),
               **({'aggregate_origin_care_refs':[r['period_ref'] for r in aggregate],
                   'aggregate_origin_care_digests':[r['period_digest'] for r in aggregate]} if aggregate else {}),
               'joined_particular_affect':{'form_ref':fid,'affect_digest':digest(a),
                   'origin_event_ref':b['current_event_ref'],'origin_experience_ref':b['current_experience_ref'],
                   'not_causal_determination_or_future_ability':True},
               'not_knowledge_of_other_motive_or_future_response':True,
               'not_a_completed_care_response_or_received_relief':True}
        out.append({'id':stable_id('exercised_unfinished_call_particular_affect_source',basis),**basis})
    return sorted(out,key=lambda q:(q['clock'],q['id']),reverse=True)


def contrasted_particular_call_sources(owner,location,before_clock):
    """Two actually lived, differently settled solicitations, both affectively formed.

    No equivalence of subjective meanings to objective outcomes, no imposed
    attachment classification or reconciliation. A new act may draw upon both.
    Each component retains its exact episode, affect and material ancestry.
    """
    fulfilled=joined_particular_affect_coregulation_sources(owner,
        exercised_coregulation_sources(owner,location,before_clock))
    unfinished=joined_particular_unfinished_affect_sources(owner,location,before_clock)
    out=[]
    for a in fulfilled[:8]:
        for b in unfinished[:8]:
            if any(a.get(k)!=b.get(k) for k in ('actor','orientation_ref','caregiver_ref','location','as_of_clock',
                    'aggregate_origin_care_refs','aggregate_origin_care_digests')):continue
            if (a['event_ref']==b['event_ref'] or a['episode_ref']==b['episode_ref']
                    or a['clock']==b['clock']
                    or a['joined_particular_affect']['form_ref']==b['joined_particular_affect']['form_ref']):continue
            first,last=sorted((a,b),key=lambda q:q['clock'])
            basis={k:copy(last[k]) for k in ('actor','orientation_ref','caregiver_ref','location','as_of_clock',
                'clock','event_ref','experience_ref','episode_ref','response_ref')}
            for k in ('aggregate_origin_care_refs','aggregate_origin_care_digests'):
                if k in last:basis[k]=copy(last[k])
            basis.update(contrasted_particular_call_sources=[copy(first),copy(last)],
                not_causal_determination_or_reconciliation=True,
                not_knowledge_of_other_motive_or_future_response=True)
            out.append({'id':stable_id('contrasted_particular_call_affect_source',basis),**basis})
    return sorted(out,key=lambda q:(q['clock'],q['id']),reverse=True)


def compound_coregulation_dependencies(use):
    """Name all constituent call episodes and already constituted affects.

    This is only dependency accounting for a previously issued care-owner
    row. Admission and standing still rederive that entire row. A contrast
    is not one exercise, and its unfinished call is not performed relief.
    """
    if not isinstance(use,dict):return None
    parts=use.get('contrasted_particular_call_sources')
    if parts is not None:
        if (not isinstance(parts,list) or len(parts)!=2
                or any(not isinstance(p,dict) or 'contrasted_particular_call_sources' in p
                       or not isinstance(p.get('joined_particular_affect'),dict) for p in parts)
                or sum('particular_unfinished_call' in p for p in parts)!=1
                or any(any(p.get(k)!=use.get(k) for k in ('actor','orientation_ref','caregiver_ref','location','as_of_clock')) for p in parts)
                or parts[-1].get('episode_ref')!=use.get('episode_ref')
                or parts[-1].get('event_ref')!=use.get('event_ref')):return None
    else:parts=[use]
    episodes=[];forms=[]
    for p in parts:
        ep=p.get('episode_ref');j=p.get('joined_particular_affect')
        if not isinstance(ep,str) or not ep:return None
        episodes.append(ep)
        if j is not None:
            if (not isinstance(j,dict) or not isinstance(j.get('form_ref'),str) or not j['form_ref']
                    or j.get('origin_event_ref')!=p.get('event_ref')
                    or j.get('origin_experience_ref')!=p.get('experience_ref')):return None
            forms.append(j['form_ref'])
        elif 'particular_unfinished_call' in p:return None
    if len(set(episodes))!=len(episodes) or len(set(forms))!=len(forms):return None
    return episodes,forms


def exercised_coregulation_apprehension(owner,use):
    """Bounded, analyst-side semantic substance of already qualified calls.

    Retain the difference between unfinished and fulfilled rather than
    projecting a global attachment type. No objective/private caregiver
    state, future response prediction, or conscious explanation is supplied.
    """
    deps=compound_coregulation_dependencies(use)
    if deps is None:return None
    forms=owner.get('forms',{}) if isinstance(owner,dict) else owner.forms
    parts=use.get('contrasted_particular_call_sources',[use]);rows=[]
    for part in parts:
        row={'source_episode_ref':part['episode_ref'],'event_ref':part.get('event_ref'),
             'location':part.get('location'),'clock':part.get('clock'),
             'caregiver_ref':part.get('caregiver_ref'),
             'call_kind':'UNFINISHED_OWN_CALL' if 'particular_unfinished_call' in part else 'ACTUALLY_RECEIVED_RESPONSE'}
        join=part.get('joined_particular_affect')
        if join is not None:
            rec=(forms.get(join['form_ref']) or {}).get('lived_affect')
            if not isinstance(rec,dict) or digest(rec)!=join.get('affect_digest'):return None
            # These are constructed personal significances already retained
            # by the lived-affect owner, not a direct introspective report.
            row['constituted_affect']={'form_ref':join['form_ref'],
                'source_kind':rec.get('basis',{}).get('source_kind'),
                'affect_name':rec.get('affect_name'),'personal_sense':rec.get('personal_sense'),
                'course_orientation':rec.get('course_orientation')}
        rows.append(row)
    return {'source_kind':'CONTRASTED_PARTICULAR_CALLS' if len(parts)==2 else 'EXERCISED_PARTICULAR_CALL',
            'coregulation_exercise_ref':use['id'],'orientation_ref':use.get('orientation_ref'),
            'call_constituents':rows,'not_actor_self_account_or_other_motive':True}


def possible_exercised_coregulation_sources(actor, experience, event_ref):
    # Fresh independently selected performed receiving act, not passive care or
    # a same-event claim. The existing formation owner qualifies its means.
    sel=experience.get('own_practical_selection') or {}
    if (experience.get('actor')!=actor.get('id') or experience.get('status')!='PERFORMED'
            or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT' or sel.get('possible_end_trial')
            or experience.get('own_action') in (None,'SIGNAL','WAIT')):return []
    rows=exercised_coregulation_sources(actor,experience['location'],experience['clock'])
    unfinished=joined_particular_unfinished_affect_sources(actor,experience['location'],experience['clock'])
    if not rows and not unfinished:return []
    from .expectation_afterlife import _affect_receiving_episode
    if not _affect_receiving_episode(actor,event_ref,experience['ref']):return []
    # One most recent qualified exercise per particular orientation.
    out=[];seen=set()
    for row in rows:
        if row['orientation_ref'] in seen:continue
        seen.add(row['orientation_ref']);out.append(row)
        if len(out)==8:break
    # Keep the original per-orientation offer intact. An older actual
    # fulfilled call with a formed meaning may remain available alongside
    # the most recent unjoined call.
    return out+joined_particular_affect_coregulation_sources(actor,rows)[:8]+unfinished[:8]+contrasted_particular_call_sources(actor,experience['location'],experience['clock'])[:8]


def exercised_coregulation_uses_standing(owner, formation):
    claim=formation.get('exercised_coregulation_source_ref');use=formation.get('exercised_coregulation_use')
    if claim is None and use is None:return True
    if not isinstance(use,dict) or claim!=use.get('id'):return False
    prior={x.get('ref') for x in formation.get('prior_episodes',[])}
    if use.get('episode_ref') not in prior:return False
    from .expectation_afterlife import _affect_receiving_episode
    ep=_affect_receiving_episode(owner,formation.get('event'),formation.get('experience_ref'))
    if (not ep or ep.get('clock')!=use.get('as_of_clock') or ep.get('location')!=use.get('location')
            or ep.get('actor_felt_attempt') in (None,'SIGNAL','WAIT') or not formation.get('received_signs')
            or not {x['ref'] for x in formation['received_signs']}<=set(ep.get('received_sign_refs',[]))):return False
    if 'contrasted_particular_call_sources' in use:
        return any(use==q and {x['episode_ref'] for x in q['contrasted_particular_call_sources']}<=prior
            and {x['joined_particular_affect']['form_ref'] for x in q['contrasted_particular_call_sources']}<=set(formation.get('source_form_refs',[]))
            for q in contrasted_particular_call_sources(owner,use['location'],use['as_of_clock']))
    if 'particular_unfinished_call' in use:
        join=use.get('joined_particular_affect')
        return (isinstance(join,dict) and join.get('form_ref') in formation.get('source_form_refs',[])
                and use in joined_particular_unfinished_affect_sources(owner,use['location'],use['as_of_clock'],[use['episode_ref']]))
    rows=exercised_coregulation_sources(owner,use['location'],use['as_of_clock'],[use['episode_ref']])
    if 'joined_particular_affect' in use:
        join=use['joined_particular_affect']
        return (isinstance(join,dict) and join.get('form_ref') in formation.get('source_form_refs',[])
                and use in joined_particular_affect_coregulation_sources(owner,rows))
    return use in rows
