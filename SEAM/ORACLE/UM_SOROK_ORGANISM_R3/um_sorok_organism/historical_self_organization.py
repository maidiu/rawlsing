"""R19 sourcefree historically acquired pre-cue and self-organizational pressure.

The existing actor's recorded experience, constitution and developmental owner remain
authoritative. This is neither a second psyche store nor a scalar personality type.
No event, coactor consent, adult motive, cognition or material right is minted here.
"""
from .types import copy, stable_id, digest, GRADE
from .organism import ACTIONS, eligible
from .livelihood_history import qualify_recurrent_work_orientation, possible_relief_reconstitution
from .attention_field import possible_monitoring_changes
from .practical_powers import active_repair_technique

MODES = frozenset(('APPROACH', 'WITHHOLD', 'AMBIVALENT'))
REVISIONS = frozenset(('INHIBIT', 'OPPOSE', 'REINSTATE'))
INFANT_OPERATIONS = frozenset(('ORIENT', 'SIGNAL', 'WAIT', 'REST'))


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


def _lived_coexperience_field(witness):
    """A historical co-presence FIELD, not a privileged causal Other.

    The actor's actual source-qualified perceptual opportunity may contain
    no one, one Other, or several. All are materially possible. Distinct
    episodes can ground a bounded *situational association* when their
    received co-presence sets match. This neither claims the actor attended
    to each person, nor determines which participant caused a felt outcome.
    A multi-person household must not be erased to make dyadic math easy.
    """
    signs=witness.get('personally_perceived_sign_sources')
    if type(signs) is not list:
        return (False,())
    others=set()
    for sign in signs:
        if type(sign) is not dict:
            return (False,())
        if sign.get('kind')!='coactor_present':
            continue
        ref=sign.get('source_actor')
        if (type(ref) is not str or not ref or
                type(sign.get('cue_ref')) is not str):
            return (False,())
        others.add(ref)
    # Sorted, bounded, immutable field identity; no new inferred relation.
    # A large crowd is not an automatically learned individuated field.
    if len(others)>8:
        return (False,())
    return (True,tuple(sorted(others)))


def possible_lived_directional_orientation(actor, experience, event_ref):
    """An acquired polarity offered BY repeated lived courses, not a label.

    Recover real actor-owned genesis witnesses already admitted by psychic_genesis.
    Two different personally attempted events, at different clocks, with
    repeated congruent bodily courses may license a *provisional proposal*.
    This proves neither that the attempted action caused the bodily change
    nor that the actor consciously believes the proposal. One adverse event,
    mixed bodily change, coactor-only relief and sourcefree analyst polarity
    are insufficient. The old hypothesis-only R19 path remains distinguishable.
    """
    if (experience.get('actor') != actor.get('id')
            or type(event_ref) is not str or not event_ref
            or type(experience.get('ref')) is not str
            or experience.get('participated') is not True):
        return []
    action = experience.get('own_action')
    if action not in ACTIONS or (experience.get('felt_enactment') or {}).get(
            'attempted_operation') != action:
        return []
    if not eligible(actor.get('body', {}), action)[0]:
        return []
    site = experience.get('location', actor.get('location'))
    if type(site) is not str or site != actor.get('location'):
        return []
    rows = [r for r in actor.get('lived_genesis_episodes', [])
            if (type(r) is dict and r.get('actor') == actor['id']
                and r.get('location') == site
                and r.get('actor_felt_attempt') == action
                and type(r.get('clock')) is int
                and type(r.get('event_ref')) is str
                and type(r.get('id')) is str)]
    current = [r for r in rows if r.get('event_ref') == event_ref
               and r.get('experience_ref') == experience['ref']]
    if len(current) != 1:
        return []
    now = current[0]
    # The earlier R28 actor+operation+room match over-generalized bodily
    # orientation from one Other to another. A context is RECEIVED,
    # not a statement that the Other caused the body delta.
    qualified_field, coexperienced_others = _lived_coexperience_field(now)
    if not qualified_field:
        return []
    older = [r for r in rows
             if r['clock'] < now['clock'] and r['event_ref'] != event_ref]
    # Do not create a psychic pattern by counting different descriptions
    # of one event as multiple courses of experience.
    earlier = {}
    for row in older:
        known,others=_lived_coexperience_field(row)
        if not known or others != coexperienced_others:
            continue
        if row['event_ref'] not in earlier or (
                row['clock'], row['id']) > (
                    earlier[row['event_ref']]['clock'],
                    earlier[row['event_ref']]['id']):
            earlier[row['event_ref']] = row
    def direction(row):
        good = row.get('received_relief', {})
        bad = row.get('personally_lived_adverse_course', {})
        if type(good) is not dict or type(bad) is not dict:
            return None
        if good and not bad:
            return 'APPROACH'
        if bad and not good:
            return 'WITHHOLD'
        return None
    mode = direction(now)
    if mode is None:
        return []
    # A previously acquired polarity is not a lifelong veto on subsequent
    # formation. Look only at the most recent UNINTERRUPTED run of comparable
    # lived courses. Earlier opposite courses remain in actor history and
    # their acquired orientation remains operative: this is a new, possibly
    # opposed organization, NOT the erasure or automatic reversal of the old.
    # A mixed/unknown intervening course interrupts the run too; two matching
    # receipts separated by an opposite course cannot manufacture repetition.
    chronological = sorted(earlier.values(),
                           key=lambda r: (r['clock'], r['id']),
                           reverse=True)
    consecutive = []
    for row in chronological:
        if direction(row) != mode:
            break
        consecutive.append(row)
    if not consecutive:
        return []
    first = consecutive[0]
    # Existing same-polarity history is not another independent pressure.
    # But a previously inhibited organization can be reopened by NEW lived
    # courses rather than being permanently unavailable or cloned.
    matching = [r for r in actor.get('historical_orientations', [])
                if r.get('acquisition') == 'REPEATED_LIVED_BODY_COURSE'
                and r.get('actor') == actor['id']
                and r.get('operation') == action
                and r.get('location') == site
                and r.get('orientation_mode') == mode
                and r.get('lived_genesis_basis',{}).get(
                    'coexperienced_other_refs') == list(coexperienced_others)]
    reopening = None
    if matching:
        if len(matching) != 1:
            return []
        existing = matching[0]
        if _polarities(existing):
            return []
        revisions = existing.get('revisions', [])
        inhibition = revisions[-1] if revisions else {}
        cutoff = inhibition.get('clock')
        # Older unclocked revisions are retained; do not manufacture a
        # temporal ordering or reuse the events that preceded inhibition.
        if (inhibition.get('mode') != 'INHIBIT'
                or type(cutoff) is not int
                or first['clock'] <= cutoff
                or now['clock'] <= cutoff):
            return []
        reopening = existing
    selected = [first, now]
    cue_ref = next((c.get('id') for c in experience.get('perceived_cues', [])
                    if type(c) is dict and
                    type(c.get('id')) is str and c.get('id') in
                    now.get('received_sign_refs', [])), None)
    basis = {
        'first_lived_episode_ref': first['id'],
        'later_lived_episode_ref': now['id'],
        'source_event_refs': [r['event_ref'] for r in selected],
        'source_experience_refs': [r['experience_ref'] for r in selected],
        'operation': action,
        'location': site,
        'coexperienced_other_refs': list(coexperienced_others),
        'experienced_social_context': (
            'RECURRENT_MULTI_OR_SINGLE_COACTOR_FIELD_NOT_CAUSAL_PROOF'
            if coexperienced_others else
            'NO_OTHER_PERCEIVED_DURING_EPISODES'),
        'other_may_not_have_caused_bodily_course': True,
        'other_consent_intent_and_motive_not_inferred': True,
        'observed_bodily_course': (
            'REPEATED_ACTOR_LIVED_RELIEF' if mode == 'APPROACH'
            else 'REPEATED_ACTOR_LIVED_ADVERSE_COURSE'),
        'two_distinct_episodes_required': True,
        'consecutive_comparable_course_required': True,
        'older_opposing_orientations_not_deleted': True,
        'not_proof_action_caused_body_course': True,
        'not_automatic_motive_or_conscious_explanation': True,
    }
    candidate = {
        'kind': 'ACQUIRE_LIVED_DIRECTIONAL_ORIENTATION',
        'operation': action,
        'orientation_mode': mode,
        'lived_genesis_basis': basis,
        'sourcefree_provisional_not_necessary_adaptation': True,
    }
    if cue_ref is not None:
        candidate['perceived_cue_ref'] = cue_ref
    if reopening is not None:
        basis['reopened_orientation_ref'] = reopening['id']
        basis['inhibition_event_ref'] = reopening['revisions'][-1]['event']
        basis['inhibition_clock'] = reopening['revisions'][-1]['clock']
        candidate['kind'] = 'REVISE_HISTORICAL_ORIENTATION'
        candidate['orientation_ref'] = reopening['id']
        candidate['revision_mode'] = 'REINSTATE'
    return [candidate]


def admit_lived_directional_orientation(actor, experience, event_ref, proposal):
    """Same R19 historical owner, source-validated lived genesis, one writer.

    A semantic model can choose to propose NONE or this actual licensed
    candidate. It cannot flip the valence or forge a source event, actor,
    body difference, other mind or unsupported future means.
    """
    possibilities = possible_lived_directional_orientation(
        actor, experience, event_ref)
    if len(possibilities) != 1:
        raise ValueError('LIVED_ORIENTATION_NO_REPEATED_ACTOR_COURSE')
    expected = possibilities[0]
    if expected['kind'] != 'ACQUIRE_LIVED_DIRECTIONAL_ORIENTATION':
        raise ValueError('LIVED_ORIENTATION_REOPEN_EXISTING_NOT_DUPLICATE')
    for field in ('kind', 'operation', 'orientation_mode',
                  'lived_genesis_basis', 'perceived_cue_ref'):
        if proposal.get(field) != expected.get(field):
            raise ValueError('LIVED_ORIENTATION_UNLICENSED_'+field.upper())
    interpretation = proposal.get('interpretive_hypothesis')
    if (interpretation is not None and
            (type(interpretation) is not str or
             not interpretation.strip() or len(interpretation) > 512)):
        raise ValueError('LIVED_ORIENTATION_INVALID_INTERPRETATION')
    emitted = acquire_orientation(actor, experience, event_ref, expected)
    source = next(r for r in actor['historical_orientations']
                  if r['id'] == emitted['ref'])
    source['acquisition'] = 'REPEATED_LIVED_BODY_COURSE'
    source['lived_genesis_basis'] = copy(expected['lived_genesis_basis'])
    # Give the already existing pre-cue owner a source-grounded context
    # boundary; don't create a new social-learning graph or world writer.
    source['coexperienced_other_refs'] = copy(expected[
        'lived_genesis_basis']['coexperienced_other_refs'])
    source['interpretive_hypothesis_not_causal_truth'] = interpretation
    source['actor_does_not_know_objective_cause'] = True
    source['does_not_upgrade_sourcefree_to_human_science'] = True
    return {'kind': 'ACQUIRE_LIVED_DIRECTIONAL_ORIENTATION',
            'ref': emitted['ref'],
            'status': 'REPEATED_ACTOR_LIVED_PROVISIONAL_RECRUITABLE',
            'source_event_refs': copy(
                expected['lived_genesis_basis']['source_event_refs']),
            'grade': GRADE}


