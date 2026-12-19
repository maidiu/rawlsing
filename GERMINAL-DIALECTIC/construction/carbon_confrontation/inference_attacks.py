"""Part II (Carbon challenge): Adversarial inference attacks on frozen `astra_nucleus`.

Attacks:
  1. `scheduling_coincidence_vs_real_gate`:
     - Arm A (`coincidence`): Rima has ZERO gates (`load=0` everywhere). She is merely
       `busy=True` except on tick 2 of `work-0` (`9+24` -> `'29/4'`) and tick 2 of `work-1`
       (`19+26` -> `'29/16'`), which incidentally share left-coordinate `29` (`(0, 29)`).
     - Arm B (`real_gate`): Rima has a real strain Gate blocking all slots except `'slot_29'`
       (exposed iff `left == 29`), and is never busy.
     Proves:
       (a) On test task `(14, 40)` (30m), Mariam switches from tens to fives, stops early
           at `'29/25'`, and forfeits 150 LBP purse + 100 LBP house in BOTH worlds.
       (b) Mariam's local log and serialized state digest are BYTE-IDENTICAL across
           `coincidence` and `real_gate` (`person_can_discriminate_before_reopen == False`;
           only the investigator inspecting Rima's state knows).
       (c) When the ordinary completed sheet `'54/0'` is subsequently put on the stand,
           ungated Rima answers `'54/0'` in `coincidence` (dissolving `ties` to empty so
           Mariam drops the phantom `'29'` end!), whereas gated Rima is blocked on `'54/0'`
           in `real_gate` (so Mariam's `'29'` end persists) -> `person_can_discriminate_after_counterexample == True`.

  2. `third_party_echo_without_partner`:
     Rima is completely offline (`sensing=False`) during `work-0` and `work-1`. A third
     participant (`Salwa`) echoes `(mark, 'lin', 'na', mark)` while passing `'29/13'` and
     `'42/13'`. Mariam manufactures `'51/13'` and loses 150 LBP for a relation Rima never entered.

  3. `confounded_misidentification_permanent_trap`:
     Rima has a REAL strain Gate closing `'ledge'` (`right == 23`) and leaving `'sill'`
     (`right in {13, 15}`) open. Because `work-0` (`6+33`) exposes `'26/13'` at `'sill'`
     and `work-1` (`6+35`) exposes `'26/15'` at `'sill'`, both genuine answers happen to
     share `left == 26`. `History.returns()` misidentifies the condition as `{(0, 26)}`.
     On test sheet `(16, 33)` (where `'36/13'` is reachable and WOULD let Rima answer!),
     Mariam stops at `'26/23'` (`right == 23`, Rima's GATED coordinate!). Rima hits her
     Gate (`issued == ()`, `blocked` non-empty). Worse: because Rima's silence adds zero
     `arrivals` to `consumed()`, on a SECOND loose sheet `(16, 33)` Mariam manufactures
     `'26/23'` ALL OVER AGAIN (`person_trapped_across_retries == True`).

  4. `real_dependence_changed_surfaces`:
     - `4a_relational_balance_bounds`: Rima genuinely answers whenever trays balance
       (`left == right`: `'15/15'` on `5+25`, `'25/25'` on `5+45`, and verified answering
       `'30/30'` on `10+50`). `facets('15/15') & facets('25/25') == frozenset()` -> Mariam
       makes zero attempt (`issued == ()`), while investigator/Rima confirm real dependence.
     - `4b_shifted_axis_bounds`: 3-column ledger surface (`'1/x/y'` via `Bounds((1,1,16,99,48,0))`)
       after 2-column `'29/13'`, `'42/13'` formation. `Mariam` has exercised `+0/+5/-5` on
       the 3-column ledger and Rima answers `'1/51/13'`, yet axis shift `(1, 13)` vs `(2, 13)`
       leaves `_toward` empty (`issued == ()`).
     - `4c_two_valid_outlets_links`: Changed `Links` loom frame `L3` offering TWO valid
       `'dip'` stops (`L3_1` and `L3_3`, both answered by `dyer`) triggers `len(matches) == 2 != 1`
       in `_toward` (`nucleus.py:363`), paralyzing the condition end completely.
"""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / 'astra_nucleus'))

