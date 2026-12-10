"""SORACLE R11: institutional reproduction, collective action, material care.

An actual public procedure can change a material rule when *independent*
people each contribute. No group mind, forged coactivity or psychic state
has authority over world settlement. Care is recorded as costly reproduction
without imputing unobserved wages, morality, or gendered duty.
Sourcefree fixture, not a universal historical institutional model.
"""
import math
from .types import stable_id, GRADE
from .organism import ACTIONS, eligible

PETITION_OPERATION='SIGN_HALL_PETITION'


# H08: an opt-in recurring collective institution. Its public interval is
# reproduced by actual new contributions, not by copying the first petition.
# The old perpetual petition and direct board actions remain lawful when this
# explicitly authored finite procedure is absent.
def finite_hall_procedure(world):
    board=world.get('institutions',{}).get('hall_board',{})
    c=board.get('petition_procedure',{})
    if type(c) is not dict or 'public_window_ticks' not in c:
        if any(type(p) is dict and p.get('kind')=='ACTUAL_FINITE_HALL_OPENING' for p in board.get('rule_history',[])) or any(type(r) is dict and 'round' in r for r in board.get('hall_petition_signatures',[])):
            raise ValueError('FINITE_HALL_CHARTER_SUCCESSION_UNQUALIFIED')
        return None
    if (type(c.get('public_window_ticks')) is not int or not 1<=c['public_window_ticks']<=3650
            or type(c.get('quorum')) is not int or not 2<=c['quorum']<=64
            or c.get('enabled') is not True or type(c.get('id')) is not str or not c['id']
            or type(c.get('source_ref')) is not str or not c['source_ref']
            or type(c.get('posted_at')) is not list or not c['posted_at']
            or any(type(x) is not str or x not in world['sites'] for x in c['posted_at'])):
        raise ValueError('FINITE_HALL_UNQUALIFIED_PROCEDURE')
    return c


def _finite_signature_id(world,c,row):
    return stable_id('finite_hall_signature',{'world':world['id'],'procedure':c,
        'actor':row['actor'],'participant_kind':row['participant_kind'],'clock':row['clock'],'round':row['round'],'site':row['location']})


def _finite_policy(world,c,rows):
    at=rows[-1]['clock']+1
    basis={'kind':'ACTUAL_FINITE_HALL_OPENING','site':'hall','feature':'access',
        'effective_from':at,'effective_until':at+c['public_window_ticks']-1,
        'prior':'controlled','after':'public','round':rows[0]['round'],
        'procedure_basis':c,'signature_refs':[x['id'] for x in rows],
        'objective_signer_refs':sorted(x['actor'] for x in rows),
        'applies_to_absent_actors':True,'no_group_mind':True,'grade':GRADE}
    from .types import copy
    return {'id':stable_id('finite_hall_policy',{'world':world['id'],**basis}),**copy(basis)}


def finite_hall_state(world):
    """Replay the institution's actual signed rounds, independently of cached access.

    Every finite signature requires a unique performed occurrence; every opening
    requires the exact complete quorum. Projecting the clock does not issue acts.
    A charter replacement is not silently interpreted as continued authority.
    """
    c=finite_hall_procedure(world)
    if c is None:return None
    board=world['institutions']['hall_board']; rows=board.get('hall_petition_signatures',[])
    policies=board.get('rule_history',[])
    if type(rows) is not list or type(policies) is not list:raise ValueError('FINITE_HALL_INVALID_HISTORY')
    openings=[p for p in policies if type(p) is dict and p.get('kind')=='ACTUAL_FINITE_HALL_OPENING']
    # This is an opt-in sourcefree initialization, not migration of old petitions.
    if len(openings)!=len(policies):raise ValueError('FINITE_HALL_UNQUALIFIED_PRIOR_POLICY')
    pending=[];expected=[];last=-1
    # A long actual life can have many unrelated public occurrences. Index
    # the exact petition readset once rather than rescan it for each signature.
    event_index={}
    for event in world.get('public_history',[]):
        if event.get('action')==PETITION_OPERATION and event.get('status')=='PERFORMED':
            ref=event.get('hall_petition_signature_ref')
            if type(ref) is str:event_index.setdefault(ref,[]).append(event)
    for event in world.get('neighbor_user_events',[]):
        if event.get('operation')==PETITION_OPERATION and event.get('status')=='PERFORMED':
            ref=event.get('hall_petition_signature_ref')
            if type(ref) is str:event_index.setdefault(ref,[]).append(event)
    for row in rows:
        if (type(row) is not dict or type(row.get('clock')) is not int or not last<row['clock']<world['clock']
                or type(row.get('actor')) is not str or not row['actor']
                or row.get('participant_kind') not in ('ACTOR','HUMAN_AUTHORED_NEIGHBOR')
                or row.get('location') not in c['posted_at'] or row.get('round')!=len(expected)
                or row.get('procedure_ref')!=c['id'] or row.get('id')!=_finite_signature_id(world,c,row)
                or row['actor'] in {x['actor'] for x in pending}
                or (expected and row['clock']<=expected[-1]['effective_until'])):
            raise ValueError('FINITE_HALL_INVALID_SIGNATURE')
        events=event_index.get(row['id'],[])
        human=row['participant_kind']=='HUMAN_AUTHORED_NEIGHBOR'
        if (len(events)!=1 or events[0].get('clock')!=row['clock']+1
                or (events[0].get('user') if human else events[0].get('actor'))!=row['actor']
                or (human and (events[0].get('destination')!=row['location'] or not events[0].get('event_ref')))):raise ValueError('FINITE_HALL_NO_EXACT_SIGNATURE_OCCURRENCE')
        last=row['clock'];pending.append(row)
        if len(pending)==c['quorum']:
            policy=_finite_policy(world,c,pending)
            if events[0].get('institutional_policy_ref')!=policy['id']:
                raise ValueError('FINITE_HALL_NO_EXACT_POLICY_OCCURRENCE')
            expected.append(policy);pending=[]
    if openings!=expected:raise ValueError('FINITE_HALL_POLICY_HISTORY_MISMATCH')
    active=expected[-1] if expected and world['clock']<=expected[-1]['effective_until'] else None
    return {'round':len(expected),'pending':pending,'active':active,'openings':expected}


