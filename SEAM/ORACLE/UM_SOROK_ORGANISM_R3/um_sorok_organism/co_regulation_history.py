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


def addressed_signal_alternatives(constitution,access,option):
    if option.get('action')!='SIGNAL':return []
    history=recruit_co_regulation(constitution,access)
    return [{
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


def _revisable_response_course(actor, orientation):
    """A renewed relation is historically open, not immune to later failure.

    Initial provisional paths retain their existing R14 warrant. For a reopened
    path, count only personally sensed, particular failed calls *after* the
    actual new care which reopened this same orientation. Old disappointment
    remains history, not a substitute for another lived contradiction. Neither
    a refusal nor a failed material contribution proves a private motive.
    """
    phase=orientation.get('interpretation_phase','PROVISIONAL')
    unfinished=[x for x in orientation.get('response_history',[])
                if x.get('analyst_qualified_experience_class')==
                'UNFINISHED_ATTEMPT_WITH_RECEIVED_SIGN']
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


def possible_exercised_coregulation_sources(actor, experience, event_ref):
    # Fresh independently selected performed receiving act, not passive care or
    # a same-event claim. The existing formation owner qualifies its means.
    sel=experience.get('own_practical_selection') or {}
    if (experience.get('actor')!=actor.get('id') or experience.get('status')!='PERFORMED'
            or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT' or sel.get('possible_end_trial')
            or experience.get('own_action') in (None,'SIGNAL','WAIT')):return []
    rows=exercised_coregulation_sources(actor,experience['location'],experience['clock'])
    if not rows:return []
    from .expectation_afterlife import _affect_receiving_episode
    if not _affect_receiving_episode(actor,event_ref,experience['ref']):return []
    # One most recent qualified exercise per particular orientation.
    out=[];seen=set()
    for row in rows:
        if row['orientation_ref'] in seen:continue
        seen.add(row['orientation_ref']);out.append(row)
        if len(out)==8:break
    return out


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
    return use in exercised_coregulation_sources(owner,use['location'],use['as_of_clock'],[use['episode_ref']])