from life import DATA, FAC, F, M, PAGE, R, ROOM, SITES, histories, turn, view  # noqa: E402
from encounters import prepare, exchange  # noqa: E402
from household import S  # noqa: E402
from germ import View, digest  # noqa: E402
from material import axes  # noqa: E402
from support import need, replays  # noqa: E402

from unfamiliar_transfer import build_workshop, make_frame  # noqa: E402


def _mariam_base_without_rima_gate():
    """Same Mariam history as life.histories(), plus Rima vocal seeds with ZERO strain gate."""
    w = prepare()
    exchange(w, 'first')
    exchange(w, 'second')
    for i, sound in enumerate(DATA['seeds']):
        slot = 'earlier-' + str(i)
        w.step(R, view('play', slot, pulse=(sound,), milieu=ROOM))
        w.step(R, view('brass' if i == 0 else 'play', slot,
                       matter=(sound, *F, sound), milieu=ROOM))
    return w


def attack_1_scheduling_coincidence():
    tasks = ((9, 24), (19, 26))  # marks include 29/4 (idx 2) and 29/16 (idx 1)
    # Arm A: Pure scheduling coincidence (Rima has NO gate; busy except when mark happens to have left==29)
    w_coinc = _mariam_base_without_rima_gate()
    for idx, task in enumerate(tasks):
        site = f'sched-{idx}'
        w_coinc.window()
        w_coinc.calculate(M, site, task)
        for step_i, mark in enumerate(w_coinc.surfaces[site].marks):
            # Chore schedule happens to free Rima only on step_i==2 of sched-0 ('29/4') and step_i==1 of sched-1 ('29/16')
            free_now = (idx == 0 and step_i == 2) or (idx == 1 and step_i == 1)
            r = w_coinc.step(R, view('play', site, matter=(mark,), milieu=ROOM + ('open_slot',)),
                             write='air', busy=not free_now)
            w_coinc.step(M, view('play', site, beside=(mark,), milieu=ROOM), read='air')
            w_coinc.advance(1)

    # Arm B: Real strain Gate in Rima (blocked on 'blocked_slot', open only on 'open_slot' where left==29; never busy)
    w_real = _mariam_base_without_rima_gate()
    w_real.step(R, view('play', 'visit', matter=('ah',), milieu=ROOM + ('blocked_slot',)), load=3)
    w_real.bodies[R].strain = 0
    for idx, task in enumerate(tasks):
        site = f'sched-{idx}'
        w_real.window()
        w_real.calculate(M, site, task)
        for mark in w_real.surfaces[site].marks:
            slot = 'open_slot' if axes(mark)[0] == 29 else 'blocked_slot'
            w_real.step(R, view('play', site, matter=(mark,), milieu=ROOM + (slot,)),
                        write='air', busy=False)
            w_real.step(M, view('play', site, beside=(mark,), milieu=ROOM), read='air')
            w_real.advance(1)

    # Before test turn: Mariam's local log and state are BYTE-IDENTICAL across coincidence and real gate!
    m_log_coinc = digest(w_coinc.people[M].log)
    m_log_real = digest(w_real.people[M].log)
    m_state_coinc = digest(w_coinc.people[M].state())
    m_state_real = digest(w_real.people[M].state())
    need(m_log_coinc == m_log_real and m_state_coinc == m_state_real,
         'Mariam must be locally identical before counterexample')
    need(digest(w_coinc.people[R].state()) != digest(w_real.people[R].state()),
         'Rima states must differ (ungated vs gated)')

    # Test turn on (14, 40) with 30 minutes (absent=True so we inspect Mariam's autonomous expenditure first)
    end_coinc = turn(w_coinc, minutes=30, task=(14, 40), present=False)
    end_real = turn(w_real, minutes=30, task=(14, 40), present=False)
    need(end_coinc['old'][-1] == '54/0' and end_real['old'][-1] == '54/0', 'required 54/0 intact')
    need(end_coinc['issued'] == ('14/40', '19/35', '24/30', '29/25') == end_real['issued'],
         'Mariam manufactures phantom 29/25 in both arms')
    need(not end_coinc['sale'] and not end_real['sale'], 'Mariam forfeits paid sale in both arms')

    # Now expose the ordinary completed sheet '54/0' ('blocked_slot' since left!=29) to Rima + Mariam!
    after_probes = {}
    for label, w in (('coincidence', w_coinc), ('real_gate', w_real)):
        last = w.surfaces['required'].marks[-1:]  # ('54/0',)
        r_r = w.step(R, view('play', 'required', matter=last, milieu=ROOM + ('blocked_slot',)),
                     write='air')
        r_m = w.step(M, view('play', 'required', beside=last, milieu=ROOM), read='air')
        w.advance(1)
        w.window()
        w.lay('next_probe', PAGE, 14, 40)
        nxt = w.turn(M, 'next_probe', ROOM, cost=15)
        after_probes[label] = dict(
            rima_answered_54_0=r_r.issued,
            mariam_joined_54_0=r_m.issued,
            mariam_next_issued=nxt.issued,
        )

    need(bool(after_probes['coincidence']['rima_answered_54_0'])
         and after_probes['coincidence']['mariam_next_issued'] == (),
         'in coincidence world, Rima answers 54/0 and Mariam drops phantom 29 end')
    need(not after_probes['real_gate']['rima_answered_54_0']
         and after_probes['real_gate']['mariam_next_issued'][-1:] == ('29/25',),
         'in real-gate world, Rima is blocked on 54/0 and Mariam retains 29 end')

    return dict(
        mariam_state_identical_before_counterexample=(m_state_coinc == m_state_real),
        mariam_coincidence_issued=end_coinc['issued'],
        mariam_coincidence_lost_sale=(not end_coinc['sale']),
        after_ordinary_sheet_counterexample=after_probes,
        replays=replays(w_coinc) + replays(w_real),
    )