def settle_finite_hall_window(world):
    """Update existing access carrier at the actual committed clock.

    Expiration does not eject anyone, erase custody, or manufacture experience.
    The immutable opening interval itself warrants the later loss of access.

    This legacy name is the existing common institutional clock-boundary
    hook used by actor, human, external-sign and aggregate world writers.
    Settle independently contracted supplies here as well, so none of those
    writers can skip a due objective material settlement. No new clock.
    """
    from .material_afterlife import settle_boundary as settle_product_afterlife
    settle_product_afterlife(world)
    from .ordinary_occasions import settle_boundary as settle_occasion_boundary
    settle_occasion_boundary(world)
    from .institutional_lifecycle import settle_boundary
    settle_boundary(world)
    from .material_provisioning import settle_institutional_supply
    settle_institutional_supply(world)
    from .household_reproduction import settle_household_boundary
    settle_household_boundary(world)
    from .residential_tenure import settle_residential_boundary
    settle_residential_boundary(world)
    state=finite_hall_state(world)
    if state is None:return None
    world['sites']['hall']['access']='public' if state['active'] else 'controlled'
    return state


def _contribute_finite_hall(world,actor,location,c,state,participant_kind):
    if state['active'] or actor in {x['actor'] for x in state['pending']} or location not in c['posted_at']:
        return {'status':'BLOCKED','outcome':'NO_VALID_PETITION_OPPORTUNITY','institutional_rule_change':False}
    if participant_kind not in ('ACTOR','HUMAN_AUTHORED_NEIGHBOR'):raise ValueError('FINITE_HALL_PARTICIPANT_KIND')
    row={'actor':actor,'participant_kind':participant_kind,'clock':world['clock'],'round':state['round'],'location':location,
        'procedure_ref':c['id'],'contribution':'ACTUALLY_PERFORMED',
        'bodily_cost':ACTIONS[PETITION_OPERATION]['cost'],'not_a_claim_of_shared_motive':True,'grade':GRADE}
    row['id']=_finite_signature_id(world,c,row)
    board=world['institutions']['hall_board'];board['hall_petition_signatures'].append(row)
    pending=state['pending']+[row]; opened=len(pending)==c['quorum'];policy=None
    if opened:
        policy=_finite_policy(world,c,pending);board['rule_history'].append(policy)
        world['sites']['hall']['access']='public'
    return {'status':'PERFORMED','outcome':'HALL_OPENED_BY_ACTUAL_COLLECTIVE_CONTRIBUTIONS' if opened else 'HALL_PETITION_PENDING',
        'institutional_rule_change':opened,'policy_receipt':policy['id'] if policy else None,
        'signature_ref':row['id'],'contributors_count':len(pending),'quorum':c['quorum']}


def hall_petition_available(world, actor_id, location):
    board=world.get('institutions',{}).get('hall_board',{})
    procedure=board.get('petition_procedure',{})
    if not isinstance(procedure,dict) or not procedure.get('enabled'):
        return False
    if finite_hall_procedure(world) is not None:
        state=finite_hall_state(world)
        return not state['active'] and location in procedure['posted_at'] and actor_id not in {r['actor'] for r in state['pending']}
    if world.get('sites',{}).get('hall',{}).get('access')=='public':
        return False
    if location not in procedure.get('posted_at',[]):
        return False
    signers={r['actor'] for r in board.get('hall_petition_signatures',[])
             if isinstance(r,dict) and type(r.get('actor')) is str}
    return actor_id not in signers


