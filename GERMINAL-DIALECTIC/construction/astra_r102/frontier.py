from copy import deepcopy
from dataclasses import asdict
import json

from checks import check, cold, fork
from field import hand, x, y, z
from fixture import A, B, C, F, prior, view
from germ import digest
from reconstitution import _two_center_person
from world import Press, World

BUY_CORE = ('ma', 'ka')


def _reject(world, who, v, proposal, label):
    before = digest(world.state())
    try:
        world.step(who, v, proposal=proposal)
    except ValueError as exc:
        check(digest(world.state()) == before, 'changed on rejected ' + label)
        return dict(case=label, rejected=True, reason=str(exc), unchanged=True)
    raise RuntimeError('proposal accepted: ' + label)


def _practical_options():
    w = World('mother', 'nadia')
    opened = []
    for surf, h in (('hall', 'oak'), ('weave', 'ash'), ('hall', 'oak')):
        w.step('mother', view(surf, 'workshop', pulse=(h,), handles=('oak', 'ash'),
                              matter=(h,) + BUY_CORE + (h,), milieu=('market',)))
        opened.append(w.people['mother'].packet() is not None)
    prior(w, 'mother', place='home_prior', core=F)
    for _ in range(3):
        w.step('nadia', view('play', 'home', pulse=('oh',), milieu=('home',)),
               write='n_p', duration=2)
        opened.append(w.people['nadia'].packet() is not None)
    beats = len(opened)
    packets = sum(1 for value in opened if value)
    check(beats == 6 and packets == 0, 'routine sparsity')

    prior(w, 'nadia', place='home_g', core=F)
    w.step('nadia', view('play', 'hallway', pulse=('oh',), milieu=('play', 'tense')), load=20)
    w.bodies['nadia'].strain = 0
    w.step('nadia', view('play', 'home', pulse=('oh',), milieu=('play',)))
    w.step('nadia', view('play', 'home', milieu=('play', 'tense')))
    packet = w.people['nadia'].packet()
    check(packet is not None, 'gate clash packet')
    options = packet.get('practical_options', [])
    check(bool(options), 'no practical option')
    row = options[0]
    proposal = dict(packet=digest(packet), practical_option_id=row['option_id'],
                    course_orientation=row['source'])
    check(type(proposal['course_orientation']) is int
          and proposal['course_orientation'] in row['orientations'], 'ungrounded option')

    tense_view = view(place='home', milieu=('play', 'tense'))
    open_view = view(place='home', milieu=('play',))
    center_key = next(k for k, c in w.people['nadia'].germ.centers.items() if c.gates)
    gates_before = [asdict(g) for g in w.people['nadia'].germ.centers[center_key].gates]

    w_tense = deepcopy(w)
    r_tense = w_tense.step('nadia', tense_view, proposal=proposal)
    center_after = w_tense.people['nadia'].germ.centers[center_key]
    gates_same = [asdict(g) for g in center_after.gates] == gates_before
    tense_logged = w_tense.people['nadia'].log[-1]['proposal'] == proposal
    cold_tense = cold(w_tense)
    check(r_tense.issued == () and not r_tense.result.made
          and bool(r_tense.motion.blocked) and not r_tense.motion.via
          and gates_same and center_after.closed(tense_view) and tense_logged,
          'tense accepted but closed')

    w_open = deepcopy(w)
    r_open = w_open.step('nadia', open_view, proposal=proposal)
    open_logged = w_open.people['nadia'].log[-1]['proposal'] == proposal
    cold_open = cold(w_open)
    check(r_open.issued == tuple(row['marks']) and bool(r_open.issued)
          and r_open.result.made and not r_open.motion.blocked
          and bool(r_open.motion.via) and open_logged, 'open prior gesture')

    w_exhausted = deepcopy(w)
    w_exhausted.bodies['nadia'].stamina = 0
    r_exhausted = w_exhausted.step('nadia', open_view, proposal=proposal)
    exhausted_logged = w_exhausted.people['nadia'].log[-1]['proposal'] == proposal
    cold_exhausted = cold(w_exhausted)
    check(r_exhausted.issued == () and not r_exhausted.result.made
          and exhausted_logged, 'exhausted issued')

    w_busy = deepcopy(w)
    r_busy = w_busy.step('nadia', open_view, proposal=proposal, busy=True)
    busy_logged = w_busy.people['nadia'].log[-1]['proposal'] == proposal
    cold_busy = cold(w_busy)
    check(r_busy.issued == () and not r_busy.result.made and busy_logged,
          'busy issued')

    option_ids = {o['option_id'] for o in options}
    stale_ref = next(i for i in w.people['nadia'].germ.history
                     if i not in row['orientations'])
    stale_id = digest(asdict(w.people['nadia'].germ.history[stale_ref]))
    check(stale_id not in option_ids, 'stale id not stale')
    unrelated_at = next(i for i in w.people['nadia'].germ.history
                        if i not in row['orientations'])
    rejections = [
        _reject(deepcopy(w), 'nadia', open_view,
                dict(proposal, packet=digest('wrong')), 'wrong_digest'),
        _reject(deepcopy(w), 'nadia', open_view,
                dict(proposal, practical_option_id=stale_id), 'foreign_stale_option_id'),
        _reject(deepcopy(w), 'nadia', open_view,
                dict(proposal, course_orientation=unrelated_at), 'unrelated_orientation'),
        _reject(deepcopy(w), 'nadia', open_view,
                dict(proposal, course_orientation=True), 'bool_orientation'),
        _reject(deepcopy(w), 'nadia', open_view,
                dict(proposal, course_orientation='WITHHOLD'), 'literal_tag'),
        _reject(deepcopy(w), 'nadia', open_view,
                dict(proposal, gate=True), 'gate_true'),
        _reject(deepcopy(w), 'nadia', open_view,
                dict(proposal, take=[[packet['at'], 0, 1]]), 'mixed_take'),
        _reject(deepcopy(w), 'nadia', view(place='elsewhere', milieu=('play',)),
                proposal, 'wrong_site'),
        _reject(deepcopy(w_open), 'nadia', open_view,
                proposal, 'reused_packet_after_settlement'),
    ]

    return dict(
        routine=dict(beats=beats, packets=packets, opened=opened),
        gate_clash=dict(packet_digest=digest(packet), options=len(options),
                        option_id=row['option_id'], source=row['source'],
                        marks=row['marks'], orientations=row['orientations'],
                        proposal=proposal),
        tense=dict(ref=r_tense.ref, issued=list(r_tense.issued),
                   made=r_tense.result.made, blocked=list(r_tense.motion.blocked),
                   via=list(r_tense.motion.via), gate_intact=gates_same,
                   closed=center_after.closed(tense_view), proposal_logged=tense_logged,
                   cold=cold_tense),
        open=dict(ref=r_open.ref, issued=list(r_open.issued), marks=row['marks'],
                  made=r_open.result.made, blocked=list(r_open.motion.blocked),
                  via=list(r_open.motion.via), proposal_logged=open_logged,
                  cold=cold_open),
        exhausted=dict(ref=r_exhausted.ref, issued=list(r_exhausted.issued),
                       made=r_exhausted.result.made, proposal_logged=exhausted_logged,
                       cold=cold_exhausted),
        busy=dict(ref=r_busy.ref, issued=list(r_busy.issued),
                  made=r_busy.result.made, proposal_logged=busy_logged,
                  cold=cold_busy),
        rejections=rejections,
    )


