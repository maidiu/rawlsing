"""Optional investment in a recurrent collective institution, not group intent.

The world independently settles the exact quorum. A person's prior independently
selected signature and own reception of the later opening can ground a new
form/activity. Nothing grants awareness of an unwitnessed signature, another
person's motive or a future quorum. The existing receipt/form/project owners
retain the lineage; no separate political psyche or scheduler.
"""
from .types import stable_id, copy, GRADE
from .historical_symbolic_means import performed_episode
from .institutional_reproduction import finite_hall_state, finite_hall_procedure

OP='SIGN_HALL_PETITION'
OPEN='HALL_OPENED_BY_ACTUAL_COLLECTIVE_CONTRIBUTIONS'


def _get(a,key,default=None):
    return a.get(key,default) if isinstance(a,dict) else getattr(a,key,default)


def _actor(a):
    return _get(a,'id',_get(a,'actor'))


def _unique(rows):
    return rows[0] if len(rows)==1 else None


def _own_signature_episode(actor,event,experience,cue):
    eps=_unique([e for e in _get(actor,'lived_genesis_episodes',[])
        if e.get('actor')==_actor(actor) and e.get('event_ref')==event
        and e.get('experience_ref')==experience and e.get('actor_felt_attempt')==OP
        and e.get('selection_source')=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
        and not e.get('selected_possible_end_trial_ref') and cue in e.get('received_sign_refs',[])])
    if not eps or eps.get('id')!=stable_id('personally_lived_genesis_episode',{
            'actor':_actor(actor),'event':event,'experience':experience}):return None
    # performed_episode uses the native actor-local evidence/participation join.
    view={'id':_actor(actor),'evidence_paths':_get(actor,'evidence_paths',[]),
          'participation_history':_get(actor,'participation_history',[])}
    return eps if performed_episode(view,eps) else None


def received_collective_opening(actor,experience,world,summary,event_ref):
    """Derive a receipt only on the actual final signature and own reception.

    Bounded first-contributor route: an independently acting later signer
    completes the same actual finite round while this actor sees the result.
    Policy/source identity is analyst-only, not asserted personal knowledge.
    """
    if (summary.get('action')!=OP or summary.get('status')!='PERFORMED'
            or summary.get('outcome')!=OPEN or summary.get('actor')==actor['id']
            or actor['id']!=experience.get('actor') or actor['body'].get('language',0)<.28):return None
    cue_ref=summary.get('primary_occurrence_cue_ref')
    cue=_unique([c for c in experience.get('perceived_cues',[]) if c.get('id')==cue_ref
        and c.get('kind')=='performed_sign_hall_petition' and c.get('description')==OPEN
        and c.get('source_actor')==summary.get('actor') and c.get('location')==experience.get('location')
        and c.get('clock')==world['clock']])
    if not cue:return None
    state=finite_hall_state(world)
    if not state or not state['active']:return None
    policy=state['active']
    if (policy['id']!=summary.get('institutional_policy_ref') or policy['effective_from']!=world['clock']
            or summary.get('hall_petition_signature_ref')!=policy['signature_refs'][-1]):return None
    signatures=world['institutions']['hall_board']['hall_petition_signatures']
    own=_unique([s for s in signatures if s.get('actor')==actor['id']
        and s.get('id') in policy['signature_refs'][:-1] and s.get('participant_kind')=='ACTOR'])
    if not own:return None
    prior_event=_unique([x for x in world.get('public_history',[]) if x.get('hall_petition_signature_ref')==own['id']
        and x.get('actor')==actor['id'] and x.get('action')==OP and x.get('status')=='PERFORMED'
        and x.get('clock')==own['clock']+1])
    if not prior_event:return None
    prior_cue=prior_event.get('primary_occurrence_cue_ref')
    path=_unique([p for p in actor.get('evidence_paths',[]) if prior_cue
        and prior_cue in p.get('received_cue_refs',[]) and p.get('own_action')==OP])
    if not path:return None
    eps=_own_signature_episode(actor,path['event'],path['experience_ref'],prior_cue)
    if not eps:return None
    basis={'actor':actor['id'],'opening_event_ref':event_ref,'opening_experience_ref':experience['ref'],
        'opening_cue_ref':cue_ref,'location':experience['location'],'opening_clock':world['clock'],
        'own_episode_ref':eps['id'],'own_event_ref':eps['event_ref'],'own_experience_ref':eps['experience_ref'],
        'own_signature_cue_ref':prior_cue,'own_signature_ref_analytic_only':own['id'],
        'policy_ref_analytic_only':policy['id'],'procedure_ref_analytic_only':own['procedure_ref'],
        'independent_public_change_not_other_motive':True,'grade':GRADE}
    return {'id':stable_id('historical_collective_opening',basis),**basis}