def contribute_to_hall_petition(world,actor_id,location,*,participant_kind='ACTOR'):
    """Conserve the actual signatures and date the collective effect."""
    finite=finite_hall_procedure(world)
    if finite is not None:
        return _contribute_finite_hall(world,actor_id,location,finite,finite_hall_state(world),participant_kind)
    if not hall_petition_available(world,actor_id,location):
        return {'status':'BLOCKED','outcome':'NO_VALID_PETITION_OPPORTUNITY',
                'institutional_rule_change':False}
    board=world['institutions']['hall_board']
    procedure=board['petition_procedure']
    quorum=procedure.get('quorum')
    if type(quorum) is not int or not 2<=quorum<=64:
        raise ValueError('INSTITUTION_UNQUALIFIED_QUORUM')
    ref=stable_id('petition_signature',{'actor':actor_id,
        'clock':world['clock'],
        'ordinal':len(board.get('hall_petition_signatures',[]))})
    signature={'id':ref,'actor':actor_id,'clock':world['clock'],
        'procedure_ref':procedure.get('id','HALL_PUBLIC_PETITION_R1'),
        'contribution':'ACTUALLY_PERFORMED',
        'location':location,'not_a_claim_of_shared_motive':True,
        'bodily_cost':ACTIONS[PETITION_OPERATION]['cost'],'grade':GRADE}
    board.setdefault('hall_petition_signatures',[]).append(signature)
    people={r['actor'] for r in board['hall_petition_signatures']}
    if len(people)<quorum:
        return {'status':'PERFORMED','outcome':'HALL_PETITION_PENDING',
                'institutional_rule_change':False,
                'contributors_count':len(people),'quorum':quorum}
    old=world['sites']['hall']['access']
    world['sites']['hall']['access']='public'
    policy={'id':stable_id('hall_policy',{'clock':world['clock']+1,
             'signatures':[r['id'] for r in board['hall_petition_signatures']]}),
        'effective_from':world['clock']+1,'site':'hall',
        'feature':'access','prior':old,'after':'public',
        'objective_signer_refs':sorted(people),'source_quorum':quorum,
        'rule_source':'HISTORICALLY_HYPOTHESIZED_LOCAL_PETITION_PROCEDURE',
        'applies_to_absent_actors':True,'no_group_mind':True,
        'no_proof_of_identical_beliefs':True,'grade':GRADE}
    board.setdefault('rule_history',[]).append(policy)
    return {'status':'PERFORMED',
            'outcome':'HALL_OPENED_BY_ACTUAL_COLLECTIVE_CONTRIBUTIONS',
            'institutional_rule_change':True,
            'policy_receipt':policy['id'],
            'contributors_count':len(people),'quorum':quorum}


def retain_material_care(world,giver,recipient,*,clock,location,effect):
    """The giver's labor is not erased by the recipient's bodily benefit."""
    if (type(giver) is not str or type(recipient) is not str
            or giver==recipient or effect!='RECEIVED_CARE'):
        raise ValueError('REPRODUCTION_UNQUALIFIED_CARE')
    record={'id':stable_id('care_work',{'giver':giver,
           'recipient':recipient,'clock':clock,'location':location}),
        'giver':giver,'recipient':recipient,'site':location,
        'clock':clock,'work_kind':'DIRECT_MATERIAL_CARE',
        'giver_bodily_effort':ACTIONS['CARE']['cost'],
        'recipient_benefit':'ACTUAL_BODY_MODIFICATION_IN_WORLD_RESOLVER',
        'lost_wage':'UNKNOWN_NOT_ASSUMED',
        'alternative_caregiver':'UNKNOWN_NOT_INFERRED',
        'uncovered_other_work':'NOT_OBSERVED',
        'care_duty_not_inferred_from_gender':True,
        'love_and_gratitude_not_inferred':True,
        'grade':GRADE}
    world.setdefault('social_reproductive_labor',[]).append(record)
    return record


