"""Historically composed symbolic means on the incumbent form/project owner.

An actually acquired object-reference practice and social vocal coordination,
plus independently exercised vocal activity, can occasion a new personal use
of a public material sign. The semantic construction is a particular end and
meaning, not an inferred word or another person's consent. No second state
owner: the basis is retained on the existing form and project; requalification
uses their actor's native historical receipts.
"""
from .types import copy, stable_id, GRADE
from .organism import eligible
from .social_vocal_development import qualified_ordinary_vocal_ancestry
from .cultural_mediation import qualified_exercised_cultural_sources


def _path(actor, event, experience, cue=None, operation=None):
    rows = [p for p in actor.get('evidence_paths', [])
            if p.get('event') == event and p.get('experience_ref') == experience]
    return (len(rows) == 1 and (cue is None or cue in rows[0].get('received_cue_refs', []))
            and (operation is None or rows[0].get('own_action') == operation))


def performed_episode(actor, episode):
    """Independent settlement, not merely absence of an incomplete flag.

    Match the incumbent participation receipt retained before semantic admission.
    Historical attempts remain available as experiences without granting means.
    """
    rows = [p for p in actor.get('participation_history', [])
            if p.get('actor') == actor['id'] and p.get('event_ref') == episode.get('event_ref')
            and p.get('experience_ref') == episode.get('experience_ref')
            and p.get('own_attempted_operation') == episode.get('actor_felt_attempt')]
    return (len(rows) == 1 and rows[0].get('own_status') == 'PERFORMED'
            and not episode.get('unfinished_own_activity')
            and _path(actor, episode['event_ref'], episode['experience_ref'],
                      operation=episode['actor_felt_attempt']))


def _own_vocal_sources(actor, location, clock):
    for row in actor.get('power_exercises', []):
        if (row.get('actor') != actor['id'] or row.get('operation') != 'SING'
                or row.get('encounter_location') != location
                or row.get('attempt_status_analyst_receipt') != 'PERFORMED'
                or row.get('participation_configuration') != 'NO_PERCEIVED_JOINT_PARTICIPATION'
                or type(row.get('event_clock')) is not int or row['event_clock'] >= clock):
            continue
        eps = [e for e in actor.get('lived_genesis_episodes', [])
               if e.get('event_ref') == row['event_ref'] and e.get('experience_ref') == row['experience_ref']
               and e.get('actor') == actor['id'] and e.get('actor_felt_attempt') == 'SING'
               and e.get('selection_source') == 'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'
               and not e.get('selected_addressed_party_ref') and not e.get('selected_possible_end_trial_ref')]
        if len(eps) == 1 and performed_episode(actor, eps[0]):
            yield row


def _basis_rows(actor, location, clock, object_ref):
    # An earlier independently acquired public reference is distinct from
    # the learner's own later solo vocal use. No age-to-adult target.
    vocal = qualified_ordinary_vocal_ancestry(actor, location, clock)
    solo = list(_own_vocal_sources(actor, location, clock))
    if not vocal or not solo:
        return
    for practice, demo, inquiry in qualified_exercised_cultural_sources(
            actor['id'], clock, actor.get('cultural_reference_practices', []),
            actor.get('cultural_demonstrations', []), actor.get('object_encounters', [])):
        if practice.get('object_ref') != object_ref or practice.get('location') != location:
            continue
        if not (_path(actor, demo['event_ref'], demo['experience_ref'], demo['received_public_sign_ref'])
                and _path(actor, inquiry['event_ref'], inquiry['experience_ref'], inquiry['perceived_cue_ref'], 'INSPECT')):
            continue
        inquiries = [e for e in actor.get('lived_genesis_episodes', [])
                     if e.get('event_ref') == inquiry['event_ref'] and e.get('experience_ref') == inquiry['experience_ref']
                     and e.get('actor_felt_attempt') == 'INSPECT' and e.get('actor') == actor['id']
                     and e.get('selection_source') == 'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE']
        if len(inquiries) != 1 or not performed_episode(actor, inquiries[0]):
            continue
        for v in vocal:
            for s in solo:
                if s['event_clock'] <= v['later_turn']['clock']:
                    continue  # independent exercise of already acquired coordination
                yield {'actor':actor['id'], 'location':location, 'object_ref':object_ref,
                       'operation':'SPEAK', 'cultural_reference_ref':practice['id'],
                       'demonstration_ref':demo['id'], 'inquiry_ref':inquiry['id'],
                       'vocal_coordination_ref':v['practice_ref'], 'solo_exercise_ref':s['id'],
                       'source_event_refs':[demo['event_ref'],inquiry['event_ref'],
                           v['earlier_turn']['event_ref'],v['later_turn']['event_ref'],s['event_ref']],
                       'grade':GRADE}


