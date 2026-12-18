"""Black-box and metamorphic challenges to Carbon's actual frozen players.

Pass the extracted carbon_r1 directory. A violated prediction exits 1 even
under -O. Broken setup or unexpected exceptions exit 2. No fixture edits.
"""
import hashlib
import json
import sys
from copy import deepcopy
from dataclasses import asdict, replace
from pathlib import Path

PIN = '3353f8c0b81bb8af6d62abf76cd68fa91f7bc7a7'
BLOBS = {'__init__.py': '613c45e275c05bf1935aee90b0cf9b01baee757d',
         'iceberg.py': '7f993aab82ef95484b241df3059aceaee45f66e5',
         'dunya.py': '526aa734806503d517e65282840f60b75d79bafb',
         'adversarial_courts.py': '23895d2d229d2cb99d55aeeb7d1f1fe55778f533',
         'RESULT_CARBON_R1.json': 'd9711228286fbf6d86fc7fd77868f91f0ad23c3d'}
FILE, BURN = 'FILE_UNREDACTED_RECORD', 'DESTROY_IDENTIFYING_RECORD'
SPLIT = 'LOG_CORROBORATED_FINISH_WITHOUT_COVER_NAMES'


def trace_run(operation, observe):
    previous = sys.getprofile()
    sys.setprofile(observe)
    try:
        return operation()
    finally:
        sys.setprofile(previous)


