import passage
import support


def _ref2(w):
    hits = [e['issued'] for e in w.events
            if e.get('actor') == passage.M and str(e.get('ref')) == '2']
    support.need(len(hits) == 1, 'mariam ref 2')
    return hits[0]


def limits():
    out, pairs = {}, []

    w = passage.formation(width=2)
    passage.batch(w)
    passage.invitation(w, pair=(8, 32))
    a, b = passage.exchange(w)
    f = passage.onwards(w)
    support.need(a == ('18/22', '28/12'), 'width2 offer')
    support.need(b == ('38/2',), 'width2 exercise')
    support.need(f['calc'] == (24, 6), 'width2 calc')
    out['width2'] = {'a': a, 'b': b, 'calc': f['calc']}
    pairs.extend(support.replays(w))

    w = passage.formation(practice=[[11, 24], [11, 32]])
    passage.batch(w)
    passage.invitation(w)
    a, b = passage.exchange(w)
    support.need(not a, 'same pin offer')
    out['same_pin'] = {'offer': a, 'exercise': b}
    pairs.extend(support.replays(w))

    live = passage.formation()
    ctrl = passage.formation(offer='aligned')
    support.need(live.people[passage.M].state() == ctrl.people[passage.M].state(),
                 'baseline mariam state')
    support.need(live.people[passage.S].state() != ctrl.people[passage.S].state(),
                 'baseline salwa state')
    base = (_ref2(live), _ref2(ctrl))
    support.need(base[0] == base[1], 'baseline ref2')
    pairs.extend(support.replays(live))
    pairs.extend(support.replays(ctrl))

    vlive = passage.formation(practice=[[10, 24], [15, 32]])
    vctrl = passage.formation(practice=[[10, 24], [15, 32]], offer='aligned')
    support.need(vlive.people[passage.M].state() != vctrl.people[passage.M].state(),
                 'varied mariam state')
    varied = (_ref2(vlive), _ref2(vctrl))
    support.need(varied[0] != varied[1], 'varied ref2')
    pairs.extend(support.replays(vlive))
    pairs.extend(support.replays(vctrl))

    out['states'] = {'baseline_mariam_equal': True,
                     'baseline_salwa_different': True,
                     'varied_mariam_different': True,
                     'before_ref2': base, 'after_ref2': varied}
    return out, pairs