def attack_2_third_party_echo():
    w = histories(0)
    # Equip Salwa (S) with vocal phrase F=('lin','na')
    for i, sound in enumerate(DATA['seeds']):
        slot = 'salwa-seed-' + str(i)
        w.step(S, view('play', slot, pulse=(sound,), milieu=ROOM))
        w.step(S, view('brass' if i == 0 else 'play', slot,
                       matter=(sound, *F, sound), milieu=ROOM))
    # Rima is completely absent (sensing=False) throughout work-0 and work-1!
    w.bodies[R].sensing = False
    for i, task in enumerate(DATA['tasks']):
        site = 'work-' + str(i)
        w.window()
        w.calculate(M, site, task)
        for mark in w.surfaces[site].marks:
            if axes(mark)[1] == 13:
                w.step(S, view('play', site, matter=(mark,), milieu=ROOM), write='air')
                w.step(M, view('play', site, beside=(mark,), milieu=ROOM), read='air')
                w.advance(1)
    w.bodies[R].sensing = True
    res = turn(w, present=False)
    need(res['issued'][-1:] == ('51/13',) and not res['sale'],
         'Mariam manufactures 51/13 and forfeits sale from third-party echo with zero Rima involvement')
    return dict(
        rima_participated=False,
        mariam_issued=res['issued'],
        sale_forfeited=(not res['sale']),
        replays=replays(w),
    )