def _calm_world(sensing=True):
    w = World('mother', 'nadia')
    w.bodies['nadia'].levels = {'n': 50, 'c': 50}
    w.bodies['nadia'].sensing = sensing
    w.step('mother', view('play', 'home', matter=('na', 'la', 'ti', 'so', 'na'),
                          pulse=('na',)), write='care_trace', duration=2)
    return w


def _calm_step(delta=None, sensing=True):
    w = _calm_world(sensing)
    kwargs = {} if delta is None else {'delta': delta}
    r = w.step('nadia', view('play', 'home'), read='care_trace',
               counter='care_trace', load=0, **kwargs)
    return w, r


def _calm_body():
    w_none, r_none = _calm_step(None, True)
    check(r_none is not None and bool(r_none.view.matter)
          and r_none.view.matter == w_none.traces['care_trace'].words,
          'real read')
    check(r_none.result.strain == (0, 0, 0) and r_none.issued == ()
          and r_none.result.changes == ()
          and w_none.bodies['nadia'].levels == {'n': 50, 'c': 50}
          and w_none.people['nadia'].packet() is None, 'same encounter no changes')

    w_zero, r_zero = _calm_step({'n': 0, 'c': 0}, True)
    check(r_zero is not None and r_zero.result.changes == ()
          and r_zero.issued == () and r_zero.result.strain == (0, 0, 0)
          and w_zero.bodies['nadia'].levels == {'n': 50, 'c': 50}
          and w_zero.people['nadia'].packet() is None, 'zero change')

    w_delta, r_delta = _calm_step({'n': 15, 'c': -5}, True)
    expected = (('c', 50, 45), ('n', 50, 65))
    check(r_delta is not None and r_delta.result.strain == (0, 0, 0)
          and r_delta.issued == () and r_delta.result.changes == expected
          and w_delta.bodies['nadia'].levels == {'n': 65, 'c': 45},
          'calm delta')
    packet = w_delta.people['nadia'].packet()
    check(packet is not None, 'calm packet missing')
    result_json = json.loads(json.dumps(r_delta.result.changes))
    check(packet['changes'] == result_json, 'packet changes JSON')
    check(packet.get('practical_options') == [], 'option without history')
    check(not r_delta.motion.contenders and not r_delta.motion.rivals,
          'delta not uncontradicted')
    cold_delta = cold(w_delta)

    w_missing, r_missing = _calm_step({'n': 15, 'c': -5}, False)
    check(r_missing is None, 'missing sensing receipt')
    check(w_missing.bodies['nadia'].levels == {'n': 65, 'c': 45},
          'missing sensing body')
    check(len(w_missing.people['nadia'].log) == 0
          and not w_missing.people['nadia'].germ.history
          and w_missing.people['nadia'].packet() is None, 'missing sensing local')
    check(w_missing.events[-1].get('received') is False,
          'missing sensing event')
    cold_missing = cold(w_missing)

    base = _calm_world(True)

    def remove_sensing(s):
        old = s.bodies['nadia'].sensing
        s.bodies['nadia'].sensing = False
        return old

    def restore_sensing(s, old):
        s.bodies['nadia'].sensing = old

    def follow(s):
        r = s.step('nadia', view('play', 'home'), read='care_trace',
                   counter='care_trace', load=0, delta={'n': 15, 'c': -5})
        p = s.people['nadia'].packet()
        return dict(received=r is not None,
                    issued=None if r is None else list(r.issued),
                    changes=None if r is None else [list(row) for row in r.result.changes],
                    levels=dict(s.bodies['nadia'].levels),
                    packet_changes=None if p is None else p['changes'],
                    options=None if p is None else p['practical_options'],
                    log=len(s.people['nadia'].log),
                    event_flag=s.events[-1].get('received'))

    body_fork = fork(base, remove_sensing, restore_sensing, follow)
    check(body_fork['whole']['received'] and not body_fork['cut']['received'],
          'fork sensing observation')
    check(body_fork['whole']['changes'] == result_json
          and body_fork['cut']['changes'] is None, 'fork changes')
    check(body_fork['whole']['levels'] == {'n': 65, 'c': 45}
          and body_fork['cut']['levels'] == {'n': 65, 'c': 45}, 'fork levels')
    check(body_fork['whole']['packet_changes'] == result_json
          and body_fork['cut']['packet_changes'] is None, 'fork packet')
    check(body_fork['whole']['options'] == [] and body_fork['cut']['options'] is None,
          'fork options')
    check(body_fork['whole']['log'] == 1 and body_fork['cut']['log'] == 0,
          'fork receipt')

    return dict(
        levels={'n': 50, 'c': 50}, delta_kwargs={'n': 15, 'c': -5},
        no_change=dict(strain=list(r_none.result.strain), changes=[],
                       issued=list(r_none.issued), packet=False,
                       read=list(r_none.view.matter)),
        zero_change=dict(strain=list(r_zero.result.strain), changes=[],
                         issued=list(r_zero.issued), packet=False),
        delta=dict(strain=list(r_delta.result.strain),
                   changes=[list(row) for row in r_delta.result.changes],
                   result_changes_json=result_json,
                   packet_changes=packet['changes'],
                   options=packet['practical_options'],
                   levels=dict(w_delta.bodies['nadia'].levels),
                   issued=list(r_delta.issued), cold=cold_delta),
        missing_sensing=dict(result=None, levels=dict(w_missing.bodies['nadia'].levels),
                             log=len(w_missing.people['nadia'].log),
                             packet=False,
                             event_received=w_missing.events[-1].get('received'),
                             cold=cold_missing),
        fork=body_fork,
    )