def settle_actual_care(world, actors, giver, recipient, location, *, contingent=False):
    """One independently settled embodied contribution, direct or responsive.

    Caller must supply a qualified actor attempt; this owner rechecks the
    actual location, body and material/institutional conjunction. The runtime
    charges ACTIONS['CARE'] exactly once from the returned PERFORMED row.
    Neither this settlement nor its ledger record establishes gratitude,
    shared purpose, subsequent consent or any recipient's interpretation.
    """
    from .material_conjunction import evaluate_material_conjunction
    if (giver not in actors or recipient not in actors or giver==recipient
            or location not in world.get('sites',{})
            or any(world['positions'].get(a)!=location for a in (giver,recipient))):
        return {'status':'PARTIAL','outcome':'CARE_TARGET_ABSENT','care_ref':None}
    from .dependent_care import managed_care_permission
    permitted,grant=managed_care_permission(world,giver,recipient,location)
    if not permitted:return {'status':'BLOCKED','outcome':'MANAGED_DEPENDENT_CARE_NOT_AUTHORIZED','care_ref':None}
    ok,reason=eligible(actors[giver]['body'],'CARE')
    if not ok:
        return {'status':'BLOCKED','outcome':'CARE_BODY_'+reason,'care_ref':None}
    b=actors[recipient]['body']
    eligible(b,'WAIT')
    gate=evaluate_material_conjunction(world,giver,location,'CARE',recipient_ref=recipient)
    if gate['decision'] in ('BLOCKED','UNRESOLVED'):
        return {'status':'BLOCKED','outcome':'CARE_GATE_NOT_ALLOWED','care_ref':None}
    before=b['comfort'];arousal=b['arousal']
    b['comfort']=round(min(1.,before+(.12 if contingent else .18)),5)
    if contingent:b['arousal']=round(max(0.,arousal-.12),5)
    clock=world['clock']+1
    row=retain_material_care(world,giver,recipient,clock=clock,
                            location=location,effect='RECEIVED_CARE')
    row.update(settlement_kind='CONTINGENT_RESPONSE' if contingent else 'DIRECT_CARE',
               recipient_comfort_before=before,recipient_comfort_after=b['comfort'],
               recipient_arousal_before=arousal,recipient_arousal_after=b['arousal'],
               giver_rest_before_body_settlement=actors[giver]['body']['rest'],
               body_cost_settlement='EXISTING_RUNTIME_PERFORMED_ROW',
               objective_rule_readset=gate['readset'])
    if grant:
        row['managed_dependent_care_grant_ref']=grant
        from .care_compensation import settle_direct
        settle_direct(world,row,grant)
    # Exact giver/recipient pair, one actual settlement, not an inferred debt
    # borne by the family as a whole. Late care remains care.
    for due in world.get('scheduled_obligations',[]):
        if (due.get('status')=='PENDING'
                and due.get('responsible_actor')==giver
                and due.get('recipient')==recipient
                and due.get('kind')=='ACTOR_PROMISED_FUTURE_CARE'):
            due.update(status='FULFILLED_BY_ACTUAL_CARE',fulfilled_at_clock=clock,
                       fulfillment_care_labor_ref=row['id'])
    return {'status':'PERFORMED','outcome':'CARE_GIVEN','care_ref':row['id'],
            'comfort_before':before,'comfort_after':b['comfort']}


def current_institutional_opportunities(world,actor_id,location):
    if not hall_petition_available(world,actor_id,location):
        return []
    return [{'operation':PETITION_OPERATION,'institution':'hall_board',
        'affected_site':'hall','rule':'PUBLIC_QUORUM_PETITION',
        'other_people_must_contribute_independently':True,
        'sourcefree_only':True,'grade':GRADE}]


# H05: the existing hall board may recognize a particular independently
# performed cultural contribution as a finite practical opening. This is an
# opt-in fictional institutional procedure, not a new actor power or universal
# entitlement. Store the actual change in the existing positioned record owner.
PRACTICE_OPENING_KIND='ACTUAL_HALL_PRACTICE_OPENING'
PRACTICE_OPENING_FIELD='hall_practice_opening'


def _practice_charter(world):
    board=world.get('institutions',{}).get('hall_board',{})
    c=board.get('practice_opening_procedure')
    # Capacity is an explicit particular charter, not a universal limit on
    # cultural participation. A history of capacity-bound openings cannot be
    # silently reinterpreted under a different or unbounded charter.
    bound=[r for r in world.get('positioned_material_records',[])
           if type(r) is dict and r.get('kind')==PRACTICE_OPENING_KIND
           and 'capacity_policy' in r]
    if bound and (type(c) is not dict or any(r['capacity_policy']!=c for r in bound)):
        raise ValueError('PRACTICE_OPENING_CAPACITY_CHARTER_MISMATCH')
    if c is None:return None
    required={'id','source_ref','duration_ticks'}
    optional={'material_minimum_condition','concurrent_places','reassign_station_within_place','collective_capacity','exclusive_material_stations'}
    if (type(c) is not dict or not required<=set(c) or set(c)-required-optional
            or ('concurrent_places' in c and
                (type(c['concurrent_places']) is not int or not 1<=c['concurrent_places']<=64))
            or ('reassign_station_within_place' in c and
                (c['reassign_station_within_place'] is not True or
                 not {'material_minimum_condition','concurrent_places'}<=set(c)))
            or ('material_minimum_condition' in c and
                (type(c['material_minimum_condition']) not in (int,float) or
                 not math.isfinite(c['material_minimum_condition']) or
                 not 0<c['material_minimum_condition']<=1))
            or any(type(c[k]) is not str or not c[k].strip() for k in ('id','source_ref'))
            or type(c['duration_ticks']) is not int or not 1<=c['duration_ticks']<=3650
            or board.get('controls')!='hall'):
        raise ValueError('PRACTICE_OPENING_UNQUALIFIED_CHARTER')
    if 'collective_capacity' in c:
        expansion=c['collective_capacity']
        petition=finite_hall_procedure(world)
        if (type(expansion) is not dict or set(expansion)!={'procedure_ref','extra_places'}
                or 'concurrent_places' not in c or petition is None
                or expansion['procedure_ref']!=petition['id']
                or type(expansion['extra_places']) is not int
                or not 1<=expansion['extra_places']<=64-c['concurrent_places']):
            raise ValueError('PRACTICE_OPENING_UNQUALIFIED_COLLECTIVE_CAPACITY')
    if 'exclusive_material_stations' in c and (c['exclusive_material_stations'] is not True or
            not {'material_minimum_condition','concurrent_places','collective_capacity'}<=set(c)):
        raise ValueError('PRACTICE_OPENING_UNQUALIFIED_EXCLUSIVE_STATIONS')
    members=board.get('members')
    if type(members) is not list or any(type(x) is not str or not x for x in members):
        raise ValueError('PRACTICE_OPENING_INVALID_MEMBER_ROSTER')
    return c