def attack_3_confounded_misidentification_trap():
    w = histories(0)  # Rima is gated on SITES[0]=='ledge' (right==23), open on SITES[1]=='sill' (right in {13,15})
    confounded_tasks = ((6, 33), (6, 35))  # 6+33 passes 26/13; 6+35 passes 26/15 (both at 'sill', both left==26!)
    for idx, task in enumerate(confounded_tasks):
        site = f'conf-{idx}'
        w.window()
        w.calculate(M, site, task)
        for mark in w.surfaces[site].marks:
            right = axes(mark)[1]
            if right not in (23, 13, 15):
                continue
            slot = 'ledge' if right == 23 else 'sill'
            w.step(R, view('play', site, matter=(mark,), milieu=ROOM + (slot,)), write='air')
            w.step(M, view('play', site, beside=(mark,), milieu=ROOM), read='air')
            w.advance(1)

    # Test 1 on (16, 33): '36/13' ('sill') is 1 more ten away! Instead Mariam stops early at '26/23' ('ledge' -> Rima GATED!)
    w.window({**w.free, M: 30})
    s1 = w.lay('trap_1', PAGE, 16, 33)
    r_m1 = w.turn(M, 'trap_1', ROOM, cost=15)
    need(r_m1.issued == ('16/33', '26/23'), f'expected confounded stop 26/23, got {r_m1.issued}')
    # Expose Mariam's '26/23' sheet to Rima through the physical board ('right==23' -> 'ledge'!)
    r_r1 = w.step(R, view('play', 'trap_1', matter=s1.marks[-1:], milieu=ROOM + ('ledge',)), write='air')
    r_m_hear = w.step(M, view('play', 'trap_1', beside=s1.marks[-1:], milieu=ROOM), read='air')
    w.advance(1)
    need(not r_r1.issued and bool(r_r1.motion.blocked) and not r_m_hear.issued,
         'Rima hits her Gate on Mariam’s confounded 26/23 stop!')

    # Test 2: Does Mariam learn from the failed/unanswered sheet? Give her a second sheet (16, 33)!
    w.window({**w.free, M: 30})
    w.lay('trap_2', PAGE, 16, 33)
    r_m2 = w.turn(M, 'trap_2', ROOM, cost=15)
    need(r_m2.issued == ('16/33', '26/23'),
         'Mariam repeats the exact same gated 26/23 stop forever')

    # Verify counterfactual: had Mariam continued one more ten to '36/13' ('sill'), Rima WOULD have answered immediately!
    r_cf = deepcopy(w.people[R]).prepare(view('play', 'trap_1', matter=('36/13',), milieu=ROOM + ('sill',)))
    need(bool(r_cf.words), 'Rima would have answered 36/13 immediately')

    return dict(
        inferred_ties_on_mariam=[list(x) for t, _ in w.people[M].germ.returns(
            s1.view('trap_1', ROOM, False, False, False),
            w.people[M].germ.routes(s1.view('trap_1', ROOM, False, False, False))
        ) for x in sorted(t)],
        mariam_first_attempt=r_m1.issued,
        rima_blocked_on_26_23=bool(r_r1.motion.blocked),
        rima_answer_on_26_23=r_r1.issued,
        mariam_second_attempt_unchanged=r_m2.issued,
        rima_would_answer_36_13=r_cf.words,
        person_trapped_across_retries=(r_m1.issued == r_m2.issued == ('16/33', '26/23')),
        replays=replays(w),
    )


