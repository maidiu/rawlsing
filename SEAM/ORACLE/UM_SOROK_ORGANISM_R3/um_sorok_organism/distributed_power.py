"""SORACLE R11 / Astra 2,7,8,9: distributed practical power has history.

The event owner keeps objective contributions and independent coactor decisions.
The actor keeps a narrower, source-qualified history of participating, sensing
support, being assisted and attempting an operation.  A previously participated
joint operation can make another CONDITIONAL attempt possible on a later
occasion. Neither the supporter's consent nor independent mastery is imported.

These are provisional read/programming relations, not identified psychological
learning laws or a canonical replacement for PFF / ADP / world authorities.
"""
from .types import copy, stable_id, GRADE

# Only existing world-defined cooperative operations can admit coactor
# invitations. The world authorizes each Other's contribution afresh.
COOPERATIVE_OPERATIONS = frozenset(
    ('SIGNAL','SING','PRACTICE','MAKE_SPACE','SHARE'))


def record_actor_participation(actor, experience, actual, event_ref,
                               *, body_before=None, body_after=None):
    """Record what this actor underwent, NOT what the world secretly knew.

    This routine is called only after an independently settled event and a
    qualified experience. It must not write any Other's self-understanding.
    """
    if type(actor) is not dict or type(experience) is not dict:
        raise ValueError('PARTICIPATION_REQUIRES_ACTOR_AND_EXPERIENCE')
    if actor.get('id') != experience.get('actor') or type(event_ref) is not str:
        raise ValueError('PARTICIPATION_ACTOR_OR_EVENT_MISMATCH')
    if not (experience.get('participated') or experience.get('perceived_cues')):
        return None
    own_action = experience.get('felt_enactment') or {}
    operation = own_action.get('attempted_operation')
    partner = experience.get('reciprocated_partner')
    if partner is not None and (type(partner) is not str or
                                not experience.get('perceived_cues') or not operation):
        # Objective co-presence never by itself proves experienced cooperation.
        partner = None
    signs=[c['id'] for c in experience.get('perceived_cues',[])
           if type(c) is dict and type(c.get('id')) is str]
    if not operation and not partner and not experience.get('felt_effect'):
        # Witnessing an arbitrary nearby event is not an acquired relation to
        # the act's production; experience remains retained elsewhere.
        return None
    status=experience.get('status','UNKNOWN')
    ref=stable_id('participation',{'actor':actor['id'],'event':event_ref,
        'experience':experience.get('ref'), 'operation':operation})
    if any(x.get('id')==ref for x in actor.get('participation_history',[])):
        return {'kind':'PREEXISTING_PARTICIPATION_HISTORY','ref':ref,
                'not_a_new_event':True,'grade':GRADE}
    bodily=[]
    for key in ('comfort','rest','arousal','nutrition','pain','motor'):
        if (type(body_before) is dict and type(body_after) is dict
                and type(body_before.get(key)) in (int,float)
                and type(body_after.get(key)) in (int,float)):
            bodily.append({'feature':key,'prior':body_before[key],
                           'after':body_after[key],
                           'source':'ACTUAL_ACTOR_BODY_DELTA',
                           'not_an_explanation_of_cause':True})
    record={
        'id':ref,'actor':actor['id'],'event_ref':event_ref,
        'experience_ref':experience.get('ref'),
        'experienced_clock':experience.get('clock'),
        'own_attempted_operation':operation,'own_status':status,
        'reciprocated_partner_actor_visible':partner,
        'received_cue_refs':sorted(set(signs)),
        'felt_effect_grade':experience.get('felt_effect'),
        'bodily_differences_objective_analytic_not_actor_beliefs':bodily,
        'joint_participation_perceived':bool(partner and operation),
        'assistance_attribution':
            ('POSSIBLE_CONTINGENCY_NOT_ESTABLISHED_INDEPENDENT_SKILL'
             if partner and operation else
             'NO_ASSISTANCE_INFERENCE'),
        'unassisted_competence':'UNDETERMINED',
        'counterpart_future_readiness':'UNDETERMINED_BY_ONE_ENCOUNTER',
        'other_private_motives':'NOT_OBSERVED',
        'source_grade':GRADE,
    }
    selection=experience.get('own_practical_selection') or {}
    request=selection.get('world_request') or {}
    if (selection.get('actor')==actor['id'] and request.get('operation')==operation
            and type(request.get('addressed_party_ref')) is str):
        # A personally undertaken directed operation, not the Other's
        # intention, actual availability, or an analyst's explanation.
        record['own_selected_addressed_party_ref']=request['addressed_party_ref']
    actor.setdefault('participation_history',[]).append(record)
    return {'kind':'RETAIN_EXPERIENCED_PARTICIPATION',
            'participation_ref':ref,
            'possible_assistance_source':partner,
            'no_skill_or_love_deduction':True,'grade':GRADE}


