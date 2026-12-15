def _received(experience, proposal):
    """An actual actor experience is the only source of formation evidence."""
    cue_ref = proposal.get('perceived_cue_ref')
    cues = experience.get('perceived_cues', [])
    if type(cues) is not list:
        raise ValueError('HISTORICAL_INVALID_EXPERIENCE_CUES')
    received = {c.get('id'): c for c in cues
                if type(c) is dict and type(c.get('id')) is str}
    if cue_ref is not None:
        if type(cue_ref) is not str or cue_ref not in received:
            raise ValueError('HISTORICAL_UNEXPERIENCED_SIGN')
        cue = received[cue_ref]
        modality = cue.get('modality', 'unknown')
        if type(modality) is not str:
            raise ValueError('HISTORICAL_INVALID_MODALITY')
        return {'kind': 'ACTOR_RECEIVED_SIGNAL', 'ref': cue_ref,
                'modality': modality, 'not_a_semantic_concept': True}
    action = experience.get('own_action')
    felt = experience.get('felt_enactment') or {}
    if (experience.get('participated') is True and type(action) is str
            and action in ACTIONS and
            felt.get('attempted_operation') == action):
        return {'kind': 'ACTOR_FELT_OPERATION', 'operation': action,
                'not_an_objective_success_report': True}
    raise ValueError('HISTORICAL_NO_ACTOR_EXPERIENCED_GROUND')


def _actor_event(actor, experience, event_ref):
    if (type(event_ref) is not str or not event_ref or
            experience.get('actor') != actor.get('id') or
            type(experience.get('ref')) is not str):
        raise ValueError('HISTORICAL_ACTOR_EVENT_MISMATCH')


def _action(actor, proposed):
    action = proposed.get('operation')
    if type(action) is not str or action not in ACTIONS:
        raise ValueError('HISTORICAL_UNKNOWN_PHYSICAL_OPERATION')
    if actor.get('body', {}).get('language', 0) < .25 and action not in INFANT_OPERATIONS:
        raise ValueError('HISTORICAL_INFANT_UNEARNED_OPERATION')
    # An acquired pressure may be unable to win; it cannot install a bodily
    # operation unavailable to the organism at acquisition.
    allowed, _ = eligible(actor['body'], action)
    if not allowed:
        raise ValueError('HISTORICAL_BODILY_INELIGIBLE')
    return action


def acquire_orientation(actor, experience, event_ref, proposal):
    _actor_event(actor, experience, event_ref)
    source = _received(experience, proposal)
    action = _action(actor, proposal)
    if (actor['body']['language'] < .25 and source['kind'] ==
            'ACTOR_RECEIVED_SIGNAL' and source['modality'] not in
            ('auditory','visual','tactile','present','olfactory')):
        raise ValueError('HISTORICAL_INFANT_SENSORY_UNGROUNDED')
    mode = proposal.get('orientation_mode')
    if mode not in MODES:
        raise ValueError('HISTORICAL_INVALID_POLARITY')
    self_affect_ground=None
    if 'self_affect_mediation_basis' in proposal:
        from .historical_private_self import possible_self_affect_mediations
        if proposal not in possible_self_affect_mediations(actor,experience,event_ref):
            raise ValueError('SELF_AFFECT_MEDIATION_UNQUALIFIED')
        self_affect_ground=copy(proposal['self_affect_mediation_basis'])
    monitoring_ground = None
    if 'monitoring_basis' in proposal:
        if proposal not in possible_monitoring_changes(actor,experience,event_ref):
            raise ValueError('MONITORING_FORMATION_UNQUALIFIED')
        monitoring_ground=copy(proposal['monitoring_basis'])
    dependency_ground = None
    if 'dependency_ambivalence_basis' in proposal:
        possible=possible_dependency_ambivalence(actor,experience,event_ref)
        if proposal not in possible:
            raise ValueError('DEPENDENCY_AMBIVALENCE_UNQUALIFIED')
        dependency_ground=copy(proposal['dependency_ambivalence_basis'])
    work_ground = None
    if 'recurrent_work_practice' in proposal:
        # A model cannot promote an employer's accounting decision to an
        # actor-owned work ethic, competence, permanent class identity or
        # motive. At most it proposes a revisable orientation to the
        # operation the actor has actually attempted across three occasions.
        if action != 'WORK':
            raise ValueError('R25_WORK_HISTORY_CANNOT_GRANT_OTHER_OPERATION')
        work_ground = qualify_recurrent_work_orientation(
            actor, experience, event_ref, proposal['recurrent_work_practice'])
        if proposal.get('perceived_cue_ref') != work_ground[
                'present_received_public_sign_ref']:
            raise ValueError('R25_WORK_ORIENTATION_NO_LIVED_LATEST_SIGN')
    site = experience.get('location', actor.get('location'))
    if type(site) is not str or not site or site != actor.get('location'):
        raise ValueError('HISTORICAL_UNGROUNDED_CONTEXT')
    # One actual episode is not multiple votes because it was described twice.
    ident = stable_id('historical_orientation', {
        'actor': actor['id'], 'event': event_ref, 'operation': action})
    prior = actor.setdefault('historical_orientations', [])
    if any(x.get('id') == ident for x in prior):
        raise ValueError('HISTORICAL_DUPLICATE_EPISODE')
    record = {
        'id': ident, 'actor': actor['id'], 'origin_event': event_ref,
        'origin_experience_ref': experience['ref'], 'source': source,
        'operation': action, 'orientation_mode': mode, 'location': site,
        'origin_clock': experience.get('clock'), 'revisions': [],
        'access': ('NONDECLARATIVE' if actor['body']['language'] < .25
                   else 'NOT_AUTOMATICALLY_CONSCIOUS'),
        'acquisition': 'LIVED_SOURCEFREE_PRACTICAL_ORIENTATION',
        'not_a_project_or_motive': True, 'grade': GRADE,
    }
    if work_ground is not None:
        record['recurrent_livelihood_ground'] = work_ground
        record['source_specificity'] = (
            'THREE_ACTOR_LIVED_WORK_EPISODES_NOT_EMPLOYER_PSYCHOLOGY')
        record['no_inevitable_compliance_resistance_or_conscious_theory'] = True
    if dependency_ground is not None:
        record['acquisition']='LIVED_CONTRADICTORY_PROJECT_COURSE'
        record['dependency_ambivalence_basis']=dependency_ground
        record['not_a_named_emotion_or_relationship_verdict']=True
    if monitoring_ground is not None:
        record['acquisition']='LIVED_DIRECTED_MONITORING_PRACTICE'
        record['monitoring_basis']=monitoring_ground
    if self_affect_ground is not None:
        record['acquisition']='LIVED_SELF_AFFECT_MEDIATION'
        record['self_affect_mediation_basis']=self_affect_ground
    prior.append(record)
    return {'kind': 'ACQUIRE_HISTORICAL_ORIENTATION', 'ref': ident,
            'status': 'PROVISIONAL_ACTOR_OWNED_NOT_MOTIVE', 'grade': GRADE}
