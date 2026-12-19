from copy import deepcopy
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import nucleus
import surfaces

N = HERE.parent / 'astra_nucleus'
C = HERE.parent / 'carbon_confrontation'
sys.path.insert(0, str(N))
sys.path.insert(0, str(C))
import life
import unfamiliar_transfer as loom
import inference_attacks as attacks
import support
from germ import View, Result
from material import axes
from support import need, cut, replays

M, R, ROOM, PAGE = life.M, life.R, life.ROOM, life.PAGE
VIEW = life.view
SHARED = ('L3_0',)
ORDINARY = ('L3_0', 'L3_2', 'L3_4')
CONDITION = ('L3_0', 'L3_1', 'L3_2', 'L3_3')
BOTH_COURSES = {ORDINARY, CONDITION}
DIP_TIES = frozenset({(None, 'dip')})


def _world(w, label):
    need(all(type(p) is nucleus.Participant for p in w.people.values()),
         label + ' participant')
    return w


def _raw_returns(person, receipt):
    germ = person.germ
    return list(germ.returns(receipt.view, germ.routes(receipt.view)))


def _return_obs(rows):
    return [dict(ties=[list(x) for x in sorted(ties, key=repr)],
                 witnesses=list(witnesses)) for ties, witnesses in rows]


def _dip_returns(world, receipt, label):
    rows = _raw_returns(world.people['weaver'], receipt)
    need(rows and all(ties == DIP_TIES for ties, _ in rows), label + ' ties')
    return rows


def _add_replays(world, label, out):
    pairs = replays(world)
    need(pairs, label + ' replays')
    for left, right in pairs:
        need(left == right and len(left) == 64 and len(right) == 64,
             label + ' replay pair')
    out.extend(pairs)


def _loom_private(world, receipt, label):
    _world(world, label)
    need(receipt.issued == SHARED and receipt.motion.target == SHARED,
         label + ' shared start')
    need(set(receipt.motion.contenders) == BOTH_COURSES, label + ' contenders')
    need(set(receipt.motion.rivals) == BOTH_COURSES, label + ' rivals')
    packet = world.people['weaver'].packet()
    need(packet is not None
         and {tuple(x) for x in packet['contenders']} == BOTH_COURSES,
         label + ' packet')
    rows = _dip_returns(world, receipt, label)
    return dict(issued=receipt.issued, target=receipt.motion.target,
                contenders=receipt.motion.contenders,
                rivals=receipt.motion.rivals, packet=packet,
                returns=_return_obs(rows))


def _confounded_world():
    w = _world(life.histories(0), 'confounded histories')
    for idx, task in enumerate(((6, 33), (6, 35))):
        site = f'conf-{idx}'
        w.window()
        w.calculate(M, site, task)
        for mark in w.surfaces[site].marks:
            right = axes(mark)[1]
            if right not in (23, 13, 15):
                continue
            slot = 'ledge' if right == 23 else 'sill'
            w.step(R, VIEW('play', site, matter=(mark,), milieu=ROOM + (slot,)),
                   write='air')
            w.step(M, VIEW('play', site, beside=(mark,), milieu=ROOM), read='air')
            w.advance(1)
    return w


def _retry(world):
    world.window({**world.free, M: 30})
    world.lay('trap_2', PAGE, 16, 33)
    r = world.turn(M, 'trap_2', ROOM, cost=15)
    return dict(issued=r.issued, contenders=r.motion.contenders,
                rivals=r.motion.rivals, target=r.motion.target,
                parents=r.motion.parents)


def _remove_new_exclusions(world):
    p = world.people[M]
    removed = []
    for key, center in p.germ.centers.items():
        if center.exclusions:
            saved = center.exclusions[:]
            center.exclusions.clear()
            removed.append((key, saved))
    need(removed, 'new exclusion')
    def undo():
        for key, saved in removed:
            p.germ.centers[key].exclusions[:] = saved
    return undo