def _present_counterparts(access):
    return {c.get('source_actor') for c in access.cues
            if type(c) is dict and c.get('kind')=='coactor_present'
            and type(c.get('source_actor')) is str}


def accessible_human_counterparts(access):
    """The actual human presence channel, distinct from constituted actors."""
    return {c.get('visitor_ref') for c in access.cues
            if type(c) is dict and c.get('kind')=='visitor_vocal_partner'
            and type(c.get('visitor_ref')) is str}


def food_acceptance_alternative(access, invitation):
    """Extend an already qualified invitation, never imply fresh assent.

    Works for either a historically grounded invitation or a selected
    project course. The world still requalifies the authored event and stock.
    """
    if invitation.get('operation')!='SIGNAL':return None
    other=invitation['world_request']['addressed_party_ref']
    sign=current_addressed_food_offers(access).get(other)
    if sign is None:return None
    acceptance=copy(invitation)
    acceptance['human_food_offer_ref']=sign['visitor_event_ref']
    acceptance['option_id']=stable_id('accept_actual_food_offer',{
        'option':invitation['option_id'],'offer':acceptance['human_food_offer_ref']})
    acceptance['binding_status']='CURRENT_HELD_FOOD_OFFER_ACCEPTANCE'
    return acceptance


def current_addressed_food_offers(access):
    """Only currently accessible, particular offers from a visible human.

    This is a read of the existing sensory field, not world settlement.
    The world independently requalifies the committed authored event.
    """
    visitors=accessible_human_counterparts(access)
    offers={}
    for sign in access.cues:
        if (type(sign) is dict and sign.get('kind')=='visitor_food_offer'
                and sign.get('visitor_ref') in visitors
                and sign.get('visitor_food_addressed_to_recipient') is True
                and sign.get('clock')==access.world_clock
                and type(sign.get('visitor_event_ref')) is str):
            offers.setdefault(sign['visitor_ref'],[]).append(sign)
    return {other:rows[0] for other,rows in offers.items() if len(rows)==1}


def _historical_joint_sources(constitution, operation, participants):
    """Resolve admitted practice ancestry independently of the recent working tail.

    An admitted relation is not itself evidence of the Other's present assent.
    Rejoin its two exact actor-owned participation receipts; do not copy the
    whole life into the situated packet or promote an ungrounded stored label.
    """
    practices = [p for p in getattr(constitution, 'joint_practices', [])
                 if p.get('actor') == constitution.actor
                 and p.get('operation') == operation
                 and p.get('coactor_ref') in participants
                 and p.get('status') == 'ACQUIRED_CONDITIONAL_COORDINATION_NOT_DYAD_MASTERY'
                 and type(p.get('source_participation_refs')) is list
                 and len(p['source_participation_refs']) == 2
                 and all(type(ref) is str for ref in p['source_participation_refs'])]
    wanted = {ref for p in practices for ref in p['source_participation_refs']}
    if not wanted:
        return {}
    lookup = {}
    for row in getattr(constitution, 'participation_history', []):
        if row.get('id') in wanted:
            lookup.setdefault(row['id'], []).append(row)
    qualified = {}
    for p in practices:
        refs = p['source_participation_refs']
        if len(set(refs)) != 2 or any(len(lookup.get(r, [])) != 1 for r in refs):
            continue
        older, later = (lookup[r][0] for r in refs)
        partner = p['coactor_ref']
        if (any(r.get('actor') != constitution.actor or r.get('own_attempted_operation') != operation
                or type(r.get('event_ref')) is not str or type(r.get('experience_ref')) is not str
                or type(r.get('experienced_clock')) is not int for r in (older, later))
                or not older['experienced_clock'] < later['experienced_clock'] <= constitution.clock
                or older['event_ref'] == later['event_ref']
                or older.get('own_status') not in ('PARTIAL','BLOCKED')
                or older.get('joint_participation_perceived')
                or later.get('own_status') != 'PERFORMED'
                or not later.get('joint_participation_perceived')
                or later.get('reciprocated_partner_actor_visible') != partner
                or not later.get('received_cue_refs')
                or p.get('origin_event_refs') != [older['event_ref'],later['event_ref']]
                or p.get('origin_experience_refs') != [older['experience_ref'],later['experience_ref']]
                or p.get('id') != stable_id('historically_acquired_joint_practice', {
                    'actor':constitution.actor,'failed':older['id'],'joint':later['id'],
                    'partner':partner,'operation':operation})):
            continue
        qualified[partner] = (p, later)
    return qualified


