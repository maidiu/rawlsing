"""Historically acquired self-maintenance in a particular care relation.

The finite modeled recovery is an analyst-side enabling condition, not a
memory of daily rest, knowledge of the allocation, or proof of felt causation.
A new meaning is optional, after the actor actually returns to own care.
Use existing routine, participation, formation and project owners.
"""
from .types import stable_id, copy, GRADE
from .historical_symbolic_means import performed_episode
from .organism import ACTIONS

CHOSEN = 'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'


def _get(a, k, default=None):
    return a.get(k, default) if isinstance(a, dict) else getattr(a, k, default)


def _aid(a):
    return _get(a, 'id', _get(a, 'actor'))


def _one(rows):
    return rows[0] if len(rows) == 1 else None


def _episode(a, event, experience, operation, target=None):
    e = _one([x for x in _get(a, 'lived_genesis_episodes', [])
        if x.get('actor') == _aid(a) and x.get('event_ref') == event
        and x.get('experience_ref') == experience and x.get('actor_felt_attempt') == operation
        and x.get('selection_source') == CHOSEN and not x.get('selected_possible_end_trial_ref')
        and x.get('selected_addressed_party_ref') == target])
    if not e or e.get('id') != stable_id('personally_lived_genesis_episode',
            {'actor':_aid(a),'event':event,'experience':experience}):return None
    view = {'id':_aid(a),'evidence_paths':_get(a,'evidence_paths',[]),
            'participation_history':_get(a,'participation_history',[])}
    return e if performed_episode(view,e) else None


def _care(a, row):
    if (not row or row.get('actor') != _aid(a) or row.get('operation') != 'CARE'
            or row.get('selection_source') != CHOSEN or row.get('bodily_cost_rest_delta',0) <= 0
            or row.get('id') != stable_id('costly_personally_offered_care',{
                'actor':_aid(a),'target':row.get('recipient_ref'),
                'event':row.get('event_ref'),'operation':'CARE'})):return None
    return _episode(a,row['event_ref'],row['experience_ref'],'CARE',row['recipient_ref'])


def _rest_sources(a, routine):
    if routine.get('actor') != _aid(a) or routine.get('operation') != 'REST':return None
    basis = routine.get('basis') or {}
    exercises = basis.get('exercises',[])
    if len(exercises) != 3 or len({e.get('event_ref') for e in exercises}) != 3:return None
    out=[]
    for r in exercises:
        if (r.get('actor') != _aid(a) or r.get('project_ref') != routine['project_ref']
                or r.get('operation') != 'REST' or r.get('location') != routine['location']):return None
        path=_one([p for p in _get(a,'evidence_paths',[]) if p.get('event')==r['event_ref']
            and p.get('experience_ref')==r['experience_ref'] and p.get('routine_exercise_analytic_only')==r])
        e=_episode(a,r['event_ref'],r['experience_ref'],'REST')
        if not path or not e:return None
        out.append(e)
    return out


def _routine(a, ref):
    return _one([r for p in _get(a,'projects',[]) for r in p.get('recurrent_routines',[])
        if r.get('id')==ref and r.get('project_ref')==p.get('id')])


