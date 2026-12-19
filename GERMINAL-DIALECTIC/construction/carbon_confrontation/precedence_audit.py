"""Part III: Direct executable audit of Astra's Held-Graduation Question (`nucleus.py:428-451`).

Astra's graduation question (`29`, `#7873329061`):
  "The code still gives a recoverable condition precedence over an ordinary beginning.
   Can a history change which undertaking commands activity with recognition, power and
   access intact?"

Proves three structural defects in frozen `nucleus.py`:
  1. `required_hijacked_in_same_milieu`:
     `life.turn()` only finished `'56/8'` on `'required'` (`16+48`) because `House.calculate()`
     omits `ROOM` (`company=()`, `milieu=('page',)`), hiding `'court'` from `consumed()`.
     When Mariam performs the exact same private calculation `(16, 48)` (`private=True`,
     `handles=('16/48',)`) inside `ROOM` (`milieu=('page', 'court')`), `_toward` hijacks
     her required work and truncates it to `'51/13'`!
  2. `contenders_amputation_suppresses_focal_packet`:
     In `solicit()` (`nucleus.py:446-448`), `move = self.reach(via, list(self._whole(bids)))`
     sets `move.contenders` to length 1 (`(('16/48', ..., '51/13'),)`) and tucks `ordinary`
     (`56/8`) into `rivals` only (`replace(move, rivals=options)`). Because `Person.packet()`
     (`astra_r102/person.py:46`) checks `rivalry = len(m.contenders) > 1`, `packet()` returns
     `None` on `turn(..., private=True)` (`'both'`) — shutting focal Tip / `practical_options`
     completely out of the rivalry between the old undertaking and the new condition end!
  3. `invariance_under_adverse_histories_and_r102_orientation_bypass`:
     With recognition, power, and access intact, neither:
       (a) severe negative material `Result.changes = (('purse', 150, 0), ('comfort', 5, 0))`,
       (b) 5 consecutive unanswered costly expenditures (750 LBP lost while Rima is absent),
       (c) an explicit `Center.exclusions` rule against `'51/13'` / `'16/48'` in `'court'`, nor
       (d) an active R102 `Motion(orientation=...)` receipt on `tips` (bypassed because
           `Participation.solicit()` only calls `super().solicit()` when `not field(v)`)
     can ever let the ordinary `56/8` undertaking command activity or even tie in `contenders`.
"""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / 'astra_nucleus'))

from life import M, PAGE, ROOM, form, turn  # noqa: E402
from germ import Motion, Receipt, Result  # noqa: E402
from support import need, replays  # noqa: E402