def symbolic_formation_sources(actor, experience, event_ref):
    """Expose qualified source ingredients, not a menu of meanings or ends."""
    if (experience.get('actor') != actor['id'] or experience.get('own_action') != 'INSPECT'
            or experience.get('status') != 'PERFORMED' or not eligible(actor['body'], 'SPEAK')[0]):
        return []
    sel = experience.get('own_practical_selection') or {}
    if sel.get('status') != 'ACTOR_POLICY_PRACTICAL_ATTEMPT' or sel.get('possible_end_trial'):
        return []
    obj = (sel.get('world_request') or {}).get('material_object_ref')
    if type(obj) is not str:
        return []
    signs = [c for c in experience.get('perceived_cues', [])
             if c.get('kind') == 'performed_inspect' and c.get('source_actor') == actor['id']
             and c.get('material_object_ref') == obj]
    if len(signs) != 1 or not _path(actor, event_ref, experience['ref'], signs[0]['id'], 'INSPECT'):
        return []
    rows = []
    for b in _basis_rows(actor, experience['location'], experience['clock'], obj):
        b.update({'formation_event_ref':event_ref,'formation_experience_ref':experience['ref'],
                  'formation_sign_ref':signs[0]['id'], 'formation_clock':experience['clock'],
                  'not_a_learned_word_or_other_consent':True})
        b['id'] = stable_id('symbolic_means_formation_basis', b)
        rows.append(b)
    # Latest qualified pair first. Bounded working set, full native ancestry
    # retained and exact older basis still requalified on recruitment.
    return rows[-8:]


def qualify_symbolic_means(actor, experience, event_ref, proposal, cue_refs):
    rows = [r for r in symbolic_formation_sources(actor, experience, event_ref)
            if r['id'] == proposal and r['formation_sign_ref'] in cue_refs]
    if len(rows) != 1:
        raise ValueError('H01_SYMBOLIC_MEANS_UNQUALIFIED_SOURCE')
    return rows[0]


def symbolic_basis_available(constitution, access, basis):
    """Recheck current body, actor access, and exact prior owner relations.

    Absence of original partners is not a loss of this acquired organization.
    Absence of the object or loss of source qualification disables the course,
    without erasing its former life. No source records are written here.
    """
    if (type(basis) is not dict or basis.get('actor') != constitution.actor
            or access.actor != constitution.actor or basis.get('location') != access.location
            or type(basis.get('formation_clock')) is not int or basis['formation_clock'] >= access.world_clock
            or not eligible(constitution.body, 'SPEAK')[0]
            or not any(c.get('kind') == 'material_object_present'
                       and c.get('material_object_ref') == basis.get('object_ref') for c in access.cues)):
        return False
    actor = {'id':constitution.actor,'role':constitution.role}
    for name in ('evidence_paths','lived_genesis_episodes','participation_history','power_exercises',
                 'practice_exposures','vocal_turn_experiences','vocal_coordination_practices',
                 'cultural_reference_practices','cultural_demonstrations','object_encounters'):
        actor[name] = getattr(constitution,name,[])
    if (basis.get('id') != stable_id('symbolic_means_formation_basis',
                                    {k:v for k,v in basis.items() if k != 'id'})
            or not _path(actor,basis['formation_event_ref'],basis['formation_experience_ref'],
                         basis['formation_sign_ref'],'INSPECT')):
        return False
    return any(all(basis.get(k)==v for k,v in r.items()) for r in _basis_rows(
        actor, access.location, basis['formation_clock'], basis['object_ref']))