def possible_counterhistory_release(actor, experience, event_ref):
    """Optional refunctioning of one existing withholding current.
    
    Two later, uninterrupted, personally lived relieving courses of the SAME
    operation and received social field can qualify suspension, not a compulsory
    new positive motive. Body change is not proof of cause or interpersonal safety.
    The original history remains; other contexts and currents remain independent.
    """
    if (experience.get('actor') != actor.get('id')
            or experience.get('participated') is not True
            or experience.get('status') != 'PERFORMED'):
        return []
    operation = experience.get('own_action')
    site = experience.get('location')
    if (operation not in ACTIONS or site != actor.get('location')
            or not eligible(actor['body'], operation)[0]):
        return []
    rows = [r for r in actor.get('lived_genesis_episodes', [])
            if r.get('actor') == actor['id'] and r.get('location') == site
            and r.get('actor_felt_attempt') == operation
            and type(r.get('clock')) is int]
    current = [r for r in rows if r.get('event_ref') == event_ref
               and r.get('experience_ref') == experience.get('ref')]
    if len(current) != 1:
        return []
    now = current[0]
    known, field = _lived_coexperience_field(now)
    if not known or not now.get('received_relief') or now.get(
            'personally_lived_adverse_course') or now.get('unfinished_own_activity'):
        return []
    earlier = [r for r in rows if r['clock'] < now['clock']
               and _lived_coexperience_field(r) == (True, field)]
    if not earlier:
        return []
    previous = max(earlier, key=lambda r: (r['clock'], r['id']))
    if (not previous.get('received_relief') or previous.get(
            'personally_lived_adverse_course') or previous.get('unfinished_own_activity')
            or previous['event_ref'] == event_ref):
        return []
    out = []
    for row in actor.get('historical_orientations', []):
        if (row.get('actor') != actor['id'] or row.get('location') != site
                or row.get('operation') != operation
                or row.get('orientation_mode') != 'WITHHOLD'
                or _polarities(row, field) != ['WITHHOLD']
                or row.get('acquisition') not in (
                    'REPEATED_LIVED_BODY_COURSE',
                    'LIVED_SOURCEFREE_PRACTICAL_ORIENTATION')):
            continue
        origins = [r for r in rows if r.get('event_ref') == row.get('origin_event')
                   and r.get('experience_ref') == row.get('origin_experience_ref')]
        if len(origins) != 1 or _lived_coexperience_field(origins[0]) != (True, field):
            continue
        if (row['acquisition'] == 'REPEATED_LIVED_BODY_COURSE'
                and row.get('coexperienced_other_refs') != list(field)):
            continue
        clocks = [origins[0]['clock']] + [x.get('clock') for x in row['revisions']]
        if any(type(c) is not int for c in clocks) or previous['clock'] <= max(clocks):
            continue
        basis = {'orientation_ref': row['id'], 'operation': operation,
                 'location': site, 'coexperienced_other_refs': list(field),
                 'origin_event_ref': row['origin_event'],
                 'source_event_refs': [previous['event_ref'], event_ref],
                 'source_experience_refs': [previous['experience_ref'], now['experience_ref']],
                 'source_episode_refs': [previous['id'], now['id']],
                 'not_recollection_or_proof_of_safety': True,
                 'not_a_new_approach_or_global_recovery': True}
        out.append({'kind': 'REVISE_HISTORICAL_ORIENTATION',
                    'orientation_ref': row['id'], 'revision_mode': 'INHIBIT',
                    'counterhistory_release_basis': basis})
    return out


def possible_retrospective_orientation_revisions(actor, experience, event_ref):
    """First narrow checkpoint seam: formerly lived work, subsequently
    acquired AND exercised means, presently selected recollective activity.

    No retrospective proposal replays an old event or grants an old actor
    later understanding. Private meaning can optionally suspend one prior
    ordinary withholding current in the comparable field. This initial
    witness uses the existing repair-technique owner, not a universal
    mapping from technical capacity to release, or a new motive engine.
    """
    aid=actor.get('id');clock=experience.get('clock');site=experience.get('location')
    sel=experience.get('own_practical_selection') or {}
    private=sel.get('private_rehearsal') or {}
    opt=private.get('option') or {}
    if (experience.get('actor')!=aid or type(clock) is not int
            or experience.get('own_action')!='WAIT'
            or experience.get('status')!='PERFORMED'
            or experience.get('participated') is not True
            or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
            or site!=actor.get('location') or not opt):
        return []
    technique=active_repair_technique(actor,site)
    if not technique:return []
    paths=actor.get('evidence_paths',[])
    episodes=actor.get('lived_genesis_episodes',[])
    def episode(event, exp):
        rows=[e for e in episodes if e.get('actor')==aid
              and e.get('event_ref')==event and e.get('experience_ref')==exp
              and e.get('location')==site and type(e.get('clock')) is int]
        return rows[0] if len(rows)==1 else None
    current=episode(event_ref,experience.get('ref'))
    if not current or current.get('clock')!=clock:return []
    field=_lived_coexperience_field(current)
    if not field[0]:return []
    out=[]
    for m in actor.get('memories',[]):
        if (m.get('id')!=opt.get('memory_ref') or
                m.get('status')!='ACTOR_ACCESSIBLE' or
                m.get('origin')!=[opt.get('memory_event_ref')]):continue
        origin=m['origin'][0];origin_exp=m.get('experience')
        early=episode(origin,origin_exp)
        if (not early or early.get('actor_felt_attempt')!='REPAIR'
                or _lived_coexperience_field(early)!=field):continue
        old_paths=[p for p in paths if p.get('event')==origin
                   and p.get('experience_ref')==origin_exp
                   and p.get('own_action')=='REPAIR']
        recs=[x for x in m.get('private_rehearsals',[])
              if x.get('actor')==aid and x.get('event_ref')==event_ref
              and x.get('experience_ref')==experience.get('ref')
              and x.get('memory_event_ref')==origin and x.get('clock')==clock
              and x.get('location')==site and x.get('affect_ref')==opt.get('affect_ref')
              and x.get('historical_received_cue_refs')==opt.get('historical_received_cue_refs')
              and x.get('imagined_content')==private.get('imagined_content','').strip()]
        if len(old_paths)!=1 or len(recs)!=1:continue
        rec=recs[0]
        if (not rec['historical_received_cue_refs'] or
                not set(rec['historical_received_cue_refs']).issubset(
                    set(old_paths[0].get('received_cue_refs',[])) &
                    set(early.get('received_sign_refs',[])))):continue
        # This technique must actually have formed AFTER the earlier memory;
        # later mere possession is insufficient. Require a subsequent actual
        # selected repair whose material owner used that exact acquired means.
        acquired=[x for x in actor.get('power_exercises',[])
                  if x.get('id')==technique['basis']['later_exercise_ref']]
        if len(acquired)!=1:continue
        ac=acquired[0].get('event_clock')
        if type(ac) is not int or not early['clock']<ac<clock:continue
        exercised=[]
        for ex in actor.get('power_exercises',[]):
            if (ex.get('actor')!=aid or ex.get('operation')!='REPAIR'
                    or ex.get('encounter_location')!=site
                    or ex.get('attempt_status_analyst_receipt')!='PERFORMED'
                    or type(ex.get('event_clock')) is not int
                    or not ac<ex['event_clock']<clock
                    or not ex.get('own_selected_option_ref')):continue
            rows=[p for p in paths if p.get('event')==ex.get('event_ref')
                  and p.get('experience_ref')==ex.get('experience_ref')
                  and p.get('own_action')=='REPAIR'
                  and p.get('practical_option_ref')==ex['own_selected_option_ref']
                  and p.get('performed_repair_technique_ref_analytic_only')==technique['id']
                  and ex.get('own_selected_repair_sign_ref') in p.get('received_cue_refs',[])]
            later=episode(ex.get('event_ref'),ex.get('experience_ref'))
            if (len(rows)==1 and later and later['clock']==ex['event_clock']
                    and _lived_coexperience_field(later)==field):
                exercised.append(ex)
        if not exercised:continue
        ex=max(exercised,key=lambda x:(x['event_clock'],x['id']))
        for row in actor.get('historical_orientations',[]):
            if (row.get('actor')!=aid or row.get('location')!=site
                    or row.get('origin_event')!=origin
                    or row.get('origin_experience_ref')!=origin_exp
                    or row.get('acquisition')!='LIVED_SOURCEFREE_PRACTICAL_ORIENTATION'
                    or row.get('recurrent_livelihood_ground')
                    or row.get('operation') not in ('REST','EAT')
                    or row.get('orientation_mode')!='WITHHOLD'
                    or _polarities(row,field[1])!=['WITHHOLD']
                    or any(type(x.get('clock')) is not int or
                           x['clock']>=ex['event_clock'] for x in row.get('revisions',[]))):
                continue
            basis={'memory_ref':m['id'],'earlier_event_ref':origin,
                   'earlier_experience_ref':origin_exp,'rehearsal_ref':rec['id'],
                   'rehearsal_event_ref':event_ref,'rehearsal_experience_ref':experience['ref'],
                   'acquired_technique_ref':technique['id'],
                   'acquisition_event_ref':acquired[0]['event_ref'],
                   'later_exercise_ref':ex['id'],'later_event_ref':ex['event_ref'],
                   'later_experience_ref':ex['experience_ref'],
                   'coexperienced_other_refs':list(field[1]),'location':site,
                   'orientation_ref':row['id'],'operation':row['operation'],
                   'earlier_awareness_not_rewritten':True,
                   'later_skill_not_proof_of_earlier_motive':True}
            out.append({'kind':'REVISE_HISTORICAL_ORIENTATION',
                        'orientation_ref':row['id'],'revision_mode':'INHIBIT',
                        'retrospective_repair_revaluation_basis':basis})
            if len(out)>=12:return out
    return out