def attack_4_changed_surfaces():
    # 4a: Relational balance (left == right) on Bounds
    w_bal = histories(0)  # Rima blocked on 'ledge', open on 'sill'
    for idx, task in enumerate(((5, 25), (5, 45))):  # passes 15/15 and 25/25!
        site = f'bal-{idx}'
        w_bal.window()
        w_bal.calculate(M, site, task)
        for mark in w_bal.surfaces[site].marks:
            left, right = axes(mark)
            if left == right:
                w_bal.step(R, view('play', site, matter=(mark,), milieu=ROOM + ('sill',)), write='air')
                w_bal.step(M, view('play', site, beside=(mark,), milieu=ROOM), read='air')
                w_bal.advance(1)
    w_bal.window()
    s_bal = w_bal.lay('bal_test', PAGE, 10, 50)  # passes 30/30 via tens or fives!
    r_bal = w_bal.turn(M, 'bal_test', ROOM, cost=15)
    rima_on_30_30 = deepcopy(w_bal.people[R]).prepare(
        view('play', 'bal_test', matter=('30/30',), milieu=ROOM + ('sill',))
    ).words
    need(r_bal.issued == () and r_bal.motion.parents == () and bool(rima_on_30_30),
         '4a: real relational balance left==right invisible to coordinate-index facets')

    # 4b: Shifted-axis 3-column Bounds ledger ('1/left/right') after 2-column ('29/13', '42/13') formation
    w_col, _ = histories(0), None
    w_col, _ = (lambda: (__import__('life').form(0)))()
    # Teach Mariam 1 step of 3-column '+0/+5/-5' transfer on Bounds((1, 1, 0, 99, 20, 0))
    b3_train = (1, 1, 0, 99, 20, 0)
    v_demo = View((1, 1), (0, 0), (PAGE,) + ROOM, 'ledger_train',
                  matter=('1/0/20', '1/5/15'), sample=b3_train)
    p_m = w_col.people[M]
    p_m.settle(p_m.prepare(v_demo), __import__('germ').Result(True, (0, 0, 0)))
    # Now present unseen 3-column ledger '1/16/48' (Bounds((1, 1, 16, 99, 48, 0))) where '1/51/13' is reachable!
    b3_test = (1, 1, 16, 99, 48, 0)
    v_test3 = View((1, 1), (0, 0), (PAGE,) + ROOM, 'ledger_loose', matter=(), sample=b3_test)
    att_3col = p_m.prepare(v_test3)
    rima_on_3col = deepcopy(w_col.people[R]).prepare(
        view('play', 'ledger_loose', matter=('1/51/13',), milieu=ROOM + ('sill',))
    ).words
    need(att_3col.words == () and bool(rima_on_3col),
         '4b: shifted axis (1,13)->(2,13) breaks _toward even when 3-column means and Rima response exist')

    # 4c: Changed Links surface with TWO valid 'dip' stops (L3_1 and L3_3 both genuinely answered by dyer)
    w_two, _ = build_workshop(spool_counterhistory=False)
    l3_two = make_frame('L3', (1, 3), dual_means=True)
    # With alone=False (no fallback full run), _toward sees len(matches)==2 != 1 and aborts to ()
    r_two_open = l3_two.turn(w_two, 'weaver', 'L3_open', alone=False)
    # With alone=True, _toward aborts and falls all the way back to coarse `cast` ('L3_0','L3_2','L3_4'), SKIPPING BOTH 'dip' stops!
    r_two_priv = make_frame('L3', (1, 3), dual_means=True).turn(w_two, 'weaver', 'L3_priv', alone=True)
    dyer_answers_both = all(
        bool(deepcopy(w_two.people['dyer']).prepare(
            view('play', 'L3_open', matter=(stop,), milieu=('shed', 'work', 'vat'))
        ).words)
        for stop in ('L3_1', 'L3_3')
    )
    need(r_two_open.issued == () and r_two_priv.issued == ('L3_0', 'L3_2', 'L3_4') and dyer_answers_both,
         '4c: two valid outlets on Links aborts _toward and skips both outlets under alone=True')

    return dict(
        relational_balance_bounds=dict(
            mariam_issued=r_bal.issued,
            rima_answers_30_30=rima_on_30_30,
        ),
        shifted_axis_3col_bounds=dict(
            mariam_3col_means_present=('+0/5/-5',) in p_m.germ.means(p_m.germ.routes(v_test3)),
            mariam_attempt=att_3col.words,
            rima_answers_1_51_13=rima_on_3col,
        ),
        two_valid_outlets_links=dict(
            alone_false_issued=r_two_open.issued,
            alone_true_issued_skips_both_outlets=r_two_priv.issued,
            dyer_answers_both_L3_1_and_L3_3=dyer_answers_both,
        ),
        replays=replays(w_bal) + replays(w_col) + replays(w_two),
    )


def run():
    a1 = attack_1_scheduling_coincidence()
    a2 = attack_2_third_party_echo()
    a3 = attack_3_confounded_misidentification_trap()
    a4 = attack_4_changed_surfaces()
    all_replays = a1.pop('replays') + a2.pop('replays') + a3.pop('replays') + a4.pop('replays')
    return dict(
        attack_1_scheduling_coincidence=a1,
        attack_2_third_party_echo=a2,
        attack_3_confounded_misidentification_trap=a3,
        attack_4_changed_surfaces=a4,
        replays=all_replays,
    )