def historical_basis_available(actor,basis):
    if not isinstance(basis,dict) or basis.get('actor')!=_actor(actor):return False
    if basis.get('id')!=stable_id('historical_collective_opening',{k:v for k,v in basis.items() if k!='id'}):return False
    path=_unique([p for p in _get(actor,'evidence_paths',[]) if p.get('event')==basis.get('opening_event_ref')
        and p.get('experience_ref')==basis.get('opening_experience_ref')
        and basis.get('opening_cue_ref') in p.get('received_cue_refs',[])
        and p.get('received_collective_opening_analytic_only')==basis])
    eps=_own_signature_episode(actor,basis.get('own_event_ref'),basis.get('own_experience_ref'),basis.get('own_signature_cue_ref'))
    return bool(path and eps and eps['id']==basis.get('own_episode_ref'))


def possible_collective_formation(actor,experience,event_ref):
    # Runtime appends the current receipt before constructing its packet.
    # Only an actual opening uses the deeper exact-source join below.
    paths=actor.get('evidence_paths',[])
    path=paths[-1] if paths else {}
    if path.get('event')!=event_ref or path.get('experience_ref')!=experience.get('ref'):return []
    basis=path.get('received_collective_opening_analytic_only')
    if not basis or not historical_basis_available(actor,basis):return []
    # No objective roster or private motive in the offered semantic handle.
    return [{'id':basis['id'],'own_episode_ref':basis['own_episode_ref'],
        'received_opening_cue_ref':basis['opening_cue_ref'],'location':basis['location'],
        'possible_operation':OP,'optional_meaning_not_shared_motive':True}]


def qualify_collective_formation(actor,experience,event_ref,candidate,form,formation):
    offer=_unique([o for o in possible_collective_formation(actor,experience,event_ref)
        if o['id']==candidate.get('collective_opening_basis_ref')])
    project=candidate.get('new_undertaking') or {}
    if (offer is None or form.get('enables')!=[OP] or project.get('means')!=[OP]
            or project.get('addressed_party_ref') is not None or form.get('scope',{}).get('counterpart') is not None
            or form.get('scope',{}).get('locations')!=[experience['location']]
            or form.get('cues')!=[OP.lower()]
            or any(t.get('action')!=OP for t in form.get('tendencies',[]))
            or offer['received_opening_cue_ref'] not in [c['ref'] for c in formation['received_signs']]
            or offer['own_episode_ref'] not in [p['ref'] for p in formation['prior_episodes']]):
        raise ValueError('COLLECTIVE_FORMATION_UNQUALIFIED_OPENING_OR_MEANS')
    path=_unique([p for p in actor['evidence_paths'] if p.get('event')==event_ref and p.get('experience_ref')==experience['ref']])
    return copy(path['received_collective_opening_analytic_only'])


def collective_basis_available(actor,access,basis):
    if basis is None:return True
    # The earlier investment stands when the institution is open or the
    # actor lacks a posted practical opportunity. No new right is conferred.
    return (historical_basis_available(actor,basis) and access.location==basis['location']
        and OP in access.affordances and any(c.get('kind')=='actor_finite_hall_petition_opportunity'
            and c.get('procedure_ref_analytic_only')==basis['procedure_ref_analytic_only']
            for c in access.cues))


def projected_petition_opportunity(world,actor,location):
    """Only the existing current posted procedure; not an audit of signers.

    Caller has already checked existing actor_access sensor and opportunity.
    """
    procedure=finite_hall_procedure(world)
    if procedure is None:return None
    basis={'actor':actor['id'],'clock':world['clock'],'location':location,'procedure_ref_analytic_only':procedure['id']}
    return {'id':stable_id('actor_finite_hall_petition_opportunity',basis),**basis,
        'kind':'actor_finite_hall_petition_opportunity','tags':[OP.lower()],
        'modality':'practical','description':'A posted procedure is currently available to contribute to.',
        'not_actor_understanding_or_future_quorum':True,'grade':GRADE}