def run():
    # 1. Required work hijacked when performed inside ROOM ('page', 'court') with private=True
    w1, _ = form(0)
    w1.window()
    w1.lay('req_no_room', PAGE, 16, 48)
    r_no_room = w1.turn(M, 'req_no_room', (), private=True, cost=10)
    w1.lay('req_in_room', PAGE, 16, 48)
    r_in_room = w1.turn(M, 'req_in_room', ROOM, private=True, cost=10)
    need(r_no_room.issued[-1] == '56/8', 'without ROOM milieu, private (16,48) finishes 56/8')
    need(r_in_room.issued[-1] == '51/13', 'inside ROOM milieu, private (16,48) is hijacked to 51/13')

    # 2. Contenders amputation suppresses Person.packet() on 'both' (private=True in ROOM)
    w2, _ = form(0)
    w2.window()
    w2.lay('both_page', PAGE, 16, 48)
    r_both = w2.turn(M, 'both_page', ROOM, private=True, cost=15)
    pkt_both = w2.people[M].packet()
    need(len(r_both.motion.rivals) == 2 and len(r_both.motion.contenders) == 1,
         'ordinary tucked into rivals while excluded from contenders')
    need(pkt_both is None, 'Person.packet() is suppressed (None) despite two active rivals')

    # 3a. Negative Result.changes + 5 consecutive unanswered forfeitures (750 LBP Mariam + 500 LBP house lost)
    w3, _ = form(0)
    unanswered_stops, sales_made = [], []
    for k in range(5):
        w3.window({**w3.free, M: 30})
        w3.lay(f'loose_{k}', PAGE, 16, 48)
        r_k = w3.turn(M, f'loose_{k}', ROOM, private=True, cost=15)
        sales_made.append(w3.piece(M, f'rush_{k}'))
        unanswered_stops.append(r_k.issued[-1])
        # Also record explicit negative bodily/material Result.changes on a private courtyard attempt
        s_neg = w3.lay(f'neg_{k}', PAGE, 16, 48)
        v_neg = s_neg.view(f'neg_{k}', ROOM, False, True, False)
        att = w3.people[M].prepare(v_neg)
        s_neg.apply(att.words)
        w3.people[M].settle(att, Result(True, (0, 0, 0), (), (('purse', 150, 0), ('comfort', 5, 0))))
    need(unanswered_stops == ['51/13'] * 5 and sales_made == [False] * 5,
         '5 unanswered forfeitures + negative Result.changes never alter _toward precedence')

    # 3b. Explicit Center.exclusions on all centers against both ('16/48',) and the 51/13 sequence
    w4 = deepcopy(w2)
    target_51 = r_both.issued
    for c in w4.people[M].germ.centers.values():
        c.exclusions.append((1, ('court',), target_51))
        c.exclusions.append((1, ('court',), ('16/48',)))
        c.exclusions.append((1, ('court',), ('+5/-5',)))
    w4.lay('after_exclusions', PAGE, 16, 48)
    r_excl = w4.turn(M, 'after_exclusions', ROOM, private=True, cost=15)
    need(r_excl.issued == target_51,
         'Center.exclusions is never consulted by consumed/returns/_toward')

    # 3c. R102 orientation receipt on tips is completely bypassed on field(v) surfaces
    w5, _ = form(0)
    p5 = w5.people[M]
    s5 = w5.lay('orient_site', PAGE, 16, 48)
    v5 = s5.view('orient_site', ROOM, False, True, False)
    # Find an actual earlier full-course 56/8 exercise in Mariam's history or record one in () milieu
    s_ord = w5.lay('ord_seed', PAGE, 16, 48)
    r_ord = w5.turn(M, 'ord_seed', (), private=True, cost=10)
    need(r_ord.issued[-1] == '56/8', 'recorded 56/8 exercise')
    # Place an explicit orientation tip at 'orient_site' pointing to the 56/8 course
    orient_motion = Motion(r_ord.issued, tuple(p5.germ.routes(v5)), (r_ord.ref,),
                           effort=1, orientation=r_ord.ref)
    fake_ref = len(p5.log) + 1
    orient_receipt = Receipt(fake_ref, v5, orient_motion, r_ord.issued,
                             Result(True, (0, 0, 0)), (r_ord.ref, r_ord.ref))
    p5.germ.history[fake_ref] = orient_receipt
    for k in p5.germ.routes(v5):
        p5.germ.centers[k].exercise.append(fake_ref)
    p5.ruh.active.setdefault('orient_site', []).append(fake_ref)
    att_after_orient = p5.prepare(v5)
    need(att_after_orient.words[-1] == '51/13',
         'Participation.solicit bypasses R102 orientation restart whenever field(v) is non-None')

    return dict(
        required_without_room_milieu=r_no_room.issued,
        required_inside_room_milieu_hijacked=r_in_room.issued,
        both_rivals_count=len(r_both.motion.rivals),
        both_contenders_count=len(r_both.motion.contenders),
        packet_on_both_rivalry=pkt_both,
        five_unanswered_costly_attempts_with_negative_changes=unanswered_stops,
        issued_despite_center_exclusions=r_excl.issued,
        issued_despite_active_r102_orientation_tip=att_after_orient.words,
        answer_to_graduation_question=(
            'NO: with recognition, power, and access intact on field(v) surfaces, '
            'Participation.solicit() unconditionally overrides ordinary with _toward, '
            'excludes ordinary from contenders (suppressing Person.packet()), ignores '
            'Result.changes and Center.exclusions, and bypasses R102 orientation restarts.'
        ),
        replays=replays(w1) + replays(w2) + replays(w3),
    )