def _neutral_tie_world():
    wh = World(A, B, C)
    prior(wh, B)
    wh.press = Press(A, {A: 9, B: 2}, {x: 'commission', y: 'open', z: 'transfer'})
    wh.press.operate(wh, A, B, view(place='bench', milieu=('play', 'guarded'), pulse=(x,)))
    wh.press.print(wh, B, 0, view(place='type'))
    wh.press.read(wh, A, 0, view('brass', 'bench'))
    hand(wh)
    r_done = None
    for _ in range(2):
        wh.press.operate(wh, A, B, view(place='bench', milieu=('play', 'shared'), pulse=(y,)))
        idx = len(wh.press.sheets) - 1
        wh.press.print(wh, B, idx, view(place='type'))
        r_done = wh.press.read(wh, A, idx, view('play', 'bench'))
    check(r_done is not None and r_done.issued == F, 'r_done')
    return wh


def _focal_economy():
    w = _neutral_tie_world()
    neutral_packets = 0
    first_packet = None
    first_r = None
    first_at = None
    for i in range(8):
        r = w.press.operate(w, A, B, view(place='bench', milieu=('play',)))
        check(r.issued == (), 'neutral issued')
        check(len(r.motion.contenders) >= 2, 'neutral live')
        packet = w.people[A].packet()
        if packet is not None:
            neutral_packets += 1
            if first_packet is None:
                first_packet, first_r, first_at = packet, r, i
        if i == 3:
            unrelated = w.step(A, view('broken', 'west'))
            check(unrelated.issued == () and not unrelated.motion.via,
                  'unrelated neutral')
            check(w.people[A].packet() is None, 'unrelated neutral packet')
    check(neutral_packets == 1 and first_at == 0 and first_packet is not None,
          'neutral sparsity')
    live_marks = set(first_r.motion.contenders)
    options = first_packet.get('practical_options', [])
    option_marks = [tuple(o['marks']) for o in options]
    check(set(option_marks) == live_marks == {(x,), (y,)}, 'options must cover both live handles')
    cold_neutral = cold(w)

    one = _neutral_tie_world()
    one.press.covered.append(y)
    controls = one.press.controls(A)
    check(len(controls) == 1 and controls[0] == x, 'one control')
    r_one = one.press.operate(one, A, B, view(place='bench', milieu=('play',)))
    check(r_one.issued == (x,) and r_one.result.made, 'one route issued')
    check(len(r_one.motion.contenders) == 1
          and r_one.motion.contenders[0] == r_one.issued, 'one route rivals')
    check(one.people[A].packet() is None, 'one route packet')

    changed = _neutral_tie_world()
    changed.press.operate(changed, A, B, view(place='bench', milieu=('play',)))
    check(changed.people[A].packet() is not None, 'baseline tie packet')
    changed.bodies[A].levels = {'n': 50, 'c': 50}
    changed_packets = 0
    wake = None
    wake_at = None
    first_changed_r = None
    for i in range(8):
        r_changed = changed.press.operate(
            changed, A, B, view(place='bench', milieu=('play',)),
            delta={'n': 15, 'c': -5})
        check(r_changed.issued == (), 'changed issued')
        check(len(r_changed.motion.contenders) >= 2, 'changed live')
        if first_changed_r is None:
            first_changed_r = r_changed
        packet = changed.people[A].packet()
        if packet is not None:
            changed_packets += 1
            if wake is None:
                wake, wake_at = packet, i
    check(changed_packets == 1 and wake_at == 0 and wake is not None,
          'changed wake once')
    check(wake['changes'] == [['c', 50, 45], ['n', 50, 65]], 'changed changes')
    cold_changed = cold(changed)

    shared, k1, k2, H = _two_center_person()
    arm4 = view('play', 'commons', milieu=('hall', 'play'),
                matter=('oh',), sample=(1, 5, 15))
    shared_packets = 0
    shared_first = None
    shared_first_r = None
    shared_first_at = None
    for i in range(8):
        r_shared = shared.step(A, arm4)
        check(len(r_shared.motion.contenders) >= 2, 'shared live')
        check(r_shared.issued == ('oh',)
              and all(c[:1] == ('oh',) for c in r_shared.motion.contenders),
              'shared oh prefix')
        packet = shared.people[A].packet()
        if packet is not None:
            shared_packets += 1
            if shared_first is None:
                shared_first, shared_first_r, shared_first_at = packet, r_shared, i
        if i == 3:
            unrelated = shared.step(A, view('broken', 'elsewhere'))
            check(unrelated.issued == () and not unrelated.motion.via,
                  'unrelated shared')
            check(shared.people[A].packet() is None, 'unrelated shared packet')
    check(shared_packets == 1 and shared_first_at == 0 and shared_first is not None,
          'shared sparsity')
    check(len(shared_first.get('spans', [])) == 2, 'shared spans')
    cold_shared = cold(shared)

    fork_base = _neutral_tie_world()
    stock_before = dict(fork_base.press.stock)
    sheets_before = len(fork_base.press.sheets)

    def remove_handle(s):
        s.press.covered.append(y)
        return y

    def restore_handle(s, handle):
        s.press.covered.remove(handle)

    def follow(s):
        v = view(place='bench', milieu=('play',))
        check(v.pulse == (), 'pulse present')
        r = s.press.operate(s, A, B, v)
        return dict(issued=list(r.issued), made=r.result.made,
                    contenders=[list(c) for c in r.motion.contenders],
                    controls=list(s.press.controls(A)), stock=dict(s.press.stock),
                    sheets=len(s.press.sheets), key=s.press.key,
                    packet=s.people[A].packet() is not None)

    live_fork = fork(fork_base, remove_handle, restore_handle, follow)
    check(live_fork['whole']['issued'] == [], 'fork whole silent')
    check(live_fork['cut']['issued'] == [x], 'fork cut issued')
    check(live_fork['whole']['controls'] == [x, y]
          and len(live_fork['whole']['contenders']) >= 2, 'fork whole controls')
    check(live_fork['cut']['controls'] == [x]
          and live_fork['cut']['contenders'] == [[x]], 'fork cut controls')
    check(live_fork['whole']['stock'] == stock_before
          and live_fork['whole']['sheets'] == sheets_before, 'fork stock intact')
    check(live_fork['cut']['stock'][A] == stock_before[A] - 1
          and live_fork['cut']['stock'][B] == stock_before[B]
          and live_fork['cut']['sheets'] == sheets_before + 1, 'fork cut means')
    check(live_fork['whole']['key'] == live_fork['cut']['key'] == fork_base.press.key,
          'fork key')
    check(live_fork['whole']['packet'] and not live_fork['cut']['packet'], 'availability vs focus')

    return dict(
        neutral_tie=dict(packets=neutral_packets, first_at=first_at,
                         issued=list(first_r.issued),
                         contenders=[list(c) for c in first_r.motion.contenders],
                         option_marks=[list(m) for m in option_marks],
                         option_ids=[o['option_id'] for o in options],
                         options_live=all(m in live_marks for m in option_marks),
                         covers_all_live=set(option_marks) == live_marks,
                         cold=cold_neutral),
        one_route=dict(covered=[y], controls=list(controls),
                       issued=list(r_one.issued),
                       contenders=[list(c) for c in r_one.motion.contenders],
                       made=r_one.result.made, packet=None),
        changed_body=dict(levels={'n': 50, 'c': 50},
                          delta={'n': 15, 'c': -5}, packets=changed_packets,
                          wake_at=wake_at, wake_changes=wake['changes'],
                          issued=list(first_changed_r.issued),
                          contenders=[list(c) for c in first_changed_r.motion.contenders],
                          cold=cold_changed),
        shared_prefix=dict(packets=shared_packets, first_at=shared_first_at,
                           issued=list(shared_first_r.issued),
                           contenders=[list(c) for c in shared_first_r.motion.contenders],
                           spans=shared_first.get('spans'), cold=cold_shared),
        fork=live_fork,
        fork_stock_before=stock_before,
    )


def frontier():
    result = dict(
        practical_options=_practical_options(),
        calm_body=_calm_body(),
        focal_economy=_focal_economy(),
        blockers=[],
    )
    return json.loads(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    print(digest(frontier()))
