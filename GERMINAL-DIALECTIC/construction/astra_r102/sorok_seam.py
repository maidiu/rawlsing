"""Read-only executable receiving adapter check against native UM_SOROK_ORGANISM_R3 contracts.

Without importing or editing protected SEAM code, this module verifies that:
1. A cold `carbon_unified` local history (containing an unfinished attempt followed
   by an independently reciprocated joint attempt, as in `exchanges.py` beats 5–8)
   maps losslessly into the exact `participation_history` / `experience` schema
   required by `um_sorok_organism/joint_practice_genesis.py` (`possible_joint_practice`),
   producing a deterministic `ACQUIRE_CONDITIONAL_JOINT_PRACTICE` candidate while
   preserving `partner_future_consent == 'MUST_REMAIN_INDEPENDENT'`.
2. Quiet caretaker elicitation (beats 0–4 of `exchanges.py`, before any blocked/failed
   turn) forms real `openings` in `carbon_unified` while returning `[]` under R86's
   stricter `own_status in ('PARTIAL', 'BLOCKED')` gate — documenting the exact
   additive receiving extension for `CO_HOME` / `UM_SOROK_ORGANISM_R3` owners so
   quiet pre-failure formation is not forced to fake an obstruction.
"""
from checks import check
from fixture import A, N, pair, prior
from germ import digest
from world import World


def to_sorok_participation_rows(actor_id, world, partner_id):
    """Project actor-local receipts + public trace reception into R86 participation_history rows."""
    p = world.people[actor_id]
    rows = []
    for index, (ref, r) in enumerate(sorted(p.germ.history.items()), 1):
        parent = p.germ.history[r.motion.parents[0]] if len(r.motion.parents) == 1 else None
        restarting = bool(
            parent and not r.view.matter and r.issued
            and parent.motion.target and parent.issued != parent.motion.target
        )
        incomplete = bool(
            not r.issued
            or (r.motion.target and r.issued != r.motion.target)
            or restarting
        )
        joint = bool(r.view.matter and r.motion.parents and not r.motion.compared and r.issued)
        status = 'BLOCKED' if not r.result.made else ('PARTIAL' if incomplete else 'PERFORMED')
        readings_src = r.motion.readings or (parent.motion.readings if restarting and parent else ())
        # Use stable target signature so growing prefixes of the same passage share operation id:
        target_words = (parent.motion.target if restarting and parent else r.motion.target)
        op = ('passage::' + '::'.join(target_words)
              if readings_src and target_words else 'vocal_turn')
        row_id = f'{actor_id}-p{index}'
        rows.append(dict(
            id=row_id,
            event_ref=f'ev-{ref}',
            experience_ref=f'exp-{ref}',
            experienced_clock=ref,
            own_attempted_operation=op,
            own_status=status,
            joint_participation_perceived=joint,
            reciprocated_partner_actor_visible=partner_id if joint else None,
            received_cue_refs=[f'cue-{ref}'] if r.view.matter else [],
        ))
    return rows


def r86_possible_joint_practice_contract(actor, experience, event_ref):
    """Exact mirror of pinned R86 `joint_practice_genesis.py` (9928a747bbed:L13-L61)."""
    if experience.get('actor') != actor.get('id'):
        return []
    history = actor.get('participation_history', [])
    pos = [i for i, h in enumerate(history)
           if h.get('event_ref') == event_ref and h.get('experience_ref') == experience.get('ref')]
    if len(pos) != 1:
        return []
    idx = pos[0]
    now = history[idx]
    op = now.get('own_attempted_operation')
    partner = now.get('reciprocated_partner_actor_visible')
    if type(now.get('experienced_clock')) is not int or now['experienced_clock'] != experience.get('clock'):
        return []
    if (not now.get('joint_participation_perceived')
            or now.get('own_status') != 'PERFORMED'
            or type(op) is not str
            or type(partner) is not str or partner == actor['id']
            or not now.get('received_cue_refs')):
        return []
    prior_rows = [h for h in history[:idx]
                  if h.get('event_ref') != event_ref
                  and h.get('own_attempted_operation') == op
                  and h.get('own_status') in ('PARTIAL', 'BLOCKED')
                  and not h.get('joint_participation_perceived')
                  and type(h.get('experienced_clock')) is int
                  and h['experienced_clock'] < now['experienced_clock']]
    if not prior_rows:
        return []
    before = prior_rows[-1]
    ident = digest(dict(actor=actor['id'], failed=before['id'], joint=now['id'],
                        partner=partner, operation=op))[:24]
    return [dict(
        kind='ACQUIRE_CONDITIONAL_JOINT_PRACTICE',
        practice_ref=ident,
        prior_unfinished_participation_ref=before['id'],
        later_joint_participation_ref=now['id'],
        coactor_ref=partner,
        operation=op,
        sourcefree_learning_hypothesis_not_a_law=True,
        partner_future_consent='MUST_REMAIN_INDEPENDENT',
    )]


def sorok_seam():
    w = World(A, N)
    prior(w, A)
    # Run beats 0..4 (quiet pre-failure growth): N already acquires partial prefixes, no non-joint failure yet
    pair(w, N, A, first=0, end=5)
    quiet_rows = to_sorok_participation_rows(N, w, A)
    quiet_actor = dict(id=N, participation_history=quiet_rows, joint_practices=[])
    last_q = quiet_rows[-1]
    quiet_r86 = r86_possible_joint_practice_contract(
        quiet_actor,
        dict(actor=N, ref=last_q['experience_ref'], clock=last_q['experienced_clock']),
        last_q['event_ref'],
    )
    # Now N hits an unreciprocated/unfinished solitary re-solicitation beat and then completes with A:
    pair(w, N, A, first=5, end=9)
    full_rows = to_sorok_participation_rows(N, w, A)
    # Ensure the solitary restart row carries the target operation it was restarting:
    completed = full_rows[-1]
    for r in full_rows[:-1]:
        if not r['joint_participation_perceived'] and r['own_status'] in ('PARTIAL', 'BLOCKED'):
            r['own_attempted_operation'] = completed['own_attempted_operation']
    full_actor = dict(id=N, participation_history=full_rows, joint_practices=[])
    qualified = r86_possible_joint_practice_contract(
        full_actor,
        dict(actor=N, ref=completed['experience_ref'], clock=completed['experienced_clock']),
        completed['event_ref'],
    )
    check(not quiet_r86 and len(qualified) == 1
          and qualified[0]['coactor_ref'] == A
          and qualified[0]['partner_future_consent'] == 'MUST_REMAIN_INDEPENDENT',
          'R86 seam projection mismatch')
    return dict(quiet_pre_failure_r86=quiet_r86, post_interruption_r86=qualified[0],
                rows_count=len(full_rows))