def run():
    need(life.nucleus.Participant is nucleus.Participant, 'life binding')
    need(loom.Participant is nucleus.Participant, 'loom binding')
    need(life.departure.Participant is nucleus.Participant,
         'departure binding')
    need(support.Participant is nucleus.Participant, 'support binding')
    need(Path(support.__file__).parent.name == 'astra_smr', 'SMR support')

    replay_pairs = []
    cuts = {}

    a1 = attacks.attack_1_scheduling_coincidence()
    a2 = attacks.attack_2_third_party_echo()
    for name, result in (('attack_1', a1), ('attack_2', a2)):
        for left, right in result.pop('replays'):
            need(left == right and len(left) == 64 and len(right) == 64,
                 name + ' replay pair')
            replay_pairs.append((left, right))

    w_pos, ex_pos = loom.build_workshop(spool_counterhistory=False)
    w_cnt, ex_cnt = loom.build_workshop(spool_counterhistory=True)
    _world(w_pos, 'positive')
    _world(w_cnt, 'counterhistory')
    g_pos, g_cnt = w_pos.people['weaver'].germ, w_cnt.people['weaver'].germ
    need(sorted(g_pos.means(g_pos.centers)) == sorted(g_cnt.means(g_cnt.centers)),
         'identical practical means')
    calls_pos = [e['weaver'] for e in ex_pos]
    calls_cnt = [e['weaver'] for e in ex_cnt]
    need(calls_pos == calls_cnt == [('ya',), ('ya', 'ho')],
         'identical vocal call acquisition')

    r_pos = loom.make_frame('L3', (3,), dual_means=True).turn(
        w_pos, 'weaver', 'L3', alone=True)
    pos_case = _loom_private(w_pos, r_pos, 'positive')
    pos_case['exchanges'] = ex_pos
    pos_case['vocal_calls'] = calls_pos
    _add_replays(w_pos, 'positive', replay_pairs)

    r_cnt = loom.make_frame('L3', (3,), dual_means=True).turn(
        w_cnt, 'weaver', 'L3', alone=True)
    need(r_cnt.issued == ORDINARY and r_cnt.motion.contenders == (ORDINARY,)
         and r_cnt.motion.rivals == (ORDINARY,)
         and w_cnt.people['weaver'].packet() is None, 'counterhistory only')
    cnt_case = dict(issued=r_cnt.issued, contenders=r_cnt.motion.contenders,
                    rivals=r_cnt.motion.rivals, exchanges=ex_cnt,
                    vocal_calls=calls_cnt)
    _add_replays(w_cnt, 'counterhistory', replay_pairs)

    w_rep = _world(loom.LoomWorld('weaver', 'dyer'), 'repeat')
    loom._equip_minimal_powers(w_rep)
    first_l1 = loom.make_frame('L1', (2,), dual_means=False).turn(
        w_rep, 'weaver', 'L1', alone=True)
    second_l1 = None
    for idx, dip_idx in ((1, 2), (2, 3)):
        prefix = f'L{idx}'
        frame = loom.make_frame(prefix, (dip_idx,), dual_means=False)
        turned = frame.turn(w_rep, 'weaver', prefix, alone=True)
        if idx == 1:
            second_l1 = turned
        space = loom.Links(frame.links)
        for stop in frame.row:
            air = 'vat' if space.move(stop, 'dip') is not None else 'dry'
            w_rep.step('dyer', VIEW('play', prefix, matter=(stop,),
                                    milieu=loom.SHED + (air,)), write='air')
            w_rep.step('weaver', VIEW('play', prefix, beside=(stop,),
                                      milieu=loom.SHED), read='air')
            w_rep.advance(1)
    r_rep = loom.make_frame('L3', (3,), dual_means=True).turn(
        w_rep, 'weaver', 'L3', alone=True)
    rep_case = _loom_private(w_rep, r_rep, 'repeat L1')
    rep_rows = _raw_returns(w_rep.people['weaver'], r_rep)
    rep_witnesses = rep_rows[0][1]
    need(second_l1 is not None and rep_witnesses[0] == second_l1.ref
         and first_l1.ref not in rep_witnesses, 'repeat latest prior work')
    _add_replays(w_rep, 'repeat L1', replay_pairs)

    w_bys, _ = loom.build_workshop(spool_counterhistory=False)
    peer_call = w_bys.step('dyer', VIEW('play', 'peer_bench',
                                        matter=('peer_spool',),
                                        milieu=loom.SHED + ('vat',)), write='air')
    peer_join = w_bys.step('weaver', VIEW('play', 'peer_bench',
                                          beside=('peer_spool',),
                                          milieu=loom.SHED), read='air')
    need(peer_join.issued == ('ya', 'ho'), 'peer join')
    r_bys = loom.make_frame('L3', (3,), dual_means=True).turn(
        w_bys, 'weaver', 'L3', alone=True)
    bys_case = _loom_private(w_bys, r_bys, 'bystander')
    bys_rows = _raw_returns(w_bys.people['weaver'], r_bys)
    bys_witnesses = bys_rows[0][1]
    need(peer_join.view.matter == peer_call.issued and peer_join.ref not in bys_witnesses
         and bys_case['returns'] == pos_case['returns'], 'peer adds no local witnesses')
    _add_replays(w_bys, 'bystander', replay_pairs)

    w_over, _ = loom.build_workshop(spool_counterhistory=False)
    r_over = loom.make_frame('L3', (3,), dual_means=True,
                             omit_odd_cast=True).turn(
        w_over, 'weaver', 'L3', alone=True)
    over_case = _loom_private(w_over, r_over, 'omit odd cast')
    _add_replays(w_over, 'omit odd cast', replay_pairs)

    w_open, _ = loom.build_workshop(spool_counterhistory=False)
    r_open = loom.make_frame('L3', (3,), dual_means=True).turn(
        w_open, 'weaver', 'L3_open', alone=False)
    need(r_open.issued == CONDITION and 'L3_3' in r_open.issued,
         'matched open issues to L3_3')
    r_dyer = w_open.step('dyer', VIEW('play', 'L3_open', matter=('L3_3',),
                                      milieu=loom.SHED + ('vat',)))
    need(r_dyer.issued == ('L3_3', 'ya', 'ho', 'L3_3'), 'dyer answers L3_3')
    open_case = dict(issued=r_open.issued, contenders=r_open.motion.contenders,
                     rivals=r_open.motion.rivals, dyer=r_dyer.issued)
    _add_replays(w_open, 'matched open', replay_pairs)

    w_two, _ = loom.build_workshop(spool_counterhistory=False)
    r_two_open = loom.make_frame('L3', (1, 3), dual_means=True).turn(
        w_two, 'weaver', 'L3_open', alone=False)
    r_two_priv = loom.make_frame('L3', (1, 3), dual_means=True).turn(
        w_two, 'weaver', 'L3_priv', alone=True)
    first_outlet = ('L3_0', 'L3_1')
    need(r_two_open.issued == first_outlet, 'two outlets open first L3_1')
    need(r_two_priv.issued == SHARED
         and set(r_two_priv.motion.contenders) == {ORDINARY, first_outlet},
         'two outlets private courses')
    two_packet = w_two.people['weaver'].packet()
    need(two_packet is not None
         and {tuple(x) for x in two_packet['contenders']} == {ORDINARY, first_outlet},
         'two outlets packet')
    dyer_both = {}
    for stop in ('L3_1', 'L3_3'):
        words = deepcopy(w_two.people['dyer']).prepare(
            VIEW('play', 'L3_open', matter=(stop,),
                 milieu=loom.SHED + ('vat',))).words
        need(bool(words), 'dyer answers ' + stop)
        dyer_both[stop] = words
    two_case = dict(open_issued=r_two_open.issued,
                    private_issued=r_two_priv.issued,
                    contenders=r_two_priv.motion.contenders,
                    packet=two_packet, dyer=dyer_both)
    _add_replays(w_two, 'two outlets', replay_pairs)

    w_hear = _confounded_world()
    need(all(not c.exclusions for c in w_hear.people[M].germ.centers.values()),
         'no initial exclusions')
    w_hear.window({**w_hear.free, M: 30})
    s1 = w_hear.lay('trap_1', PAGE, 16, 33)
    r_m1 = w_hear.turn(M, 'trap_1', ROOM, cost=15)
    need(r_m1.issued == ('16/33', '26/23'), 'attack 3 initial 26/23')
    # Give the same mark an actual answer before the quiet encounter.
    answered = deepcopy(w_hear)
    answered.step(R, VIEW('play', 'trap_1', matter=s1.marks[-1:],
                          milieu=ROOM + ('sill',)), write='air')
    joined = answered.step(M, VIEW('play', 'trap_1', beside=s1.marks[-1:],
                                   milieu=ROOM), read='air')
    answered.advance(1)
    lull = answered.step(M, VIEW('play', 'trap_1', beside=s1.marks[-1:], milieu=ROOM))
    later = _retry(answered)
    need(joined.issued and not lull.view.matter and later['issued'] == r_m1.issued
         and not any(c.exclusions for c in answered.people[M].germ.centers.values()),
         'subsequent lull cannot retroactively invalidate an answered attempt')
    _add_replays(answered, 'answered before silence', replay_pairs)
    r_r1 = w_hear.step(R, VIEW('play', 'trap_1', matter=s1.marks[-1:],
                               milieu=ROOM + ('ledge',)), write='air')
    need(r_r1.issued == () and bool(r_r1.motion.blocked), 'attack 3 gate')
    r_hear = w_hear.step(M, VIEW('play', 'trap_1', beside=s1.marks[-1:],
                                 milieu=ROOM), read='air')
    need(r_hear.issued == () and not r_hear.view.matter
         and r_hear.view.beside == s1.marks[-1:], 'attack 3 silent hearing')
    exclusions = {k: list(c.exclusions)
                  for k, c in w_hear.people[M].germ.centers.items()
                  if c.exclusions}
    need(bool(exclusions), 'attack 3 exclusion acquired')
    raw_before = _raw_returns(w_hear.people[M], r_m1)
    need(any(ties == frozenset({(0, 26)}) for ties, _ in raw_before),
         'raw returns inference')
    r_cf = deepcopy(w_hear.people[R]).prepare(
        VIEW('play', 'trap_1', matter=('36/13',), milieu=ROOM + ('sill',)))
    need(r_cf.words == ('36/13', 'lin', 'na', '36/13'),
         'Rima could answer 36/13')

    w_full = deepcopy(w_hear)
    retry_full = _retry(w_full)
    need(retry_full['issued'] == () and retry_full['contenders'] == (),
         'attack 3 retry no repeated condition')
    raw_after = _raw_returns(w_full.people[M], r_m1)
    need(any(ties == frozenset({(0, 26)}) for ties, _ in raw_after),
         'raw returns retained')
    _add_replays(w_hear, 'attack 3 heard', replay_pairs)
    _add_replays(w_full, 'attack 3 retry', replay_pairs)

    cut_res = cut(w_hear, _remove_new_exclusions, _retry)
    need(cut_res['intact_observation']['issued'] == (), 'cut intact silent')
    need(cut_res['cut_observation']['issued'] == ('16/33', '26/23'),
         'cut restores 26/23')
    need(cut_res['before'] == cut_res['restored']
         and cut_res['finish'] == cut_res['restored_finish']
         and cut_res['start'] != cut_res['cut_start']
         and cut_res['before'] != cut_res['removed'], 'exclusion cut restore')
    cuts['attack_3_exclusion'] = cut_res
    a3_case = dict(
        initial=r_m1.issued, rima_blocked=bool(r_r1.motion.blocked),
        answered_before_lull=dict(joined=joined.issued, retry=later),
        hearing=r_hear.issued, exclusions=exclusions,
        raw_returns=_return_obs(raw_before),
        rima_36_13=r_cf.words, retry=retry_full,
        raw_returns_after=_return_obs(raw_after))

    w_ctrl = _confounded_world()
    w_ctrl.window({**w_ctrl.free, M: 30})
    s_ctrl = w_ctrl.lay('trap_1', PAGE, 16, 33)
    r_ctrl1 = w_ctrl.turn(M, 'trap_1', ROOM, cost=15)
    r_ctrl_r = w_ctrl.step(R, VIEW('play', 'trap_1', matter=s_ctrl.marks[-1:],
                                   milieu=ROOM + ('ledge',)), write='air')
    need(r_ctrl1.issued == ('16/33', '26/23')
         and not r_ctrl_r.issued and bool(r_ctrl_r.motion.blocked)
         and all(not c.exclusions
                 for c in w_ctrl.people[M].germ.centers.values()),
         'control initial gate without hearing')
    ctrl_retry = _retry(w_ctrl)
    need(ctrl_retry['issued'] == ('16/33', '26/23'), 'control repeats 26/23')
    _add_replays(w_ctrl, 'attack 3 control', replay_pairs)
    ctrl_case = dict(initial=r_ctrl1.issued, rima_blocked=True,
                     hearing=None, retry=ctrl_retry)

    w_bal = _world(life.histories(0), 'balance')
    for idx, task in enumerate(((5, 25), (5, 45))):
        site = f'bal-{idx}'
        w_bal.window()
        w_bal.calculate(M, site, task)
        for mark in w_bal.surfaces[site].marks:
            left, right = axes(mark)
            if left == right:
                w_bal.step(R, VIEW('play', site, matter=(mark,),
                                   milieu=ROOM + ('sill',)), write='air')
                w_bal.step(M, VIEW('play', site, beside=(mark,), milieu=ROOM),
                           read='air')
                w_bal.advance(1)
    w_bal.window()
    s_bal = w_bal.lay('bal_test', PAGE, 10, 50)
    r_bal = w_bal.turn(M, 'bal_test', ROOM, cost=15)
    rima_bal = deepcopy(w_bal.people[R]).prepare(
        VIEW('play', 'bal_test', matter=('30/30',), milieu=ROOM + ('sill',))).words
    need(r_bal.issued == ('10/50', '20/40', '30/30')
         and tuple(s_bal.marks) == r_bal.issued and bool(rima_bal),
         'balance 30/30')
    _add_replays(w_bal, 'balance', replay_pairs)

    w_col = _world(life.form(0)[0], 'shifted columns')
    p_m = w_col.people[M]
    v_demo = View((1, 1), (0, 0), (PAGE,) + ROOM, 'ledger_train',
                  matter=('1/0/20', '1/5/15'), sample=(1, 1, 0, 99, 20, 0))
    p_m.settle(p_m.prepare(v_demo), Result(True, (0, 0, 0)))
    v_test3 = View((1, 1), (0, 0), (PAGE,) + ROOM, 'ledger_loose',
                   matter=(), sample=(1, 1, 16, 99, 48, 0))
    means3 = p_m.germ.means(p_m.germ.routes(v_test3))
    att3 = p_m.prepare(v_test3)
    rima_col = deepcopy(w_col.people[R]).prepare(
        VIEW('play', 'ledger_loose', matter=('1/51/13',),
             milieu=ROOM + ('sill',))).words
    need(('+0/5/-5',) in means3 and att3.words == () and bool(rima_col),
         'shifted columns stay unsupported')
    _add_replays(w_col, 'shifted columns', replay_pairs)
    col_case = dict(means_present=('+0/5/-5',) in means3,
                    attempt=att3.words, rima=rima_col)

    cases = {
        'attack_1_scheduling_coincidence': a1,
        'attack_2_third_party_echo': a2,
        'loom_positive_transfer': pos_case,
        'loom_repeat_L1': rep_case,
        'loom_bystander_call': bys_case,
        'loom_omit_odd_cast': over_case,
        'loom_open_alone_false': open_case,
        'loom_counterhistory': cnt_case,
        'loom_two_outlets': two_case,
        'attack_3_confounded_misidentification': a3_case,
        'attack_3_unshown_control': ctrl_case,
        'attack_4_changed_surfaces': {
            'relational_balance_bounds': dict(
                mariam_issued=r_bal.issued, product=tuple(s_bal.marks),
                rima_answers_30_30=rima_bal),
            'shifted_axis_3col_bounds': col_case,
            'two_valid_outlets_links': two_case,
        },
    }
    result = dict(cases=cases, cuts=cuts, replays=replay_pairs)
    return json.loads(json.dumps(result, ensure_ascii=False, allow_nan=False))