def conditional_assistance_options(constitution, access, option):
    """Offer a real future invitation *only* through witnessed support history.

    If the counterpart is no longer present, the dependency persists as a
    historical possibility but cannot turn into a currently realizable
    coactor choice. A new invitation triggers the Other's own separate policy.
    """
    if constitution.actor != access.actor:
        raise ValueError('ASSISTANCE_ACTOR_MISMATCH')
    operation=option.get('action')
    if operation == 'REFUSE':
        return [{
            'option_id':stable_id('refuse_actual_food_offer',{
                'actor':constitution.actor,'clock':constitution.clock,
                'visitor':other,'offer':sign['visitor_event_ref']}),
            'actor':constitution.actor,'as_of_clock':constitution.clock,
            'operation':'REFUSE','project_id':None,
            'grounds_status':'CURRENT_PARTICULAR_FOOD_OFFER_REFUSAL',
            'human_food_offer_ref':sign['visitor_event_ref'],
            'world_request':{'operation':'REFUSE',
                'addressed_party_ref':other,'material_object_ref':None},
            'binding_status':'CURRENT_HELD_FOOD_OFFER_REFUSAL',
            'anticipated_difference':None,'beneficiary_as_apprehended':None,
            'source_grade':GRADE,'not_an_acquired_durable_motive':True,
            'not_future_refusal_or_general_attitude':True,
        } for other,sign in sorted(current_addressed_food_offers(access).items())]
    if operation not in COOPERATIVE_OPERATIONS:
        return []
    participants=_present_counterparts(access)
    visitors = accessible_human_counterparts(access) if operation in ('SING','SIGNAL') else set()
    participants |= visitors
    if not participants:
        return []
    history=getattr(constitution,'participation_history',[])
    grounded={}
    for row in history[-256:]:
        if (row.get('joint_participation_perceived')
                and row.get('own_attempted_operation')==operation
                and row.get('reciprocated_partner_actor_visible') in participants
                and row.get('event_ref')):
            key=row['reciprocated_partner_actor_visible']
            grounded.setdefault(key,[]).append(row)
    historical = _historical_joint_sources(constitution, operation, participants)
    for partner, (_, receipt) in historical.items():
        rows = grounded.setdefault(partner, [])
        if not any(r['event_ref'] == receipt['event_ref'] for r in rows):
            rows.append(receipt)
    offered=[]
    for counterpart,rows in sorted(grounded.items()):
        source_refs=sorted(set(r['event_ref'] for r in rows))
        qualified=historical[counterpart][0] if counterpart in historical else None
        offered.append({
            'option_id':stable_id('conditional_assistance_option',{
                'actor':constitution.actor,'clock':constitution.clock,
                'operation':operation,'other':counterpart,'sources':source_refs}),
            'actor':constitution.actor,'as_of_clock':constitution.clock,
            'operation':operation,'project_id':None,
            'grounds_status':(
                'HISTORICALLY_ACQUIRED_CONDITIONAL_JOINT_PRACTICE'
                if qualified else
                'ACTOR_PREVIOUSLY_EXPERIENCED_CONTINGENT_COACTIVITY'),
            'acquired_joint_practice_ref':qualified['id'] if qualified else None,
            'participation_source_event_refs':source_refs,
            'supporter_actor_ref':counterpart,
            'world_request':{'operation':operation,
                             'addressed_party_ref':counterpart,
                             'material_object_ref':None},
            'binding_status':'OTHER_PRESENT_BUT_INDEPENDENT_RESPONSE_REQUIRED',
            'anticipated_difference':None,
            'beneficiary_as_apprehended':None,
            'expected_assistance':'POSSIBLE_NOT_PROMISED',
            'unassisted_competence':'NOT_INFERRED_FROM_ASSISTED_HISTORY',
            'partner_consent':'MUST_BE_INDEPENDENTLY_AUTHORED',
            'other_motive':'UNKNOWN_NOT_ATTESTED',
            'source_grade':GRADE,
            'not_an_acquired_durable_motive':True,
            'not_an_observed_future':True,
        })
    # The first invitation need not have an already learned joint practice.
    # This bounded opportunity is separate from the historical alternative.
    for visitor in sorted(visitors - set(grounded)):
        offered.append({
            'option_id':stable_id('visitor_vocal_invitation',{
                'actor':constitution.actor,'clock':constitution.clock,
                'visitor':visitor,'operation':operation}),
            'actor':constitution.actor,'as_of_clock':constitution.clock,
            'operation':operation,'project_id':None,
            'grounds_status':('EXPLORATORY_VISITOR_VOCAL_INVITATION' if operation=='SING'
                              else 'EXPLORATORY_VISITOR_SUPPORT_SIGNAL'),
            'world_request':{'operation':operation,'addressed_party_ref':visitor,
                             'material_object_ref':None},
            'binding_status':'OTHER_PRESENT_BUT_INDEPENDENT_RESPONSE_REQUIRED',
            'anticipated_difference':None,'beneficiary_as_apprehended':None,
            'partner_consent':'MUST_BE_INDEPENDENTLY_AUTHORED',
            'source_grade':GRADE,'not_an_acquired_durable_motive':True,
            'not_an_observed_future':True})
    # An actual, currently accessible food offer qualifies a distinct
    # actor-selected acceptance alternative. A generic signal is not enough.
    if operation == 'SIGNAL':
        for row in list(offered):
            acceptance=food_acceptance_alternative(access,row)
            if acceptance is not None:offered.append(acceptance)
    return offered