def received_resumed_care(a, experience, event_ref, world, summary, before):
    """Only a personally selected, settled return to care directly after a
    qualified period-end reserve change. No experience during compression."""
    if (experience.get('own_action')!='CARE' or experience.get('status')!='PERFORMED'
            or summary.get('actor')!=_aid(a) or summary.get('action')!='CARE'
            or summary.get('outcome')!='CARE_GIVEN'):return None
    target=summary.get('target'); site=experience.get('location'); now=experience.get('clock')
    threshold=ACTIONS['CARE']['cost']*1.25
    if not target or type(now) is not int or before.get('rest',0)<threshold:return None
    allocations=world.get('historical_time_allocations',[])
    allocation=allocations[-1] if allocations else {}
    if allocation.get('end_clock')!=now-1:return None
    current=_one([x for x in a.get('care_contribution_episodes',[]) if x.get('event_ref')==event_ref
        and x.get('experience_ref')==experience['ref'] and x.get('recipient_ref')==target])
    if not _care(a,current):return None
    sign=_one([c for c in experience['perceived_cues'] if c.get('id')==summary.get('primary_occurrence_cue_ref')
        and c.get('kind')=='performed_care' and c.get('source_actor')==_aid(a)])
    presence=_one([c for c in experience['perceived_cues'] if c.get('kind')=='coactor_present'
        and c.get('source_actor')==target])
    if not sign or not presence:return None
    effect=_one([x for x in allocation.get('rest_recovery_periods',[]) if x.get('actor')==_aid(a)
        and x.get('location')==site and x.get('actual_rest_recovery_model',0)>0
        and x.get('rest_before_recovery',1)<threshold<=x.get('rest_after_recovery',0)
        and x.get('end_clock')==now-1 and x.get('start_clock')==allocation.get('start_clock')])
    if not effect or effect['id']!=stable_id('period_rest_recovery',{
            'allocation':allocation['id'],'source':effect['source_ref']}):return None
    # Join actual independently qualified expenditure, not a person's theory
    # of why they were unable to care.
    reserve=_one([r for r in allocation.get('simultaneous_body_reserves',[])
        if r.get('id')==effect.get('prior_reserve_receipt_ref') and r.get('actor')==_aid(a)
        and r.get('rest_after')==effect['rest_before_recovery']])
    if not reserve:return None
    routine=_routine(a,effect['source_ref'])
    if not routine:return None
    rest=_rest_sources(a,routine)
    if not rest or any(e['clock']>effect['start_clock'] for e in rest):return None
    receipt=_one([r for r in routine.get('modeled_course_receipts',[])
        if r.get('allocation_ref')==allocation['id'] and r.get('coverage')=='AGGREGATE_MODELED'
        and r.get('from_clock')==effect['start_clock'] and r.get('through_clock')==effect['end_clock']
        and effect['id'] in r.get('own_aggregate_effect_refs',[])
        and r.get('own_rest_recovery_model')==effect['actual_rest_recovery_model']])
    if not receipt:return None
    prior=None
    for row in reversed(a.get('care_contribution_episodes',[])):
        if (row.get('recipient_ref')==target and row.get('location')==site
                and row.get('clock',now)<effect['start_clock'] and _care(a,row)):
            prior=row;break
    if not prior:return None
    basis={'actor':_aid(a),'location':site,'recipient_ref':target,'current_care_ref':current['id'],
        'prior_care_ref':prior['id'],'current_event_ref':event_ref,'current_experience_ref':experience['ref'],
        'current_sign_ref':sign['id'],'recipient_presence_ref':presence['id'],
        'prior_care_episode_ref':_care(a,prior)['id'],'rest_episode_refs':[e['id'] for e in rest],
        'routine_ref':routine['id'],'routine_basis_digest':stable_id('recovery_routine_basis',routine['basis']),
        'course_receipt_digest':stable_id('recovery_course_receipt',receipt),
        'allocation_ref_analytic_only':allocation['id'],'effect_ref_analytic_only':effect['id'],
        'not_personal_memory_of_aggregate_or_causal_knowledge':True,'grade':GRADE}
    return {'id':stable_id('historically_resumed_care',basis),**basis}