def revise_orientation(actor, experience, event_ref, proposal):
    _actor_event(actor, experience, event_ref)
    source = _received(experience, proposal)
    ident = proposal.get('orientation_ref')
    row = next((x for x in actor.get('historical_orientations', [])
                if x.get('id') == ident and x.get('actor') == actor['id']), None)
    if row is None:
        raise ValueError('HISTORICAL_FOREIGN_OR_UNKNOWN_ORIENTATION')
    if row['origin_event'] == event_ref or any(
            r['event'] == event_ref for r in row['revisions']):
        raise ValueError('HISTORICAL_SAME_EVENT_REVISION')
    mode = proposal.get('revision_mode')
    if mode not in REVISIONS:
        raise ValueError('HISTORICAL_INVALID_REVISION')
    revision = {'event': event_ref, 'experience_ref': experience['ref'],
                'clock': experience.get('clock'),
                'source': source, 'mode': mode,
                'prior_history_retained': True, 'grade': GRADE}
    if row.get('acquisition')=='LIVED_DIRECTED_MONITORING_PRACTICE' or 'monitoring_revision_basis' in proposal:
        if proposal not in possible_monitoring_changes(actor,experience,event_ref):
            raise ValueError('MONITORING_REVISION_UNQUALIFIED')
        revision['monitoring_revision_basis']=copy(proposal['monitoring_revision_basis'])
    if 'retrospective_repair_revaluation_basis' in proposal:
        hypothesis=proposal.get('interpretive_hypothesis')
        if (type(hypothesis) is not str or not hypothesis.strip() or len(hypothesis)>512
                or {k:v for k,v in proposal.items() if k!='interpretive_hypothesis'}
                    not in possible_retrospective_orientation_revisions(actor,experience,event_ref)):
            raise ValueError('RETROSPECTIVE_REVALUATION_UNQUALIFIED')
        revision['retrospective_repair_revaluation_basis']=copy(
            proposal['retrospective_repair_revaluation_basis'])
        revision['interpretive_hypothesis_not_causal_truth']=hypothesis.strip()
    if 'relief_reconstitution_basis' in proposal:
        if proposal not in possible_relief_reconstitution(actor,experience,event_ref):
            raise ValueError('RELIEF_RECONSTITUTION_UNQUALIFIED')
        revision['relief_reconstitution_basis']=copy(proposal['relief_reconstitution_basis'])
    if 'counterhistory_release_basis' in proposal:
        possibilities = possible_counterhistory_release(actor, experience, event_ref)
        if proposal not in possibilities:
            raise ValueError('COUNTERHISTORY_RELEASE_UNQUALIFIED')
        revision['counterhistory_release_basis'] = copy(
            proposal['counterhistory_release_basis'])
    if 'lived_genesis_basis' in proposal or (
            mode == 'REINSTATE' and
            row.get('acquisition') == 'REPEATED_LIVED_BODY_COURSE'):
        possible = possible_lived_directional_orientation(
            actor, experience, event_ref)
        if len(possible) != 1 or possible[0].get('kind') != (
                'REVISE_HISTORICAL_ORIENTATION'):
            raise ValueError('LIVED_REOPEN_NO_NEW_COMPARABLE_COURSE')
        expected = possible[0]
        for field in ('kind', 'orientation_ref', 'revision_mode',
                      'operation', 'orientation_mode', 'lived_genesis_basis',
                      'perceived_cue_ref'):
            if proposal.get(field) != expected.get(field):
                raise ValueError('LIVED_REOPEN_UNLICENSED_'+field.upper())
        revision['lived_genesis_basis'] = copy(expected['lived_genesis_basis'])
        interpretation = proposal.get('interpretive_hypothesis')
        if (interpretation is not None and
                (type(interpretation) is not str or
                 not interpretation.strip() or len(interpretation) > 512)):
            raise ValueError('LIVED_REOPEN_INVALID_INTERPRETATION')
        revision['interpretive_hypothesis_not_causal_truth'] = interpretation
    row['revisions'].append(revision)
    return {'kind': 'REVISE_HISTORICAL_ORIENTATION', 'ref': ident,
            'revision': mode, 'status': 'PROVISIONAL', 'grade': GRADE}


def _received_history_source(path,episode,source):
    if type(source) is not dict:return False
    if source.get('kind')=='ACTOR_RECEIVED_SIGNAL':
        cue=source.get('ref')
        return (type(cue) is str and cue in path.get('received_cue_refs',[])
                and cue in episode.get('received_sign_refs',[]))
    return (source.get('kind')=='ACTOR_FELT_OPERATION'
            and source.get('operation')==episode.get('actor_felt_attempt'))


def _historical_pressure_source(actor,row,location,operation,clock):
    """Reconstitute the particular earlier source at its historical cutoff.

    No current operation, motive or receipt is inferred from a matching label.
    Specialized directed/conditional/body-course orientations retain their
    separate context owners; this route only uses ordinary practical ones.
    """
    from .historical_formation import _receiving_exercise
    from .expectation_afterlife import _lived_receipt
    aid=actor['id'];origin=row.get('origin_clock')
    if (row.get('actor')!=aid or row.get('acquisition')!='LIVED_SOURCEFREE_PRACTICAL_ORIENTATION'
            or row.get('location')!=location or row.get('operation')!=operation
            or type(row.get('orientation_mode')) is not str or row['orientation_mode'] not in MODES or type(origin) is not int
            or type(clock) is not int or origin>clock
            or row.get('id')!=stable_id('historical_orientation',{
                'actor':aid,'event':row.get('origin_event'),'operation':operation})):return None
    first=_receiving_exercise(actor,row.get('origin_event'),row.get('origin_experience_ref'))
    receipt=_lived_receipt(actor,row.get('origin_event'),row.get('origin_experience_ref'))
    if (not first or not receipt or first['clock']!=origin or first.get('location')!=location
            or first.get('actor_felt_attempt')!=operation or not _received_history_source(*receipt,row.get('source'))):return None
    prefix=[];last=origin
    for rev in row.get('revisions',[]):
        if type(rev) is not dict or type(rev.get('clock')) is not int or rev['clock']<=last:return None
        last=rev['clock']
        if last>clock:continue
        if (type(rev.get('mode')) is not str or rev['mode'] not in REVISIONS or any(k in rev for k in (
                'counterhistory_release_basis','retrospective_repair_revaluation_basis',
                'lived_genesis_basis','monitoring_revision_basis'))):return None
        witness=_lived_receipt(actor,rev.get('event'),rev.get('experience_ref'))
        if (not witness or witness[1]['clock']!=last
                or not _received_history_source(*witness,rev.get('source'))):return None
        prefix.append({'revision':copy(rev),'path_digest':digest(witness[0]),
                       'episode_digest':digest(witness[1])})
    modes=_polarities({**row,'revisions':[x['revision'] for x in prefix]})
    if not modes:return None
    return {'orientation_ref':row['id'],'orientation_constitution_digest':_constituted_record_digest(row),
        'orientation_origin_event':row['origin_event'],'orientation_origin_episode_digest':digest(first),
        'orientation_origin_path_digest':digest(receipt[0]),'revision_count':len(prefix),
        'revision_source_digest':digest(prefix),'polarities':modes}


def freeze_historical_pressure_context(actor,prior,experience,event_ref):
    """Conserve actual pre-event co-recruitment, explicitly NOT causal use.

    A later self-understanding can relate two situations of the same person
    without claiming that any of the co-present pressures caused their acts.
    Only actor-elected performed activity receives this analytic receipt.
    """
    selection=experience.get('own_practical_selection') or {}
    aid=actor['id'];op=experience.get('own_action');loc=experience.get('location')
    before=prior.get('clock');now=experience.get('clock')
    if (experience.get('actor')!=aid or experience.get('participated') is not True
            or experience.get('status')!='PERFORMED' or selection.get('actor')!=aid
            or selection.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
            or selection.get('possible_end_trial') is not None
            or type(selection.get('option_id')) is not str or not selection['option_id']
            or type(before) is not int or type(now) is not int or before>=now
            or selection.get('as_of_clock')!=before or type(event_ref) is not str
            or type(experience.get('ref')) is not str or type(loc) is not str or prior.get('location')!=loc
            or type(op) is not str or op not in ACTIONS):return None
    request=selection.get('world_request')
    if type(request) is not dict or request.get('operation')!=op:return None
    rows=[]
    for row in actor.get('historical_orientations',[]):
        if row.get('operation')!=op or row.get('location')!=loc:continue
        found=[c for c in prior.get('currents',[]) if c.get('kind')=='HISTORICALLY_RECRUITED_PRE_CUE_PRESSURE'
            and c.get('source_family')=='NONDECLARATIVE_PRACTICE' and c.get('ref')==row.get('id')
            and c.get('action')==op and c.get('origin_event')==row.get('origin_event')]
        if not found:continue
        b=_historical_pressure_source(actor,row,loc,op,before)
        if b and sorted(c.get('polarity') for c in found)==b['polarities']:rows.append(b)
    if not rows or len({b['orientation_ref'] for b in rows})!=len(rows):return None
    b={'actor':aid,'event_ref':event_ref,'experience_ref':experience['ref'],'as_of_clock':before,
        'experienced_clock':now,'location':loc,'operation':op,'option_ref':selection['option_id'],
        'co_recruited_orientations':sorted(rows,key=lambda x:x['orientation_ref']),
        'not_causal_selection_or_conscious_self_knowledge':True}
    return {'id':stable_id('historical_pressure_context',b),**b}