def _station_basis(world,learner,ref,before_clock,inspection_clock=None):
    """An actually produced institution-owned artifact, not a nominated ID.

    Only the actual learner's own earlier inspection qualifies this particular
    procedure. A different person's inspection or mere presence is insufficient.
    The record does not establish comprehension or a new motive.
    """
    if type(ref) is not str or not ref:return None
    obj=world.get('material_objects',{}).get(ref)
    if (type(obj) is not dict or obj.get('id')!=ref or
            obj.get('kind')!='WORKED_MATERIAL_ARTIFACT' or
            obj.get('owner')!='hall_board' or obj.get('material_source_location')!='hall'):
        return None
    maker=obj.get('maker');clock=obj.get('created_clock')
    if type(maker) is not str or type(clock) is not int or clock>=before_clock:return None
    production=[x for x in world.get('material_claims',[]) if
        x.get('kind')=='OBJECT_PRODUCED' and x.get('object_ref')==ref and
        x.get('worker')==maker and x.get('actual_owner')=='hall_board' and
        x.get('clock')==clock and x.get('material_used')==2]
    occurrence=[x for x in world.get('public_history',[]) if
        x.get('clock')==clock and x.get('actor')==maker and
        x.get('action')=='MAKE_OBJECT' and x.get('status')=='PERFORMED' and
        x.get('worked_material_object_ref')==ref]
    if len(production)!=1 or len(occurrence)!=1:return None
    inspections=[x for x in world.get('public_history',[]) if
        type(x.get('clock')) is int and clock<x['clock']<before_clock and
        x.get('actor')==learner and x.get('action')=='INSPECT' and
        x.get('status')=='PERFORMED' and x.get('inspected_material_object_ref')==ref and
        (inspection_clock is None or x['clock']==inspection_clock)]
    if not inspections:return None
    at=max(x['clock'] for x in inspections)
    if sum(x['clock']==at for x in inspections)!=1:return None
    signs=[x for x in world.get('cues',[]) if x.get('clock')==at
           and x.get('kind')=='performed_inspect' and x.get('source_actor')==learner
           and x.get('private_to')==learner and x.get('material_object_ref')==ref
           and x.get('location')=='hall' and type(x.get('id')) is str]
    if len(signs)!=1:return None
    return {'station_object_ref':ref,'station_creation_clock':clock,
            'station_inspection_clock':at,'station_inspection_cue_ref':signs[0]['id']}


def _opening_identity(world,c,actor,support,start,station,*,replaces=None,end=None,collective=None):
    basis={'world':world['id'],'procedure':c['id'],'source':c['source_ref'],
        'learner':actor,'supporter':support,'clock':start,**station}
    if 'concurrent_places' in c:basis['capacity_policy']=c
    if replaces is not None:basis.update(replaces_opening_ref=replaces,effective_until=end)
    if collective is not None:basis.update(collective_policy_ref=collective,effective_until=end)
    return stable_id('actual_hall_practice_opening',basis)


def practice_opening_station_conditions(world,actor,clause):
    """Existing temporal gate reads the same bound artifact wear predicate."""
    c=_practice_charter(world)
    if not c or c['id']!=clause['procedure_ref'] or 'material_minimum_condition' not in c:return []
    return [{'kind':'MATERIAL_OBJECT_CONDITION','object_ref':r['station_object_ref'],
             'minimum_condition':c['material_minimum_condition']}
            for r in world.get('positioned_material_records',[])
            if r.get('kind')==PRACTICE_OPENING_KIND and r.get('actor')==actor
            and r.get('value')==c['id'] and r.get('procedure_source_ref')==c['source_ref']
            and type(r.get('station_object_ref')) is str]