def historical_recovery_basis_available(a,basis):
    if not isinstance(basis,dict) or basis.get('actor')!=_aid(a):return False
    required={'id','actor','location','recipient_ref','current_care_ref','prior_care_ref',
        'current_event_ref','current_experience_ref','current_sign_ref','recipient_presence_ref',
        'prior_care_episode_ref','rest_episode_refs','routine_ref','routine_basis_digest',
        'course_receipt_digest','allocation_ref_analytic_only','effect_ref_analytic_only',
        'not_personal_memory_of_aggregate_or_causal_knowledge','grade'}
    if set(basis)!=required:return False
    if basis.get('id')!=stable_id('historically_resumed_care',{k:v for k,v in basis.items() if k!='id'}):return False
    path=_one([p for p in _get(a,'evidence_paths',[]) if p.get('event')==basis.get('current_event_ref')
        and p.get('experience_ref')==basis.get('current_experience_ref')
        and p.get('resumed_care_basis_analytic_only')==basis
        and {basis['current_sign_ref'],basis['recipient_presence_ref']}<=set(p.get('received_cue_refs',[]))])
    if not path:return False
    prior=_one([r for r in _get(a,'care_contribution_episodes',[]) if r.get('id')==basis['prior_care_ref']])
    current=_one([r for r in _get(a,'care_contribution_episodes',[]) if r.get('id')==basis['current_care_ref']])
    if not _care(a,prior) or not _care(a,current):return False
    if (_care(a,prior)['id']!=basis['prior_care_episode_ref'] or current['event_ref']!=basis['current_event_ref']
            or any(r['recipient_ref']!=basis['recipient_ref'] or r['location']!=basis['location'] for r in (prior,current))):return False
    routine=_routine(a,basis['routine_ref'])
    if not routine or stable_id('recovery_routine_basis',routine.get('basis'))!=basis['routine_basis_digest']:return False
    rest=_rest_sources(a,routine)
    if not rest or [e['id'] for e in rest]!=basis['rest_episode_refs']:return False
    return bool(_one([r for r in routine.get('modeled_course_receipts',[])
        if stable_id('recovery_course_receipt',r)==basis['course_receipt_digest']]))


def possible_recovery_formation(a,experience,event_ref):
    paths=a.get('evidence_paths',[]); path=paths[-1] if paths else {}
    if path.get('event')!=event_ref or path.get('experience_ref')!=experience.get('ref'):return []
    basis=path.get('resumed_care_basis_analytic_only')
    if not basis or not historical_recovery_basis_available(a,basis):return []
    # Only personally exercised history handles and current received signs.
    return [{k:copy(basis[k]) for k in ('id','recipient_ref','location','current_sign_ref',
        'recipient_presence_ref','prior_care_episode_ref','rest_episode_refs')} | {
        'possible_operation':'REST','optional_personal_meaning_not_causal_explanation':True}]


def qualify_recovery_formation(a,experience,event_ref,candidate,form,formation):
    offer=_one([x for x in possible_recovery_formation(a,experience,event_ref)
        if x['id']==candidate.get('resumed_care_basis_ref')])
    p=candidate.get('new_undertaking') or {}
    if (not offer or form.get('enables')!=['REST'] or p.get('means')!=['REST']
            or p.get('addressed_party_ref') is not None
            or form.get('scope')!={'locations':[offer['location']],'counterpart':offer['recipient_ref']}
            or form.get('cues')!=[offer['recipient_ref'].lower()]
            or any(t.get('action')!='REST' for t in form.get('tendencies',[]))
            or not {offer['current_sign_ref'],offer['recipient_presence_ref']}<=
                {r['ref'] for r in formation['received_signs']}
            or not {offer['prior_care_episode_ref'],*offer['rest_episode_refs']}<=
                {r['ref'] for r in formation['prior_episodes']}):
        raise ValueError('RECOVERY_FORMATION_UNQUALIFIED_HISTORY_OR_MEANS')
    return copy(a['evidence_paths'][-1]['resumed_care_basis_analytic_only'])


def recovery_basis_available(a,access,basis):
    if basis is None:return True
    return (historical_recovery_basis_available(a,basis) and access.location==basis['location']
        and 'REST' in access.affordances and any(c.get('kind')=='coactor_present'
            and c.get('source_actor')==basis['recipient_ref'] for c in access.cues))