def _received_pressure_social_field(actor,path,ep):
    """Exact personally sensed company, not objective solitude or shared activity.

    Older incomplete receipts remain usable for the existing place contrast,
    never as evidence of an empty perceived social field.
    """
    signs=path.get('lived_affect_signs_analytic_only')
    sources=ep.get('personally_perceived_sign_sources')
    refs=path.get('received_cue_refs');ep_refs=ep.get('received_sign_refs')
    if any(type(x) is not list for x in (signs,sources,refs,ep_refs)):return None
    if not refs or any(type(x) is not str or not x for x in refs+ep_refs):return None
    if len(refs)!=len(set(refs)) or len(ep_refs)!=len(set(ep_refs)) or set(refs)!=set(ep_refs):return None
    if any(type(x) is not dict for x in signs+sources):return None
    a=[(x.get('ref'),x.get('kind'),x.get('source_actor')) for x in signs]
    b=[(x.get('cue_ref'),x.get('kind'),x.get('source_actor')) for x in sources]
    if any(type(x[0]) is not str or not x[0] or type(x[1]) is not str for x in a+b):return None
    if len(a)!=len(refs) or len(b)!=len(refs) or {x[0] for x in a}!=set(refs) or {x[0] for x in b}!=set(refs):return None
    by_ref={x[0]:x[1:] for x in b}
    if any(by_ref[x[0]]!=x[1:] for x in a):return None
    company=[x for x in a if x[1]=='coactor_present']
    if any(type(x[2]) is not str or not x[2] or x[2]==actor['id'] for x in company):return None
    return {'perceived_other_refs':sorted({x[2] for x in company}),
            'personally_received_presence_sign_refs':sorted(x[0] for x in company),
            'not_objective_solitude_or_joint_activity':True}


def _qualified_pressure_contexts(actor,path,*,include_social=False):
    from .historical_formation import _receiving_exercise
    r=path.get('historical_pressure_context_analytic_only')
    if type(r) is not dict or r.get('actor')!=actor['id']:return []
    ev=r.get('event_ref');ex=r.get('experience_ref');op=r.get('operation');loc=r.get('location')
    before=r.get('as_of_clock');clock=r.get('experienced_clock')
    if (type(ev) is not str or type(ex) is not str or type(loc) is not str
            or type(op) is not str or op not in ACTIONS or type(before) is not int
            or type(clock) is not int or before>=clock or path.get('event')!=ev
            or path.get('experience_ref')!=ex or path.get('own_action')!=op
            or path.get('practical_option_ref')!=r.get('option_ref')
            or r.get('not_causal_selection_or_conscious_self_knowledge') is not True
            or r.get('id')!=stable_id('historical_pressure_context',{k:v for k,v in r.items() if k!='id'})):return []
    ep=_receiving_exercise(actor,ev,ex)
    if (not ep or ep['clock']!=clock or ep.get('location')!=loc
            or ep.get('actor_felt_attempt')!=op or ep.get('selected_practical_option_ref')!=r.get('option_ref')):return []
    rows=r.get('co_recruited_orientations')
    if (type(rows) is not list or any(type(b) is not dict or type(b.get('orientation_ref')) is not str for b in rows)
            or len({b['orientation_ref'] for b in rows})!=len(rows)):return []
    social=_received_pressure_social_field(actor,path,ep) if include_social else None
    if include_social and social is None:return []
    out=[]
    for b in rows:
        origin=_one_row([q for q in actor.get('historical_orientations',[]) if q.get('id')==b['orientation_ref']])
        if origin and _historical_pressure_source(actor,origin,loc,op,before)==b:
            out.append({'receipt_ref':r['id'],'receipt_digest':digest(r),'event_ref':ev,'experience_ref':ex,
                'episode_ref':ep['id'],'episode_digest':digest(ep),'clock':clock,'location':loc,
                'operation':op,'particular_pressure':copy(b),
                **({'received_social_field':copy(social)} if include_social else {})})
    return out


def _cross_context_self_basis(actor,prior,current):
    if prior['clock']>=current['clock'] or prior['event_ref']==current['event_ref']:return None
    same_site=prior['location']==current['location']
    if same_site:
        a=prior.get('received_social_field');z=current.get('received_social_field')
        if (not isinstance(a,dict) or not isinstance(z,dict) or prior['operation']!=current['operation']
                or a.get('perceived_other_refs')==z.get('perceived_other_refs')):return None
    elif ('received_social_field' in prior or 'received_social_field' in current
            or prior['particular_pressure']['orientation_ref']==current['particular_pressure']['orientation_ref']):return None
    b={'actor':actor['id'],'earlier_context':copy(prior),'receiving_context':copy(current),
        **({'same_place_distinct_perceived_company':True} if same_site else {}),
        'not_shared_motive_or_global_self_trait':True}
    return {'id':stable_id('cross_context_operative_self_basis',b),**b}


