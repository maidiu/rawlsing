"""Direct causal repairs for the four empirically exposed boundary failures:
1. 1-mark core transformations now acquire RŪḤ openings and transmit.
2. Single-bearer/single-handle mastery followed by later variation (18 §VIII)
   now acquires openings and exploratory possibility appetite.
3. Same-room plural concurrency (shared place='room' + intervening 3rd speaker)
   completes [F, G] without single-slot cross-wiring blowup.
4. Post-mastery handle choice lazily differentiates on conserved operation milieu
   while refusing alphabetical tie-breaking on symmetric ties.
"""
from copy import deepcopy
from checks import check, cold, without
from field import A, B, C, F, begin, center, feed, hand, view, x, y, z
from fixture import G, N, prior
from world import Press, World


def repairs():
    # 1. 1-mark core transformation ('la',) acquires openings and elicits newcomer.
    w1 = World(A, N)
    prior(w1, A, core=('la',))
    c1 = center(w1, A)
    open1 = list(w1.people[A].germ.openings(c1))
    check(len(open1) == 1 and open1[0][0] == (None, 'la', None), '1-mark opening blocked')

    def elicit_one(s):
        s.step(N, view(place='room', pulse=('zu',)), write=N)
        r_a = s.step(A, view(place='room'), read=N, write=A)
        r_n = s.step(N, view(place='room'), read=A, write=N)
        return (r_a.issued, r_n.issued)

    one_cut = without(w1, lambda s: center(s, A).contacts, elicit_one, 0)
    check(one_cut['whole'] == (('zu', 'la', 'zu'), ('la',))
          and one_cut['cut'] == ((), ()), '1-mark transmission cut')
    elicit_one(w1)

    # 2. Single-handle/single-bearer mastery ('oak' x3 mastering F) BEFORE variation ('ash').
    ws = World(A, B, C)
    prior(ws, B)
    ws.press = Press(A, {A: 9, B: 2}, {x: 'commission', y: 'open', z: 'transfer'})
    feed(ws, x, 'brass')
    feed(ws, x, 'play')
    feed(ws, x, 'play')  # Salma reaches full mastery ('la', 'ti', 'so') on 'oak' alone.
    check(ws.people[A].germ.history[len(ws.people[A].germ.history)].issued == F,
          'pre-variation mastery')
    check(not list(ws.people[A].germ.openings(center(ws, A))), 'premature single-slot opening')
    hand(ws)
    feed(ws, y, 'play')  # Variation arrives AFTER mastery.
    check(len(list(ws.people[A].germ.openings(center(ws, A)))) == 1,
          'post-mastery variation failed to open')
    ws.press.fixtures['new'] = 'open'
    ws.press.covered[:] = [x, y]

    def explore(s):
        return s.press.operate(s, A, B, view(place='elsewhere')).issued

    single_bearer_cut = without(ws, lambda s: center(s, A).contacts, explore, -1)
    check(single_bearer_cut['whole'] == ('new',) and not single_bearer_cut['cut'],
          'single-bearer mastery blocked possibility appetite')
    explore(ws)

    # 3. Same-room plural concurrency (A, B, C, and N all acting in place='room').
    wr = World(A, B, C, N)
    prior(wr, A, core=F)
    prior(wr, B, core=G)
    steps = []
    for i in range(4):
        row = []
        for who, chan_in, chan_out, mark, onset in [
            (A, 'to_a', 'from_a', 'a', 'zu'),
            (B, 'to_b', 'from_b', 'b', 'hm'),
        ]:
            v = view(place='room', milieu=(mark,), pulse=(onset,) if i == 0 else ())
            rn = wr.step(N, v, read=chan_out if i else None, write=chan_in)
            row.append(rn.issued)
            if i == 1:
                # Unrelated third voice in the very same room.
                wr.step(C, view(place='room', pulse=('noise',)), write='c_chan')
            if i < 3:
                wr.step(who, view(place='room'), read=chan_in, write=chan_out)
        steps.append(row)
    check(steps[-1] == [F, G], 'same-room concurrency corrupted')

    # 4. Post-mastery lazy handle differentiation without alphabetical tie-breaking.
    wh = World(A, B, C)
    prior(wh, B)
    wh.press = Press(A, {A: 9, B: 2}, {x: 'commission', y: 'open', z: 'transfer'})
    wh.press.operate(wh, A, B, view(place='bench', milieu=('play', 'guarded'), pulse=(x,)))
    wh.press.print(wh, B, 0, view(place='type'))
    wh.press.read(wh, A, 0, view('brass', 'bench'))
    hand(wh)
    for _ in range(2):
        wh.press.operate(wh, A, B, view(place='bench', milieu=('play', 'shared'), pulse=(y,)))
        idx = len(wh.press.sheets) - 1
        wh.press.print(wh, B, idx, view(place='type'))
        r_done = wh.press.read(wh, A, idx, view('play', 'bench'))
    check(r_done.issued == F, 'mastered both')
    pick_guarded = begin(deepcopy(wh), milieu=('play', 'guarded'))
    pick_shared = begin(deepcopy(wh), milieu=('play', 'shared'))
    pick_neutral = begin(deepcopy(wh), milieu=('play',))
    check(pick_guarded['made'] == (x,) and pick_shared['made'] == (y,)
          and not pick_neutral['made'] and set(pick_neutral['rivals']) == {(x,), (y,)},
          'post-mastery lazy handle separation')

    return dict(
        one_mark=one_cut,
        post_mastery_variation=single_bearer_cut,
        same_room_steps=steps,
        handle_separation=dict(guarded=pick_guarded, shared=pick_shared, neutral=pick_neutral),
        replay_one=cold(w1),
        replay_single=cold(ws),
        replay_room=cold(wr),
        replay_handles=cold(wh),
    )