def choose_uncompelled_assistance(options, body):
    """A bounded offline *possibility*, not an invariant infant response.

    A body currently experiencing discomfort might direct a previously used
    signal toward an actually present prior respondent. Neither the body nor
    repeated care entitles it to that person's next response. If multiple
    respondents are qualified, the heuristic abstains rather than inventing
    preference. No forced cooperation is issued.
    """
    if type(body) is not dict or type(body.get('comfort')) not in (int,float):
        return None
    if not 0 <= body['comfort'] <= 1 or body['comfort'] > .45:
        return None
    if any(o.get('project_courses') for o in options):
        return None
    choices=[a for o in options if o.get('action')=='SIGNAL'
             for a in o.get('practical_alternatives',[])
             if a.get('grounds_status') in (
                'ACTOR_PREVIOUSLY_EXPERIENCED_CONTINGENT_COACTIVITY',
                'HISTORICALLY_ACQUIRED_CONDITIONAL_JOINT_PRACTICE')]
    if len(choices)==1:
        option=choices[0]
    else:
        # Multiple past respondents do not authorize an arbitrary preferred
        # caregiver. One actor-acquired, source-qualified *different* joint
        # practice may now differentiate the prospective invitation.
        practiced=[x for x in choices if x.get('grounds_status')==(
            'HISTORICALLY_ACQUIRED_CONDITIONAL_JOINT_PRACTICE')]
        if len(practiced)!=1:return None
        option=practiced[0]
    return {
        'action':'SIGNAL','project_id':None,
        'practical_option_id':option['option_id'],
        'purpose_selection_grade':
          'SOURCEFREE_NEED_CONDITIONED_CONTINGENT_INVITATION_NOT_MOTIVE',
        'semantic_grade':'SOURCEFREE_SITUATED_SUPPORT_PROPOSAL',
    }