def possible_cross_context_self_organizations(actor,experience,event_ref):
    if (actor.get('id')!=experience.get('actor') or actor.get('body',{}).get('language',0)<.25
            or experience.get('status')!='PERFORMED' or experience.get('participated') is not True
            or (experience.get('own_practical_selection') or {}).get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'):return []
    paths=actor.get('evidence_paths',[])
    path=_one_row([p for p in paths if p.get('event')==event_ref and p.get('experience_ref')==experience.get('ref')])
    if not path:return []
    now=_qualified_pressure_contexts(actor,path)
    if not now:return []
    # The proposal budget must not be consumed by repetition in today's
    # setting. Keep distinct earlier pressure states; full history remains
    # intact and already acquired self-standing has no proposal horizon.
    earlier=[p for p in paths if type(p.get('historical_pressure_context_analytic_only')) is dict
             and p['historical_pressure_context_analytic_only'].get('location')!=now[0]['location']][-32:]
    out=[];seen=set()
    for p in reversed(earlier):
        for a in _qualified_pressure_contexts(actor,p):
            for b in now:
                basis=_cross_context_self_basis(actor,a,b)
                if not basis:continue
                x=a['particular_pressure'];y=b['particular_pressure']
                key=(x['orientation_ref'],x['revision_source_digest'],y['orientation_ref'],y['revision_source_digest'])
                if key in seen:continue
                seen.add(key);out.append(basis)
                if len(out)>=8:return out
    # Preserve every existing place contrast and its exact basis shape.
    # Spare slots can express a distinct social situation at the same place.
    # Use bounded distinct historical states, not one vote per repeated visit.
    social_now=_qualified_pressure_contexts(actor,path,include_social=True)
    if not social_now:return out
    social_key=lambda c:(tuple(c['received_social_field']['perceived_other_refs']),
                         c['particular_pressure']['orientation_ref'],
                         c['particular_pressure']['revision_source_digest'])
    social_seen=set()
    inspected=0
    for p in reversed(paths):
        context=p.get('historical_pressure_context_analytic_only')
        if (type(context) is not dict or context.get('location')!=now[0]['location']
                or context.get('operation')!=now[0]['operation'] or p is path):continue
        # Cheap discovery only; exact path/episode equality is still required
        # by the qualified reader. Repeated current company must not exhaust
        # the expensive contrast budget before an older different audience.
        signs=p.get('lived_affect_signs_analytic_only')
        if type(signs) is not list or any(type(x) is not dict for x in signs):continue
        company=sorted({x['source_actor'] for x in signs
            if x.get('kind')=='coactor_present' and type(x.get('source_actor')) is str})
        if company==social_now[0]['received_social_field']['perceived_other_refs']:continue
        if inspected>=32:break
        inspected+=1
        for a in _qualified_pressure_contexts(actor,p,include_social=True):
            for b in social_now:
                basis=_cross_context_self_basis(actor,a,b)
                if not basis:continue
                key=(social_key(a),social_key(b))
                if key in social_seen:continue
                social_seen.add(key);out.append(basis)
                if len(out)>=8:return out
    return out


def _cross_context_self_standing(actor,row):
    b=row.get('cross_context_self_basis')
    if type(b) is not dict or b.get('actor')!=actor['id'] or row.get('actor')!=actor['id']:return False
    claim=row.get('claim')
    if (type(claim) is not str or not claim.strip() or len(claim)>512
            or type(row.get('orientation_mode')) is not str or row['orientation_mode'] not in MODES
            or row.get('id')!=stable_id('cross_context_operative_self',{
                'actor':actor['id'],'basis':b.get('id')})):return False
    contexts=[]
    for key in ('earlier_context','receiving_context'):
        c=b.get(key)
        if type(c) is not dict:return False
        path=_one_row([p for p in actor.get('evidence_paths',[]) if p.get('event')==c.get('event_ref')
                     and p.get('experience_ref')==c.get('experience_ref')])
        if not path or c not in _qualified_pressure_contexts(actor,path,
                include_social='received_social_field' in c):return False
        contexts.append(c)
    a,z=contexts
    return (_cross_context_self_basis(actor,a,z)==b and row.get('operation')==z['operation']
            and row.get('location')==z['location'] and row.get('origin_event')==z['event_ref']
            and row.get('origin_experience_ref')==z['experience_ref']
            and row.get('source_orientation_ref')==z['particular_pressure']['orientation_ref']
            and row.get('source_event')==z['particular_pressure']['orientation_origin_event'])


def _acquire_cross_context_self(actor,experience,event_ref,proposal):
    b=proposal.get('cross_context_self_basis');claim=proposal.get('claim');mode=proposal.get('orientation_mode')
    if (type(b) is not dict or b not in possible_cross_context_self_organizations(actor,experience,event_ref)
            or type(claim) is not str or not claim.strip() or len(claim)>512 or type(mode) is not str or mode not in MODES
            or set(proposal)-{'kind','operative_action','operation','claim','orientation_mode','cross_context_self_basis'}):
        raise ValueError('CROSS_CONTEXT_SELF_NOT_QUALIFIED')
    z=b['receiving_context'];op=z['operation']
    if proposal.get('operation')!=op or proposal.get('operative_action')!=op or not eligible(actor['body'],op)[0]:
        raise ValueError('CROSS_CONTEXT_SELF_WRONG_OPERATION')
    ident=stable_id('cross_context_operative_self',{'actor':actor['id'],'basis':b['id']})
    rows=actor.setdefault('self_model',{}).setdefault('operative',[])
    if any(x.get('id')==ident for x in rows):raise ValueError('SELF_ORGANIZATION_DUPLICATE')
    row={'id':ident,'actor':actor['id'],'claim':claim.strip(),'orientation_mode':mode,'operation':op,
        'location':z['location'],'origin_event':event_ref,'origin_experience_ref':experience['ref'],
        'source_orientation_ref':z['particular_pressure']['orientation_ref'],
        'source_event':z['particular_pressure']['orientation_origin_event'],'cross_context_self_basis':copy(b),
        'revisions':[],'not_an_objectively_true_personality':True,'not_an_omnipotent_executive':True,'grade':GRADE}
    if not _cross_context_self_standing(actor,row):raise ValueError('CROSS_CONTEXT_SELF_NOT_STANDING')
    rows.append(row)
    return {'kind':'ACTOR_SELF_MODEL','ref':ident,'status':'OPERATIVE_HISTORICALLY_CONDITIONED_HYPOTHESIS','grade':GRADE}


def acquire_operative_self(actor, experience, event_ref, proposal):
    """A learned self-account can become a practice only via an owned precedent."""
    _actor_event(actor, experience, event_ref)
    if actor['body']['language'] < .25:
        raise ValueError('NO_REFLECTIVE_SELF_MODEL_CAPACITY')
    if 'cross_context_self_basis' in proposal:return _acquire_cross_context_self(actor,experience,event_ref,proposal)
    action = _action(actor, proposal)
    source_id = proposal.get('source_orientation_ref')
    source = next((x for x in actor.get('historical_orientations', [])
                   if x.get('id') == source_id and x.get('actor') == actor['id']
                   and x.get('operation') == action), None)
    if source is None or source['origin_event'] == event_ref:
        raise ValueError('SELF_ORGANIZATION_NO_PRIOR_LIVED_ORIENTATION')
    if (experience.get('participated') is not True or
            experience.get('own_action') != action or
            (experience.get('felt_enactment') or {}).get(
                'attempted_operation') != action):
        raise ValueError('SELF_ORGANIZATION_NO_EXERCISED_SELF_PRACTICE')
    claim = proposal.get('claim')
    if type(claim) is not str or not claim.strip() or len(claim) > 512:
        raise ValueError('SELF_ORGANIZATION_INVALID_HYPOTHESIS')
    polarity = proposal.get('orientation_mode')
    if polarity not in MODES:
        raise ValueError('SELF_ORGANIZATION_INVALID_ORIENTATION')
    ident = stable_id('operative_self', {'actor': actor['id'],
        'source': source_id, 'later_event': event_ref, 'operation': action})
    rows = actor.setdefault('self_model', {}).setdefault('operative', [])
    if any(r.get('id') == ident for r in rows):
        raise ValueError('SELF_ORGANIZATION_DUPLICATE')
    record = {
        'id': ident, 'actor': actor['id'], 'claim': claim.strip(),
        'source_orientation_ref': source_id, 'origin_event': event_ref,
        'origin_experience_ref': experience['ref'], 'operation': action,
        'orientation_mode': polarity, 'location': experience.get(
            'location', actor.get('location')), 'revisions': [],
        'source_event': source['origin_event'],
        'not_an_objectively_true_personality': True,
        'not_an_omnipotent_executive': True,
        'grade': GRADE,
    }
    rows.append(record)
    return {'kind': 'ACTOR_SELF_MODEL', 'ref': ident,
            'status': 'OPERATIVE_HISTORICALLY_CONDITIONED_HYPOTHESIS',
            'grade': GRADE}


def _one_row(rows):
    return rows[0] if len(rows)==1 else None


def _constituted_record_digest(row):
    # Later changes in efficacy are not changes in historical derivation.
    return digest({k:v for k,v in row.items() if k!='revisions'})


def _related_self_relief_basis(actor, self_ref, relief):
    """Re-read actual actor-local ancestry, never a causal self-account.

    Bounded to a separately exercised self-organization derived from a
    recurrent work orientation, actual unfinished work and own funded relief.
    No automatic transfer of efficacy from origin to descendant or the reverse.
    """
    from .historical_formation import _receiving_exercise
    from .expectation_afterlife import _lived_receipt
    aid=actor['id'];site=relief.get('location')
    if (relief.get('actor')!=aid or not isinstance(site,str)
            or relief.get('not_proof_of_independence_or_controller_intent') is not True):return None
    origin=_one_row([r for r in actor.get('historical_orientations',[]) if r.get('id')==relief.get('orientation_ref') and r.get('actor')==aid])
    sf=_one_row([r for r in actor.get('self_model',{}).get('operative',[]) if r.get('id')==self_ref and r.get('actor')==aid])
    if not origin or not sf:return None
    ground=origin.get('recurrent_livelihood_ground')
    if (not ground or origin.get('operation')!='WORK' or origin.get('orientation_mode')!='APPROACH'
            or origin.get('origin_event')!=relief.get('orientation_origin_event')
            or origin.get('location')!=site or sf.get('location')!=site
            or sf.get('source_orientation_ref')!=origin['id'] or sf.get('source_event')!=origin['origin_event']
            or sf.get('operation')!='WORK' or sf.get('orientation_mode')!='APPROACH'
            or sf['id']!=stable_id('operative_self',{'actor':aid,'source':origin['id'],'later_event':sf['origin_event'],'operation':'WORK'})):return None
    source=_receiving_exercise(actor,origin['origin_event'],origin['origin_experience_ref'])
    derived=_receiving_exercise(actor,sf['origin_event'],sf['origin_experience_ref'])
    current=_receiving_exercise(actor,relief.get('relief_event_ref'),relief.get('relief_experience_ref'))
    if (not source or not derived or not current or any(e.get('location')!=site for e in (source,derived,current))
            or source.get('actor_felt_attempt')!='WORK' or derived.get('actor_felt_attempt')!='WORK'
            or current.get('actor_felt_attempt')!='DRAW_WAGE_RELIEF'
            or not source['clock']<derived['clock']<current['clock'] or origin.get('origin_clock')!=source['clock']):return None
    prior_refs=ground.get('previous_personal_work_exercise_refs');prior_events=ground.get('previous_objective_attempt_refs')
    sign=ground.get('present_received_public_sign_ref')
    if (type(prior_refs) is not list or len(prior_refs)!=2 or len(set(prior_refs))!=2
            or type(prior_events) is not list or len(prior_events)!=2 or len(set(prior_events))!=2
            or sign not in source.get('received_sign_refs',[]) or ground.get('site')!=site
            or ground.get('present_personal_experience_ref')!=source['experience_ref']
            or ground.get('id')!=stable_id('actor_recurrent_work_life',{'actor':aid,'event':origin['origin_event'],'prior':prior_events,'current':sign})):return None
    previous=[]
    for ref,event in zip(prior_refs,prior_events):
        row=_one_row([r for r in actor.get('power_exercises',[]) if r.get('id')==ref and r.get('actor')==aid and r.get('event_ref')==event])
        if (not row or row.get('operation')!='WORK' or row.get('felt_attempt') is not True
                or row.get('attempt_status_analyst_receipt')!='PERFORMED' or row.get('encounter_location')!=site
                or row['id']!=stable_id('power_exercise',{'actor':aid,'world_event':event,'operation':'WORK'})):return None
        ep=_receiving_exercise(actor,event,row.get('experience_ref'))
        if not ep or ep.get('actor_felt_attempt')!='WORK' or ep.get('location')!=site or row.get('event_clock')!=ep['clock']:return None
        previous.append({'ref':ref,'digest':digest(row),'episode_ref':ep['id'],'episode_digest':digest(ep),'clock':ep['clock']})
    if not previous[0]['clock']<previous[1]['clock']<source['clock']:return None
    failed=_one_row([x for x in actor.get('labor_dependency_encounters',[]) if x.get('id')==relief.get('unfinished_work_ref') and x.get('actor')==aid])
    if (not failed or failed.get('location')!=site or failed.get('own_attempted_work')!='WORK'
            or failed.get('world_event_ref')!=relief.get('unfinished_work_event_ref')
            or type(failed.get('clock')) is not int or not source['clock']<failed['clock']<current['clock']
            or failed.get('id')!=stable_id('lived_unfinished_wage_activity',{'actor':aid,'event':failed['world_event_ref'],'cue':failed['received_unfinished_sign_ref']})):return None
    received=_lived_receipt(actor,failed['world_event_ref'],failed['experience_ref'])
    rp=_lived_receipt(actor,current['event_ref'],current['experience_ref'])
    if not received or not rp:return None
    fp,fe=received;cp,ce=rp
    fsign=failed['received_unfinished_sign_ref'];rsign=relief.get('received_relief_sign_ref')
    part=_one_row([x for x in actor.get('participation_history',[]) if x.get('actor')==aid and x.get('event_ref')==failed['world_event_ref'] and x.get('experience_ref')==failed['experience_ref']])
    if (not part or part.get('own_attempted_operation')!='WORK' or part.get('own_status') not in ('PARTIAL','BLOCKED')
            or fe.get('actor_felt_attempt')!='WORK' or fe.get('unfinished_own_activity') is not True or fe['clock']!=failed['clock']
            or fsign not in fp.get('received_cue_refs',[]) or fsign not in fe.get('received_sign_refs',[]) or fsign not in part.get('received_cue_refs',[])
            or rsign not in cp.get('received_cue_refs',[]) or rsign not in ce.get('received_sign_refs',[])
            or {'ref':rsign,'kind':'performed_draw_wage_relief','tags':['draw_wage_relief','real_wage_relief_transferred'],'source_actor':aid} not in cp.get('lived_affect_signs_analytic_only',[])):return None
    return {'actor':aid,'origin_orientation_ref':origin['id'],'origin_constitution_digest':_constituted_record_digest(origin),
            'prior_work_receipts':previous,'origin_episode_ref':source['id'],'origin_episode_digest':digest(source),
            'derived_self_ref':sf['id'],'derived_constitution_digest':_constituted_record_digest(sf),'derived_episode_ref':derived['id'],'derived_episode_digest':digest(derived),
            'current_typed_relief_basis':copy(relief),'unfinished_digest':digest(failed),'unfinished_path_digest':digest(fp),'unfinished_episode_digest':digest(fe),
            'unfinished_participation_digest':digest(part),'relief_path_digest':digest(cp),'relief_episode_digest':digest(ce),
            'not_automatic_propagation_or_causal_self_knowledge':True}


def _recurring_related_self_relief_basis(actor,row,prior,relief):
    """Fresh obstruction after a qualified reentry, not reuse of old hardship.

    The caller must independently qualify the preceding typed prefix. Only a
    flat digest of the previous revision is retained; never nest biographies.
    """
    previous=prior.get('related_self_reentry_basis')
    if not isinstance(previous,dict) or prior.get('mode')!='REINSTATE':return None
    clock=previous.get('current_work_clock')
    if type(clock) is not int or previous.get('self_ref')!=row.get('id'):return None
    failed=_one_row([q for q in actor.get('labor_dependency_encounters',[])
        if q.get('id')==relief.get('unfinished_work_ref') and q.get('actor')==actor['id']])
    if not failed or type(failed.get('clock')) is not int or failed['clock']<=clock:return None
    base=_related_self_relief_basis(actor,row['id'],relief)
    if not base:return None
    return {**base,'prior_related_self_revision_event':prior['event'],
            'prior_related_self_revision_digest':digest(prior)}


def _valid_related_relief_revision(actor,row,rev,previous=None):
    b=rev.get('related_self_relief_basis')
    if not isinstance(b,dict):return False
    relief=b.get('current_typed_relief_basis')
    return (isinstance(relief,dict) and rev.get('mode')=='INHIBIT'
            and rev.get('event')==relief.get('relief_event_ref')
            and rev.get('experience_ref')==relief.get('relief_experience_ref')
            and rev.get('source',{}).get('ref')==relief.get('received_relief_sign_ref')
            and (_related_self_relief_basis(actor,row['id'],relief) if previous is None
                 else _recurring_related_self_relief_basis(actor,row,previous,relief))==b)


def _related_self_reentry_basis(actor,row,prior,event_ref,experience_ref,*,previous=None):
    """One bounded second historical operation on a prior typed inhibition.

    A separately elected performed work episode may occasion optional renewed
    efficacy. It does not prove current freedom, recognition, or a necessity
    to return to an earlier value. Prior history and independent carriers stay.
    """
    from .historical_formation import _receiving_exercise
    from .expectation_afterlife import _lived_receipt
    if not _valid_related_relief_revision(actor,row,prior,previous):return None
    relief=prior['related_self_relief_basis']['current_typed_relief_basis']
    earlier=_receiving_exercise(actor,prior['event'],prior['experience_ref'])
    current=_receiving_exercise(actor,event_ref,experience_ref)
    receipt=_lived_receipt(actor,event_ref,experience_ref)
    if (not earlier or not current or not receipt or current['clock']<=earlier['clock']
            or current.get('actor_felt_attempt')!='WORK'
            or current.get('location')!=relief.get('location')):return None
    path,ep=receipt
    sign=_one_row([q for q in ep.get('personally_perceived_sign_sources',[])
                   if q.get('kind')=='performed_work' and q.get('source_actor')==actor['id']
                   and q.get('cue_ref') in ep.get('received_sign_refs',[])
                   and q.get('cue_ref') in path.get('received_cue_refs',[])])
    if not sign:return None
    return {'actor':actor['id'],'self_ref':row['id'],'location':current['location'],
            'prior_revision_event':prior['event'],'prior_revision_digest':digest(prior),
            'current_work_event':event_ref,'current_work_experience':experience_ref,
            'current_work_clock':ep['clock'],'current_work_episode_ref':ep['id'],
            'current_work_episode_digest':digest(ep),'current_work_path_digest':digest(path),
            'current_work_sign_ref':sign['cue_ref'],
            'not_automatic_reactivation_or_granted_work_permission':True}


def _cross_context_self_revision_basis(actor,row,context,previous=None):
    """A later own local course with a changed historical pressure state.

    The earlier self stays its own acquired object. The current practice
    does not mechanically revise that self, and co-recruitment is not a
    proof of use. Preserve historical state at each actual cutoff.
    """
    if not _cross_context_self_standing(actor,row):return None
    if previous is None:
        prior=row['cross_context_self_basis']['receiving_context']
        predecessor=None
    else:
        pb=previous.get('cross_context_self_revision_basis')
        if type(pb) is not dict:return None
        prior=pb['current_context'];predecessor=digest(previous)
    if (context['clock']<=prior['clock'] or context['event_ref']==prior['event_ref']
            or context['location']!=row['location'] or context['operation']!=row['operation']):return None
    # HB's same-place self is local to the actually received company. A
    # different or unqualified company cannot revise that specific self by
    # importing the place-only M1 basis.
    if row['cross_context_self_basis'].get('same_place_distinct_perceived_company') is True:
        expected=row['cross_context_self_basis']['receiving_context']['received_social_field']['perceived_other_refs']
        if context.get('received_social_field',{}).get('perceived_other_refs')!=expected:return None
    elif 'received_social_field' in context:return None
    p=prior['particular_pressure'];c=context['particular_pressure']
    if (p['orientation_ref']==c['orientation_ref']
            and p['polarities']==c['polarities']):return None
    return {'actor':actor['id'],'self_ref':row['id'],
        'self_constitution_digest':_constituted_record_digest(row),
        'prior_context_digest':digest(prior),'previous_revision_digest':predecessor,
        'current_context':copy(context),'not_causal_self_knowledge_or_automatic_change':True}


def _cross_context_revision_changes(row,prefix,mode):
    before={**row,'revisions':prefix}
    after={**row,'revisions':prefix+[{'mode':mode}]}
    return _polarities(before)!=_polarities(after)


def _qualified_cross_context_self_revisions(actor,row):
    """Typed revisions are chronological source-dependent, generic ones independent."""
    valid=[];typed=[];open_chain=True
    for rev in row.get('revisions',[]):
        b=rev.get('cross_context_self_revision_basis')
        if 'cross_context_self_revision_basis' not in rev:
            valid.append(rev);open_chain=False;continue
        if not open_chain or type(b) is not dict:
            open_chain=False;continue
        context=b.get('current_context')
        if type(context) is not dict:
            open_chain=False;continue
        path=_one_row([p for p in actor.get('evidence_paths',[])
            if p.get('event')==rev.get('event') and p.get('experience_ref')==rev.get('experience_ref')])
        mode=rev.get('mode')
        source=rev.get('source') or {}
        if (not path or context not in _qualified_pressure_contexts(actor,path,
                include_social='received_social_field' in context)
                or type(mode) is not str or mode not in REVISIONS
                or type(source) is not dict or source.get('kind')!='ACTOR_FELT_OPERATION'
                or source.get('operation')!=row['operation']
                or not _cross_context_revision_changes(row,typed,mode)
                or _cross_context_self_revision_basis(actor,row,context,typed[-1] if typed else None)!=b):
            open_chain=False;continue
        typed.append(rev);valid.append(rev)
    return valid


def _possible_cross_context_self_revisions(actor,experience,event_ref):
    if (experience.get('actor')!=actor['id'] or experience.get('participated') is not True
            or experience.get('status')!='PERFORMED'
            or (experience.get('own_practical_selection') or {}).get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'):return []
    path=_one_row([p for p in actor.get('evidence_paths',[])
        if p.get('event')==event_ref and p.get('experience_ref')==experience.get('ref')])
    if not path:return []
    contexts=_qualified_pressure_contexts(actor,path)
    social_contexts=None
    out=[]
    for row in actor.get('self_model',{}).get('operative',[])[-128:]:
        if 'cross_context_self_basis' not in row:continue
        revs=row.get('revisions',[])
        if any('cross_context_self_revision_basis' not in v for v in revs):continue
        if _qualified_cross_context_self_revisions(actor,row)!=revs:continue
        current=contexts
        if row['cross_context_self_basis'].get('same_place_distinct_perceived_company') is True:
            if social_contexts is None:social_contexts=_qualified_pressure_contexts(actor,path,include_social=True)
            current=social_contexts
        for context in current:
            b=_cross_context_self_revision_basis(actor,row,context,revs[-1] if revs else None)
            if not b:continue
            for mode in ('INHIBIT','OPPOSE','REINSTATE'):
                if not _cross_context_revision_changes(row,revs,mode):continue
                out.append({'kind':'REVISE_OPERATIVE_SELF_ORGANIZATION',
                    'self_organization_ref':row['id'],'revision_mode':mode,
                    'cross_context_self_revision_basis':b})
                if len(out)>=8:return out
    return out


def _qualified_self_revisions(actor,row):
    """Read one ordered history. A broken typed edge cannot be jumped.

    A generic independent revision keeps its incumbent standing but does
    not license a later typed recurrence. No raw record is edited or erased.
    """
    if 'cross_context_self_basis' in row:return _qualified_cross_context_self_revisions(actor,row)
    valid=[];prefix=[];open_chain=True
    for rev in row.get('revisions',[]):
        if not isinstance(rev,dict):
            open_chain=False;continue
        relief='related_self_relief_basis' in rev
        reentry='related_self_reentry_basis' in rev
        if not relief and not reentry:
            valid.append(rev);open_chain=False;continue
        if not open_chain or relief==reentry:
            open_chain=False;continue
        if relief:
            previous=prefix[-1] if prefix else None
            ok=(previous is None or previous.get('mode')=='REINSTATE') and _valid_related_relief_revision(actor,row,rev,previous)
        else:
            b=rev.get('related_self_reentry_basis')
            ok=(bool(prefix) and prefix[-1].get('mode')=='INHIBIT'
                and isinstance(b,dict) and rev.get('mode')=='REINSTATE'
                and rev.get('source',{}).get('ref')==b.get('current_work_sign_ref')
                and _related_self_reentry_basis(actor,row,prefix[-1],rev.get('event'),rev.get('experience_ref'),
                    previous=prefix[-2] if len(prefix)>1 else None)==b)
        if not ok:
            open_chain=False;continue
        prefix.append(rev);valid.append(rev)
    return valid


def _complete_related_self_prefix(actor,row):
    raw=row.get('revisions',[])
    return (bool(raw) and all(isinstance(r,dict) and
        (('related_self_relief_basis' in r) != ('related_self_reentry_basis' in r)) for r in raw)
        and _qualified_self_revisions(actor,row)==raw)


def possible_related_self_reconstitutions(actor,experience,event_ref,relief_offers=None):
    # The existing typed relief owner determines the fresh occasion. No new
    # institutional eligibility or sign is inferred by the relation owner.
    out=[]
    for q in (possible_relief_reconstitution(actor,experience,event_ref) if relief_offers is None else relief_offers):
        for sf in actor.get('self_model',{}).get('operative',[])[-128:]:
            if sf.get('revisions') or sf.get('source_orientation_ref')!=q['orientation_ref']:continue
            basis=_related_self_relief_basis(actor,sf['id'],q['relief_reconstitution_basis'])
            if basis:out.append({'kind':'REVISE_OPERATIVE_SELF_ORGANIZATION','self_organization_ref':sf['id'],'revision_mode':'INHIBIT','perceived_cue_ref':q['perceived_cue_ref'],'related_self_relief_basis':basis})
            if len(out)>=8:return out
    # The originating orientation need not be revised again: this is a
    # fresh occasion for its independently constituted operative descendant,
    # including a first self-revision declined at the origin's earlier change.
    if experience.get('own_action')=='DRAW_WAGE_RELIEF':
        for sf in actor.get('self_model',{}).get('operative',[])[-128:]:
            revs=sf.get('revisions',[])
            if revs and (revs[-1].get('mode')!='REINSTATE'
                    or not _complete_related_self_prefix(actor,sf)):continue
            if not revs and any(q['self_organization_ref']==sf['id'] for q in out):continue
            source=sf.get('source_orientation_ref')
            if type(source) is not str:continue
            for q in possible_relief_reconstitution(actor,experience,event_ref,related_self_orientation=source):
                b=(_recurring_related_self_relief_basis(actor,sf,revs[-1],q['relief_reconstitution_basis'])
                   if revs else _related_self_relief_basis(actor,sf['id'],q['relief_reconstitution_basis']))
                if b:out.append({'kind':'REVISE_OPERATIVE_SELF_ORGANIZATION','self_organization_ref':sf['id'],
                    'revision_mode':'INHIBIT','perceived_cue_ref':q['perceived_cue_ref'],'related_self_relief_basis':b})
                if len(out)>=8:return out
    if (experience.get('actor')==actor['id'] and experience.get('own_action')=='WORK'
            and experience.get('status')=='PERFORMED' and experience.get('participated') is True
            and (experience.get('own_practical_selection') or {}).get('status')=='ACTOR_POLICY_PRACTICAL_ATTEMPT'):
        for sf in actor.get('self_model',{}).get('operative',[])[-128:]:
            revs=sf.get('revisions',[])
            if (not revs or revs[-1].get('mode')!='INHIBIT'
                    or not _complete_related_self_prefix(actor,sf)):continue
            b=_related_self_reentry_basis(actor,sf,revs[-1],event_ref,experience['ref'],
                previous=revs[-2] if len(revs)>1 else None)
            if b and any(c.get('id')==b['current_work_sign_ref'] for c in experience.get('perceived_cues',[])):
                out.append({'kind':'REVISE_OPERATIVE_SELF_ORGANIZATION','self_organization_ref':sf['id'],
                            'revision_mode':'REINSTATE','perceived_cue_ref':b['current_work_sign_ref'],
                            'related_self_reentry_basis':b})
            if len(out)>=8:return out
    from .historical_private_self import possible_private_self_reconstitutions,possible_addressed_private_self_reconstitutions
    return (out+_possible_cross_context_self_revisions(actor,experience,event_ref)
            +possible_private_self_reconstitutions(actor,experience,event_ref)
            +possible_addressed_private_self_reconstitutions(actor,experience,event_ref))[:8]


def project_qualified_self_model(actor):
    """Keep the raw historical self and independently grounded revisions.

    A typed relation revision loses current efficacy if its source is absent.
    An unrelated or independently grounded generic revision is not thereby
    removed, and the historical self-account itself is never erased here.
    """
    out=copy(actor.get('self_model',{}))
    if 'operative' in out:
        out['operative']=[row for row in out['operative'] if 'cross_context_self_basis' not in row
                          or _cross_context_self_standing(actor,row)]
    for row in out.get('operative',[]):
        from .historical_private_self import private_self_revision_standing,addressed_private_self_revision_standing
        row['revisions']=copy([rev for rev in _qualified_self_revisions(actor,row)
            if ('private_self_revision_basis' not in rev or private_self_revision_standing(actor,row,rev))
            and ('addressed_private_self_revision_basis' not in rev or addressed_private_self_revision_standing(actor,row,rev))])
    return out


def revise_operative_self(actor, experience, event_ref, proposal, issued_related_self=()):
    _actor_event(actor, experience, event_ref)
    source = _received(experience, proposal)
    ident = proposal.get('self_organization_ref')
    row = next((r for r in actor.get('self_model', {}).get('operative', [])
                if r.get('id') == ident and r.get('actor') == actor['id']), None)
    if row is None:
        raise ValueError('SELF_ORGANIZATION_FOREIGN_OR_UNKNOWN_REF')
    if row['origin_event'] == event_ref or any(
            r['event'] == event_ref for r in row['revisions']):
        raise ValueError('SELF_ORGANIZATION_SAME_EVENT_REVISION')
    mode = proposal.get('revision_mode')
    if mode not in REVISIONS:
        raise ValueError('SELF_ORGANIZATION_INVALID_REVISION')
    revision={'event': event_ref, 'experience_ref': experience['ref'],
              'mode': mode, 'source': source,'previous_claim_not_erased': True, 'grade': GRADE}
    if 'cross_context_self_revision_basis' in proposal:
        if (proposal not in issued_related_self
                or set(proposal)!={'kind','self_organization_ref','revision_mode','cross_context_self_revision_basis'}
                or proposal not in _possible_cross_context_self_revisions(actor,experience,event_ref)):
            raise ValueError('CROSS_CONTEXT_SELF_REVISION_UNQUALIFIED')
        revision['cross_context_self_revision_basis']=copy(proposal['cross_context_self_revision_basis'])
    from .historical_private_self import selected_private_self_object
    if selected_private_self_object(experience,ident) and 'private_self_revision_basis' not in proposal:
        raise ValueError('PRIVATE_SELF_REVISION_REQUIRES_QUALIFIED_COMPARISON')
    if 'private_self_revision_basis' in proposal:
        from .historical_private_self import possible_private_self_reconstitutions
        if (proposal not in issued_related_self
                or set(proposal)!={'kind','self_organization_ref','revision_mode','private_self_revision_basis'}
                or proposal not in possible_private_self_reconstitutions(actor,experience,event_ref)):
            raise ValueError('PRIVATE_SELF_REVISION_UNQUALIFIED')
        revision['private_self_revision_basis']=copy(proposal['private_self_revision_basis'])
    if 'addressed_private_self_revision_basis' in proposal:
        from .historical_private_self import possible_addressed_private_self_reconstitutions
        if (proposal not in issued_related_self or set(proposal)!={'kind','self_organization_ref','revision_mode',
                'perceived_cue_ref','addressed_private_self_revision_basis'}
                or proposal not in possible_addressed_private_self_reconstitutions(actor,experience,event_ref)):
            raise ValueError('ADDRESSED_PRIVATE_SELF_REVISION_UNQUALIFIED')
        revision['addressed_private_self_revision_basis']=copy(proposal['addressed_private_self_revision_basis'])
    if 'related_self_relief_basis' in proposal:
        b=proposal['related_self_relief_basis'];relief=b.get('current_typed_relief_basis',{}) if isinstance(b,dict) else {}
        prior=row.get('revisions',[])
        if (proposal not in issued_related_self or set(proposal)!={'kind','self_organization_ref','revision_mode','perceived_cue_ref','related_self_relief_basis'}
                or mode!='INHIBIT' or (prior and (prior[-1].get('mode')!='REINSTATE'
                    or not _complete_related_self_prefix(actor,row))) or relief.get('relief_event_ref')!=event_ref
                or relief.get('relief_experience_ref')!=experience['ref'] or proposal['perceived_cue_ref']!=relief.get('received_relief_sign_ref')
                or not b or (_related_self_relief_basis(actor,ident,relief) if not prior else
                    _recurring_related_self_relief_basis(actor,row,prior[-1],relief))!=b):raise ValueError('RELATED_SELF_RELIEF_REVISION_UNQUALIFIED')
        revision['related_self_relief_basis']=copy(b)
    if 'related_self_reentry_basis' in proposal:
        b=proposal['related_self_reentry_basis'];prior=row.get('revisions',[])
        if (proposal not in issued_related_self or set(proposal)!={'kind','self_organization_ref','revision_mode','perceived_cue_ref','related_self_reentry_basis'}
                or mode!='REINSTATE' or not prior or prior[-1].get('mode')!='INHIBIT'
                or not _complete_related_self_prefix(actor,row) or not isinstance(b,dict)
                or proposal['perceived_cue_ref']!=b.get('current_work_sign_ref')
                or _related_self_reentry_basis(actor,row,prior[-1],event_ref,experience['ref'],
                    previous=prior[-2] if len(prior)>1 else None)!=b):
            raise ValueError('RELATED_SELF_REENTRY_UNQUALIFIED')
        revision['related_self_reentry_basis']=copy(b)
    row['revisions'].append(revision)
    return {'kind': 'REVISE_OPERATIVE_SELF_ORGANIZATION', 'ref': ident,
            'revision': mode, 'grade': GRADE}


def _polarities(row, field=None):
    mode = row['orientation_mode']
    live = set(MODES - {'AMBIVALENT'}) if mode == 'AMBIVALENT' else {mode}
    for revision in row.get('revisions', []):
        if revision['mode'] == 'INHIBIT':
            basis = (revision.get('counterhistory_release_basis') or
                     revision.get('retrospective_repair_revaluation_basis'))
            # Repeated-course forms already recruit only in this field.
            # Earlier R19 orientations may be site-wide; do not globalize
            # counterhistory experienced in one particular social field.
            if (basis is None or row.get('acquisition') == 'REPEATED_LIVED_BODY_COURSE'
                    or (field is not None and list(field) == basis['coexperienced_other_refs'])):
                live = set()
        elif revision['mode'] == 'REINSTATE':
            live = set(MODES - {'AMBIVALENT'}) if mode == 'AMBIVALENT' else {mode}
        elif revision['mode'] == 'OPPOSE':
            live = {'APPROACH', 'WITHHOLD'}
    return sorted(live)


def pre_cue_pressures(constitution, access):
    """Actor-owned history recruits BEFORE matching any present cue category.

    Site-specific participation is a weak sourcefree practical premise, not a
    universal drive law. An unrecognized present sign and no sign at all may
    leave this historical pressure active. No world action is created here.
    """
    if constitution.actor != access.actor:
        raise ValueError('HISTORICAL_CONSTITUTION_ACTOR_MISMATCH')
    currents = []
    seen = set()
    readset = []
    origins = {r.get('id'): r for r in
               getattr(constitution, 'historical_orientations', [])
               if type(r) is dict and type(r.get('id')) is str}
    sources = [(r, 'NONDECLARATIVE_PRACTICE') for r in
               getattr(constitution, 'historical_orientations', [])]
    sources += [(r, 'ACQUIRED_SELF_ORGANIZATION') for r in
                constitution.self_model.get('operative', [])]
    for row, family in sources:
        if type(row) is not dict or row.get('actor') != constitution.actor:
            continue
        if row.get('location') != access.location:
            continue
        contextual_company=False
        if family=='ACQUIRED_SELF_ORGANIZATION':
            basis=row.get('cross_context_self_basis') or {}
            if basis.get('same_place_distinct_perceived_company') is True:
                contextual_company=True
                expected=basis.get('receiving_context',{}).get('received_social_field',{}).get('perceived_other_refs')
                perceived=sorted({c['source_actor'] for c in access.cues
                    if type(c) is dict and c.get('kind')=='coactor_present'
                    and type(c.get('source_actor')) is str and c['source_actor']!=constitution.actor})
                if type(expected) is not list or perceived!=expected:continue
        if row.get('acquisition')=='LIVED_DIRECTED_MONITORING_PRACTICE':
            # Attention owner alone consumes this particular orientation.
            # It is not a general motive to ORIENT.
            continue
        if row.get('acquisition')=='LIVED_SELF_AFFECT_MEDIATION':
            # Only the separately active and qualified affect can solicit it.
            continue
        if row.get('acquisition')=='LIVED_CONTRADICTORY_PROJECT_COURSE':
            # Specific practical alternatives, not every occurrence of the
            # physical operation, consume this form of historical pressure.
            continue
        if row.get('acquisition') == 'REPEATED_LIVED_BODY_COURSE':
            # R29: pre-symbolic source context, not a current motive cue.
            # Do not recruit an orientation learned amid one specific
            # social field simply because the action/site repeats amid
            # a different constellation of independently acting people.
            active_others={
                c.get('source_actor') for c in access.cues
                if type(c) is dict and c.get('kind')=='coactor_present'
                and type(c.get('source_actor')) is str}
            expected_others = set(row.get('coexperienced_other_refs',[]))
            if active_others != expected_others:
                continue
        if row.get('operation') not in ACTIONS:
            continue
        # Do not grant capability from psyche, self-belief, or source event.
        allowed, _ = eligible(constitution.body, row['operation'])
        if not allowed:
            continue
        source_id = row.get('id')
        if type(source_id) is not str or source_id in seen:
            continue
        seen.add(source_id)
        readset.append(source_id)
        current_field = tuple(sorted({c.get('source_actor') for c in access.cues
            if c.get('kind') == 'coactor_present' and type(c.get('source_actor')) is str}))
        for polarity in _polarities(row, current_field):
            currents.append({
                'kind': 'HISTORICALLY_RECRUITED_PRE_CUE_PRESSURE',
                'source_family': family, 'ref': source_id,
                'action': row['operation'], 'polarity': polarity,
                'origin_event': row['origin_event'],
                'source_modality': (row.get('source',{}).get('modality') or
                    origins.get(row.get('source_orientation_ref'),{}).get(
                        'source',{}).get('modality')),
                'source_self_claim_not_causal_truth': family == 'ACQUIRED_SELF_ORGANIZATION',
                'not_conscious_intent': True, 'not_a_new_project': True,
                'no_present_cue_required': not contextual_company,
                **({'qualified_perceived_company_context':True} if contextual_company else {}),
                'grade': GRADE,
            })
    return {'currents': currents, 'readset': readset, 'grade': GRADE}


def possible_dependency_ambivalence(actor,experience,event_ref):
    """A renewed conditional means can remain practically available while
    its actually lived history solicits opposed orientations to using it.

    The historical evidence is actor-owned material/participatory history,
    not a diagnosis of emotion, the Other's intention or a universal law.
    """
    aid=actor.get('id'); clock=experience.get('clock')
    sel=experience.get('own_practical_selection') or {}
    req=sel.get('world_request') or {}
    other=req.get('addressed_party_ref')
    refs=sel.get('selected_project_refs')
    if (experience.get('actor')!=aid or type(clock) is not int
            or experience.get('own_action')!='SIGNAL'
            or experience.get('status') not in ('PARTIAL','BLOCKED')
            or experience.get('participated') is not True
            or sel.get('actor')!=aid
            or sel.get('status')!='ACTOR_POLICY_PRACTICAL_ATTEMPT'
            or req.get('operation')!='SIGNAL' or type(other) is not str
            or type(refs) is not list or len(refs)!=1
            or type(sel.get('option_id')) is not str
            or sel.get('possible_end_trial') is not None
            or not eligible(actor['body'],'SIGNAL')[0]):return []
    ps=[p for p in actor.get('projects',[]) if p.get('id')==refs[0]]
    if len(ps)!=1:return []
    p=ps[0]; bound=p.get('dependency_conditional_means',{}).get('SIGNAL')
    if (not bound or p.get('status')!='active'
            or bound.get('status','ACTIVE')!='ACTIVE'
            or bound.get('counterpart_ref')!=other
            or bound.get('location')!=experience.get('location')):return []
    history=bound.get('revision_history',[])
    if len(history)<2:return []
    suspension,reopening=history[-2:]
    if (suspension.get('new_status')!='SUSPENDED'
            or reopening.get('new_status')!='ACTIVE'
            or suspension.get('basis',{}).get('mode')!='SUSPEND'
            or reopening.get('basis',{}).get('mode')!='REOPEN'
            or reopening.get('basis',{}).get('previous_revision_event_ref')!=suspension.get('event_ref')):return []
    episodes=actor.get('lived_genesis_episodes',[])
    parts=actor.get('participation_history',[])
    def one(eid,eref=None):
        found=[e for e in episodes if e.get('actor')==aid
               and e.get('location')==bound['location']
               and e.get('actor_felt_attempt')=='SIGNAL'
               and e.get('selected_addressed_party_ref')==other
               and e.get('selection_source')=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
               and (eid is None or e.get('id')==eid)
               and (eref is None or e.get('event_ref')==eref)]
        return found[0] if len(found)==1 else None
    def witnessed(e,part_ref=None):
        found=[x for x in parts if x.get('actor')==aid
               and x.get('event_ref')==e['event_ref']
               and x.get('experience_ref')==e['experience_ref']
               and x.get('own_attempted_operation')=='SIGNAL'
               and (part_ref is None or x.get('id')==part_ref)]
        return found[0] if len(found)==1 else None
    histories=[]
    for revision,positive in ((suspension,False),(reopening,True)):
        basis=revision['basis']; ers=basis.get('episode_refs',[])
        prs=basis.get('participation_refs',[]); evs=basis.get('event_refs',[])
        if (basis.get('practice_ref')!=bound.get('practice_ref')
                or basis.get('counterpart_ref')!=other
                or basis.get('location')!=bound['location']
                or len(ers)!=2 or len(prs)!=2 or len(evs)!=2
                or revision.get('event_ref')!=evs[-1]):return []
        for er,pr,ev in zip(ers,prs,evs):
            e=one(er,ev)
            if e is None:return []
            x=witnessed(e,pr)
            if x is None:return []
            if positive:
                if (e.get('selected_project_refs')!=[]
                        or e.get('unfinished_own_activity')
                        or not e.get('received_relief',{}).get('nutrition')
                        or not x.get('joint_participation_perceived')
                        or x.get('reciprocated_partner_actor_visible')!=other
                        or x.get('own_status')!='PERFORMED'):return []
            else:
                if (e.get('selected_project_refs')!=[p['id']]
                        or not e.get('unfinished_own_activity')
                        or e.get('received_relief',{}).get('nutrition')
                        or x.get('joint_participation_perceived')
                        or x.get('own_status') not in ('PARTIAL','BLOCKED')):return []
            histories.append(e)
    now=one(None,event_ref)
    if (now is None or now.get('clock')!=clock
            or now.get('experience_ref')!=experience.get('ref')
            or now.get('selected_project_refs')!=refs
            or now.get('selected_practical_option_ref')!=sel['option_id']
            or not now.get('unfinished_own_activity')
            or now.get('received_relief',{}).get('nutrition')):return []
    part=witnessed(now)
    if (part is None or part.get('joint_participation_perceived')
            or part.get('own_status') not in ('PARTIAL','BLOCKED')):return []
    all_rows=histories+[now]
    if any(x['clock']>=y['clock'] for x,y in zip(all_rows,all_rows[1:])):return []
    courses=[c for c in p.get('operational_history',[]) if c.get('event')==event_ref
             and c.get('project')==p['id'] and c.get('operation')=='SIGNAL'
             and c.get('selected_at_actor_attempt') is True
             and c.get('performed_status') in ('PARTIAL','BLOCKED')]
    if len(courses)!=1:return []
    if any(o.get('dependency_ambivalence_basis',{}).get('project_ref')==p['id']
           and o.get('dependency_ambivalence_basis',{}).get('reopening_event_ref')==reopening['event_ref']
           for o in actor.get('historical_orientations',[])):return []
    signs=[c for c in experience.get('perceived_cues',[])
           if c.get('kind')=='performed_signal' and c.get('source_actor')==aid
           and c.get('id') in now.get('received_sign_refs',[])]
    if len(signs)!=1:return []
    basis={'project_ref':p['id'],'practice_ref':bound['practice_ref'],
           'counterpart_ref':other,'location':bound['location'],
           'suspension_event_ref':suspension['event_ref'],
           'reopening_event_ref':reopening['event_ref'],
           'approach_episode_refs':[x['id'] for x in histories[2:]],
           'withhold_episode_refs':[x['id'] for x in histories[:2]]+[now['id']],
           'latest_participation_ref':part['id'],'latest_event_ref':event_ref,
           'not_a_named_emotion_or_future_consent':True}
    return [{'kind':'ACQUIRE_HISTORICAL_ORIENTATION','operation':'SIGNAL',
             'orientation_mode':'AMBIVALENT','perceived_cue_ref':signs[0]['id'],
             'dependency_ambivalence_basis':basis}]


def project_dependency_course_currents(constitution,access,project,operation,binding):
    """Project-specific historical tensions, not a global action veto."""
    if not binding:return []
    out=[]
    for row in getattr(constitution,'historical_orientations',[]):
        if (row.get('actor')!=constitution.actor
                or row.get('acquisition')!='LIVED_CONTRADICTORY_PROJECT_COURSE'
                or row.get('operation')!=operation
                or row.get('location')!=access.location):continue
        basis=row.get('dependency_ambivalence_basis',{})
        if (basis.get('project_ref')!=project['id']
                or basis.get('practice_ref')!=binding.get('practice_ref')
                or basis.get('counterpart_ref')!=binding.get('counterpart_ref')
                or not any(c.get('kind')=='coactor_present'
                           and c.get('source_actor')==basis.get('counterpart_ref')
                           for c in access.cues)):continue
        for polarity in sorted(_polarities(row)):
            out.append({'orientation_ref':row['id'],'polarity':polarity,
                        'project_ref':project['id'],'operation':operation,
                        'counterpart_ref':basis['counterpart_ref'],
                        'origin_event_ref':row['origin_event'],
                        'source_episode_refs':copy(basis[
                            'approach_episode_refs' if polarity=='APPROACH'
                            else 'withhold_episode_refs']),
                        'not_actor_self_knowledge_or_world_outcome':True})
    return out