def _practice_opening_operative_ends(rows,c):
    """Retain the original grant and tenure; a qualified successor changes
    only the operative station within that tenure, never the number of places.
    Every predecessor is unique and earlier; no fork or cross-learner transfer.
    """
    by_ref={r['id']:r for r in rows}
    ends={r['id']:r['effective_until'] for r in rows}
    replaced=set()
    for row in rows:
        if 'replaces_opening_ref' not in row:continue
        ref=row['replaces_opening_ref']
        old=by_ref.get(ref) if type(ref) is str else None
        if (not c.get('reassign_station_within_place') or old is None or ref in replaced
                or old['actor']!=row['actor']
                or not old['effective_from']<row['effective_from']<=old['effective_until']
                or old['effective_until']!=row['effective_until']
                or old.get('collective_policy_ref')!=row.get('collective_policy_ref')
                or old['station_object_ref']==row['station_object_ref']):
            raise ValueError('PRACTICE_OPENING_INVALID_STATION_SUCCESSION')
        replaced.add(ref)
        ends[ref]=row['effective_from']-1
    return ends


def _active_practice_rows(rows,c,clock):
    ends=_practice_opening_operative_ends(rows,c)
    return [r for r in rows if r['effective_from']<=clock<=ends[r['id']]]


def _qualified_practice_opening_rows(world,c,actor=None):
    # A capacity-bound position is relational: the actual independent
    # openings of the other learners are constitutive of one's own access.
    limited='concurrent_places' in c
    rows=[r for r in world.get('positioned_material_records',[])
          if type(r) is dict and r.get('kind')==PRACTICE_OPENING_KIND
          and (limited or r.get('actor')==actor)
          and (limited or (r.get('field')==PRACTICE_OPENING_FIELD
               and r.get('value')==c['id'] and r.get('procedure_source_ref')==c['source_ref']))]
    # Reuse the existing independently settled finite petition history. A
    # public opening is not itself a personal practice grant. Only an explicit
    # charter may make a bounded surplus of places available during that round.
    policies={p['id']:p for p in finite_hall_state(world)['openings']} if 'collective_capacity' in c else {}
    for r in rows:
        learner=r.get('actor')
        if limited and (type(learner) is not str or not learner
                or r.get('field')!=PRACTICE_OPENING_FIELD or r.get('value')!=c['id']
                or r.get('procedure_source_ref')!=c['source_ref'] or r.get('capacity_policy')!=c):
            raise ValueError('PRACTICE_OPENING_CAPACITY_UNQUALIFIED_RECORD')
        start=r.get('effective_from');end=r.get('effective_until');support=r.get('support_actor')
        station={}
        if 'material_minimum_condition' in c:
            station=_station_basis(world,learner,r.get('station_object_ref'),start,
                                   r.get('station_inspection_clock')) if type(start) is int else None
            if not station or any(r.get(k)!=v for k,v in station.items()):
                raise ValueError('PRACTICE_OPENING_NO_EXACT_STATION_BASIS')
        elif any(k.startswith('station_') for k in r):
            raise ValueError('PRACTICE_OPENING_UNEXPECTED_STATION')
        replaces=r.get('replaces_opening_ref')
        if ('replaces_opening_ref' in r and (not c.get('reassign_station_within_place') or
                type(replaces) is not str or not replaces)):
            raise ValueError('PRACTICE_OPENING_INVALID_STATION_SUCCESSION')
        collective=r.get('collective_policy_ref')
        policy=policies.get(collective) if type(collective) is str else None
        if 'collective_policy_ref' in r and (policy is None or type(start) is not int
                or type(end) is not int or not policy['effective_from']<=start<=end<=policy['effective_until']):
            raise ValueError('PRACTICE_OPENING_INVALID_COLLECTIVE_BASIS')
        expected_end=(min(start+c['duration_ticks']-1,policy['effective_until']) if policy
                      else start+c['duration_ticks']-1) if type(start) is int else None
        if (type(start) is not int or type(end) is not int or start<1 or end<start
                or (replaces is None and end!=expected_end)
                or type(support) is not str or support==learner
                or r.get('source_ref')!=r.get('id')
                or r.get('id')!=_opening_identity(world,c,learner,support,start,station,replaces=replaces,end=end,collective=collective)):
            raise ValueError('PRACTICE_OPENING_INVALID_ACTUAL_RECORD')
        # The position record must retain the actual relation and event that
        # produced it. An ordinary authored RECORDED_POSITION is not this
        # authority; a fabricated stable id alone is not sufficient.
        field=world.get('relations',{}).get('rel:'+':'.join(sorted((learner,support))),{})
        joint=[j for j in field.get('history',[]) if j.get('clock')==start-1
               and j.get('activity')=='SING'
               and j.get('contributions')==[{'actor':learner,'act':'SING'},{'actor':support,'act':'MAKE_SPACE'}]
               and {'kind':'INSTITUTIONAL_PRACTICE_OPENING','position_record_ref':r['id']} in j.get('material_effects',[])]
        events=[e for e in world.get('public_history',[]) if e.get('clock')==start
                and e.get('actor')==learner and e.get('action')=='SING' and e.get('coactor')==support
                and e.get('coactor_action')=='MAKE_SPACE' and e.get('status')=='PERFORMED'
                and e.get('outcome')=='JOINT_ACTIVITY_PERFORMED'
                and (not station or e.get('object_ref')==station['station_object_ref'])]
        if len(joint)!=1 or len(events)!=1:
            raise ValueError('PRACTICE_OPENING_NO_EXACT_ACTUAL_CONTRIBUTION')
    if limited:
        # Removing an allocated record cannot free a place while the actual
        # contributing relationship still carries its opening effect.
        witnessed=[e.get('position_record_ref') for f in world.get('relations',{}).values()
                   for j in f.get('history',[]) for e in j.get('material_effects',[])
                   if e.get('kind')=='INSTITUTIONAL_PRACTICE_OPENING']
        refs=[r['id'] for r in rows]
        if (any(type(ref) is not str for ref in witnessed)
                or len(refs)!=len(set(refs)) or sorted(refs)!=sorted(witnessed)):
            raise ValueError('PRACTICE_OPENING_CAPACITY_HISTORY_MISMATCH')
        # Inclusive intervals: expiration releases a place at end + 1, not
        # when somebody leaves the hall, changes purpose or stops exercising.
        # Validate the entire retained allocation, not just today's count.
        ends=_practice_opening_operative_ends(rows,c)
        changes=[]
        for r in rows:
            changes.extend(((r['effective_from'],1,r['actor'],r.get('collective_policy_ref','')),
                            (ends[r['id']]+1,-1,r['actor'],r.get('collective_policy_ref',''))))
        occupied={}
        for _,delta,learner,collective in sorted(changes):
            if delta<0:
                if learner not in occupied:raise ValueError('PRACTICE_OPENING_CAPACITY_INVALID_INTERVAL')
                if occupied.pop(learner)!=collective:raise ValueError('PRACTICE_OPENING_CAPACITY_INVALID_INTERVAL')
            else:
                if learner in occupied:raise ValueError('PRACTICE_OPENING_CAPACITY_OVERLAPPING_LEARNER')
                occupied[learner]=collective
                limit=c['collective_capacity']['extra_places'] if collective else c['concurrent_places']
                if sum(ref==collective for ref in occupied.values())>limit:
                    raise ValueError('PRACTICE_OPENING_CAPACITY_OVERALLOCATED')
        if c.get('exclusive_material_stations'):
            # A station is a finite material means across ALL legal pools.
            # Retained but inactive predecessors do not reserve it forever.
            # A worn or unused station still belongs to its current tenure.
            station_changes=[]
            for r in rows:
                station_changes.extend(((r['effective_from'],1,r['station_object_ref'],r['id']),
                    (ends[r['id']]+1,-1,r['station_object_ref'],r['id'])))
            stations={}
            for _,delta,ref,opening in sorted(station_changes):
                if delta<0:
                    if stations.pop(ref,None)!=opening:
                        raise ValueError('PRACTICE_OPENING_STATION_HISTORY_MISMATCH')
                else:
                    if ref in stations:
                        raise ValueError('PRACTICE_OPENING_MATERIAL_STATION_OVERALLOCATED')
                    stations[ref]=opening
    return rows