def run(root):
    root = root.resolve()
    for name, expected in BLOBS.items():
        b = (root / name).read_bytes()
        if hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest() != expected:
            raise ValueError('unexpected Carbon source ' + name)
    sys.path.insert(0, str(root.parent))
    from carbon_r1 import adversarial_courts as c, dunya, iceberg
    for mod in (c, dunya, iceberg):
        if Path(mod.__file__).resolve().parent != root:
            raise ValueError('wrong import path')

    # Observe call boundaries on the unmodified original run. Save only
    # pre-decision copies, apart from the explicitly post-duet state.
    votes, first, t1 = [], {}, []
    def collect(frame, event, result):
        code = frame.f_code
        if event == 'call' and code is dunya.adjudicate_dual_use_record_crisis.__code__:
            d = frame.f_locals
            votes.append(([a.freeze_copy() for a in d['voters']],
                          deepcopy(d['artifact']), deepcopy(d['ledger'])))
        if event == 'call' and code is c.ActorIceberg.evaluate_candidates.__code__:
            d = frame.f_locals
            a, r = d['self'], d['receipt']
            if a.actor_id not in first:
                first[a.actor_id] = (a.freeze_copy(), r, deepcopy(d['candidates']))
            if r.event_id == 'shift_t1_redesign':
                t1.append((a.freeze_copy(), r, deepcopy(d['candidates'])))
        if event == 'return' and code is c.court_1_two_mothers_and_identifiability.__code__:
            first['trained'] = frame.f_locals['post_frozen'].freeze_copy()
    original = trace_run(c.run_all_courts, collect)
    if original != json.loads((root / 'RESULT_CARBON_R1.json').read_bytes()):
        raise ValueError('original suite drift')
    stock = (votes, first, t1)
    control = deepcopy(stock)
    tests = {}
    def check(key, prediction, **seen):
        tests[key] = dict(passed=bool(prediction), **seen)

    # A real hidden-input intervention. Neither a new receipt field nor
    # a hand-supplied next action. Observe the first motor return.
    def duet(offset, masked):
        a = first['trained'].freeze_copy()
        turns = []
        def record(frame, event, result):
            if event == 'call' and frame.f_code is iceberg.CoupledChannel.ingest_turn.__code__:
                turns.append(frame.f_locals['receipt'])
        trace_run(lambda: c.run_duet_history(
            a, channel_id='duet', partner_mode='FIXED_ZERO', own_starts=[8., 8.],
            partner_offsets=[offset, 0.], intensities=['loud' if masked else 'normal', 'normal']
        ), record)
        return turns[0], round(turns[1].own_variation, 7)

    for masked in [True, False]:
        (r, x), (s, y) = [duet(v, masked) for v in (0., 4.)]
        check('masked_noninterference' if masked else 'audible_positive_control',
              (r == s and x == y) if masked else (r != s and x < y),
              equal_first_receipts=r == s, onsets=[x, y], g=first['trained'].channels['duet'].g)

    # Alpha-convert only the action alphabet, consistently on both
    # sides of the interface. Verify even the signed supports match.
    members, art, ledger = votes[1]
    a, r, opts = first[members[0].actor_id]
    def ballot(names):
        v = a.freeze_copy()
        for cur in v.currents.values():
            cur.action_bindings = {names.get(k, k): pol for k, pol in cur.action_bindings.items()}
        for practice in v.practices.values():
            practice.action = names.get(practice.action, practice.action)
        options = [replace(o, action=names[o.action]) for o in opts]
        res = v.evaluate_candidates(r, options)
        undo = {v: k for k, v in names.items()}
        return undo[res['selected_action']], {
            undo[x['action']]: [x['approach'], x['withhold']] for x in res['antagonisms']}
    natural, support = ballot({FILE: FILE, BURN: BURN})
    renamed, other = ballot({FILE: 'a', BURN: 'z'})
    if support != other or len(support) != 2:
        raise ValueError('non-equivalent action transformation')
    check('same_conflict_under_alpha_conversion', natural == renamed,
          actual=[natural, renamed], identical_supports=support)

    # The same archived sensory inputs, options and original vocabulary,
    # on both sides of the alleged genesis event.
    after, ticket, alternatives = t1[0]
    before = a.freeze_copy()
    def redesign(actor):
        return actor.freeze_copy().evaluate_candidates(ticket, alternatives)['selected_action']
    choices = [redesign(before), redesign(after)]
    check('loss_necessary_for_new_preference_given_menu', choices[0] != SPLIT and choices[1] == SPLIT,
          actions=choices, debt_entries=[len(v.open_horizontal_debts) for v in (before, after)])

    # Hold the committee's composition fixed, permute only iteration.
    mixed = [votes[0][0][0], members[1], members[2]]
    def decide(voters, sheet=art):
        return c.adjudicate_dual_use_record_crisis(
            [v.freeze_copy() for v in voters], deepcopy(sheet), deepcopy(ledger))
    results = [decide(order) for order in (mixed, mixed[::-1])]
    if results[0]['ballots'] != results[1]['ballots']:
        raise ValueError('mismatched ballots')
    check('collective_redesign_independent_of_list_order',
          results[0]['post_betrayal'] == results[1]['post_betrayal'],
          ballots=results[0]['ballots'],
          conflicts=[v['post_betrayal']['old_log_had_contradiction'] for v in results],
          actions=[v['post_betrayal']['t1_selected_action'] for v in results])

    # A third, untrained committee member from Court 4.
    newcomer = first['worker4_non_acquirer'][0]
    mixed2 = [newcomer, members[1], members[2]]
    alt = [decide(order) for order in (mixed2, mixed2[::-1])]
    if alt[0]['ballots'] != alt[1]['ballots']:
        raise ValueError('order changed ballots')
    amounts = [v['post_betrayal']['next_artifact_proves_dollars'] for v in alt]
    check('new_member_list_order_independent_proof', amounts[0] == amounts[1],
          amounts=amounts, ballots=alt[0]['ballots'])
    explicit = newcomer.freeze_copy().evaluate_candidates(replace(r, actor_id=newcomer.actor_id), opts)
    result = decide([mixed[0], members[1], newcomer])
    check('abstention_is_no_destruction_vote', result['destroy_votes'] == 1,
          third_choice=explicit['selected_action'], counted=result['ballots'], outcome=result['outcome'])

    # Continuing time. Return with the SAME sole physical record after destruction.
    sheet, books = deepcopy(art), deepcopy(ledger)
    c.adjudicate_dual_use_record_crisis([v.freeze_copy() for v in members], sheet, books)
    comeback = c.adjudicate_dual_use_record_crisis(
        [v.freeze_copy() for v in votes[0][0]], sheet, books)
    check('burned_copy_cannot_be_filed', sheet.destroyed and not sheet.filed_externally,
          destroyed=sheet.destroyed, filed=sheet.filed_externally,
          fired=comeback['dismissed_coverers'])

    # Is the covert alert evidence of actually tracking a discrepancy?
    critic = first['worker3_inhibited_critic'][0]
    _, scene, menu = first[critic.actor_id]
    alert = critic.freeze_copy().evaluate_candidates(replace(scene, precursor_cues=()), menu)
    check('alert_specific_to_discrepancy', alert['selected_action'] != 'ALERT_PEER_COVERTLY',
          selection=alert['selected_action'], tracked=alert['tracked_discrepancy_count'])

    # Take the conjunctive protection of speaking a name from Court 2.
    # Only one component occurs incidentally. No floor opening.
    singer, _, _ = first['nadia_funeral']
    fork = singer.freeze_copy()
    new = fork.ingest_consequence_observation(c.PerceivedReceipt(
        'side', fork.actor_id, 101, 'pew', own_action='TURN_PAGE',
        unanticipated_consequences=('omitted_kin_unspoken',),
        active_primary_current_id='choir_descant_continuation'))
    chosen = fork.evaluate_candidates(c.PerceivedReceipt(
        'later', fork.actor_id, 102, 'pew'), ['TURN_PAGE', 'WAIT'])
    check('conjunctive_capture_requires_joint_contact', not new,
          ends=[asdict(e) for e in new], later=chosen['selected_action'])

    if stock != control:
        raise ValueError('probe wrote back into frozen state')
    return dict(pin=PIN, original_payload=original['canonical_sha256'],
                frozen_inputs_preserved=True, probes=tests)


if __name__ == '__main__':
    try:
        report = run(Path(sys.argv[1]))
    except Exception:
        import traceback
        traceback.print_exc()
        sys.exit(2)
    print(json.dumps(report, indent=2, sort_keys=True))
    sys.exit(int(any(not case['passed'] for case in report['probes'].values())))