def practice_opening_predicate(world,actor,location,clause):
    c=_practice_charter(world)
    if c is None or c['id']!=clause['procedure_ref'] or location!='hall':
        return ('UNKNOWN','NO_CURRENT_QUALIFIED_PRACTICE_PROCEDURE')
    rows=_qualified_practice_opening_rows(world,c,actor)
    active=[r for r in _active_practice_rows(rows,c,world['clock']) if r['actor']==actor]
    if len(active)>1:raise ValueError('PRACTICE_OPENING_AMBIGUOUS_ACTIVE_RECORD')
    if not active:return ('NOT_MET','NO_ACTIVE_PRACTICE_OPENING')
    if 'material_minimum_condition' in c:
        from .material_conjunction import _material_condition
        condition=_material_condition(world,location,{'kind':'MATERIAL_OBJECT_CONDITION',
            'object_ref':active[0]['station_object_ref'],'minimum_condition':c['material_minimum_condition']})
        if condition[0]!='MET':return (condition[0],condition[1],active[0]['source_ref'])
    return ('MET','ACTUAL_FINITE_PRACTICE_OPENING',active[0]['source_ref'])


def recognize_actual_practice_opening(world,actors,principal,partner,location):
    """Called only after actual joint SING / MAKE_SPACE settlement.

    Independent partner performance is an institutional condition, not a
    teaching motive, observed understanding, automatic practice or skill.
    The current charter determines whether this particular contribution is
    capable of opening later practice. No retrospective grant or forced renewal.
    """
    if location!='hall' or principal.action!='SING' or partner.action!='MAKE_SPACE':return None
    c=_practice_charter(world)
    if c is None:return None
    aid=principal.actor;support=partner.actor
    if (aid==support or principal.target!=support or partner.target!=aid
            or partner.intention!='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
            or aid not in actors or support not in actors
            or world['positions'].get(aid)!=location or world['positions'].get(support)!=location
            or support not in world['institutions']['hall_board']['members']):return None
    # Recognize only a currently applicable actual rule of THIS institution.
    now=world['clock'];rules=[r for r in world.get('institutional_access_rules',[])
        if r.get('status','ACTIVE')=='ACTIVE' and r.get('location')==location
        and r.get('operation')=='PRACTICE' and r.get('effective_from',0)<=now
        and (r.get('effective_until') is None or r['effective_until']>=now)
        and {'kind':'INSTITUTIONAL_PRACTICE_OPENING','procedure_ref':c['id']} in r.get('all_of',[])
        and {'kind':'HAS_SITE_PERMISSION'} in r.get('all_of',[])]
    if len(rules)!=1:return None
    site=world['sites']['hall'];grants=site.get('admitted',[])
    if type(grants) is not list or any(type(x) is not str for x in grants):raise ValueError('PRACTICE_OPENING_INVALID_SITE_GRANTS')
    if site.get('access')!='public' and (aid not in grants or support not in grants):return None
    clause={'kind':'INSTITUTIONAL_PRACTICE_OPENING','procedure_ref':c['id']}
    practice_opening_predicate(world,aid,location,clause)
    start=now+1;end=start+c['duration_ticks']-1
    rows=_qualified_practice_opening_rows(world,c,aid)
    active=_active_practice_rows(rows,c,start)
    own=[r for r in active if r['actor']==aid]
    if len(own)>1:raise ValueError('PRACTICE_OPENING_AMBIGUOUS_ACTIVE_RECORD')
    replaces=None;collective=None
    if own:
        # Reassignment is itself another actual independently settled
        # cultural act under an explicit charter. It cannot renew tenure,
        # release a place for someone else, or silently substitute a tool.
        if (not c.get('reassign_station_within_place') or
                principal.object_ref==own[0].get('station_object_ref')):return None
        replaces=own[0]['id'];end=own[0]['effective_until']
        collective=own[0].get('collective_policy_ref')
    elif 'concurrent_places' in c and sum('collective_policy_ref' not in r for r in active)>=c['concurrent_places']:
        if 'collective_capacity' not in c:return None
        policy=finite_hall_state(world)['active']
        if (not policy or start>policy['effective_until'] or
                sum(r.get('collective_policy_ref')==policy['id'] for r in active)>=c['collective_capacity']['extra_places']):return None
        collective=policy['id'];end=min(end,policy['effective_until'])
    # Legacy unbounded and ordinary fixed charters retain their old policy
    # against renewal while the existing grant is still current.
    if not c.get('reassign_station_within_place') and any(
            r['actor']==aid for r in _active_practice_rows(rows,c,now)):
        return None
    station={}
    if 'material_minimum_condition' in c:
        station=_station_basis(world,aid,principal.object_ref,start)
        if not station:return None
        personally_received=[e for e in actors[aid].get('object_encounters',[]) if
            e.get('actor')==aid and e.get('material_object_ref')==principal.object_ref
            and e.get('source_kind')=='performed_inspect' and
            e.get('personally_attempted_operation')=='INSPECT' and
            e.get('perceived_cue_ref')==station['station_inspection_cue_ref']]
        if len(personally_received)!=1:return None
        from .material_conjunction import _material_condition
        condition=_material_condition(world,location,{'kind':'MATERIAL_OBJECT_CONDITION',
            'object_ref':station['station_object_ref'],'minimum_condition':c['material_minimum_condition']})
        if condition[0]!='MET':return None
    if c.get('exclusive_material_stations') and any(
            r['station_object_ref']==station['station_object_ref'] and r['actor']!=aid
            for r in active):
        # Agreement and actual cooperation cannot duplicate a material means.
        # No debt, stock, ownership or permission is fabricated here. A new
        # station must be produced by the existing material owner or become
        # available through actual tenure expiry/reassignment.
        return None
    ref=_opening_identity(world,c,aid,support,start,station,replaces=replaces,end=end,collective=collective)
    row={'id':ref,'kind':PRACTICE_OPENING_KIND,'actor':aid,'field':PRACTICE_OPENING_FIELD,
         'value':c['id'],'source_ref':ref,'procedure_source_ref':c['source_ref'],
         'support_actor':support,'effective_from':start,'effective_until':end,
         'actual_principal_operation':'SING','actual_independent_support_operation':'MAKE_SPACE',
         'rule_ref':rules[0]['id'],**station,'no_motive_learning_or_future_participation_inferred':True,'grade':GRADE}
    if 'concurrent_places' in c:
        row['capacity_policy']=dict(c)
    if replaces is not None:row['replaces_opening_ref']=replaces
    if collective is not None:row['collective_policy_ref']=collective
    if any(r.get('id')==ref for r in world.get('positioned_material_records',[])):
        raise ValueError('PRACTICE_OPENING_DUPLICATE_SOURCE')
    world.setdefault('positioned_material_records',[]).append(row)
    return row
