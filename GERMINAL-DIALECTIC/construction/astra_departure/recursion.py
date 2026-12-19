"""Further division through recorded single transfers and a visible time refusal."""
from copy import deepcopy

from encounters import M, exchange, prepare
from support import need, replays
from material import axes


def _step(start):
    first, second = (axes(mark) for mark in start)
    return tuple(b - a for a, b in zip(first, second))


def _receipt(r):
    return dict(ref=r.ref, matter=r.view.matter, beside=r.view.beside,
                target=r.motion.target, issued=r.issued, parents=r.motion.parents,
                made=r.result.made, effort=r.motion.effort)


def recursion():
    w = prepare()
    first = exchange(w, 'first')
    second = exchange(w, 'second')
    g = w.people[M].germ

    probe_w = deepcopy(w)
    probe_w.window()
    probe_calc = probe_w.calculate(M, 'probe', (16, 4))
    probe_marks = probe_w.surfaces['probe'].marks
    probe_g = probe_w.people[M].germ
    probe_last = probe_g.history[len(probe_g.history)]
    need(probe_calc is None and not probe_marks, 'probe marks')
    need(not probe_last.motion.target and not probe_last.issued, 'probe target')

    small_a = exchange(w, 'small-a', pair=(14, 10), playback=('20/4',))
    need(small_a['start'] == ('14/10', '19/5')
         and _step(small_a['start']) == (5, -5), 'small-a start')
    need(small_a['reply'] == () and small_a['seen'] == ('20/4',),
         'small-a playback')
    need(not small_a['attempt'] and not small_a['issued'], 'small-a resumption')
    small_a_last = g.history[len(g.history)]
    need(not small_a_last.motion.target and not small_a_last.issued,
         'small-a last receipt')

    small_b = exchange(w, 'small-b', pair=(15, 10), playback=('21/4',))
    need(small_b['start'] == ('15/10', '20/5')
         and _step(small_b['start']) == (5, -5), 'small-b start')
    need(small_b['reply'] == () and small_b['seen'] == ('21/4',),
         'small-b playback')
    continued = ('22/3', '23/2', '24/1', '25/0')
    need(small_b['attempt'] == continued and small_b['issued'] == continued,
         'small-b resumption')
    need(small_b['remaining'] == 7, 'small-b minutes')
    small_b_last = g.history[len(g.history)]
    need(small_b_last.motion.target == continued
         and small_b_last.issued == continued, 'small-b last receipt')

    now_calc = w.calculate(M, 'now', (16, 4))
    now_marks = w.surfaces['now'].marks
    now_remaining = w.free[M]
    now_last = g.history[len(g.history)]
    attempted = ('16/4', '17/3', '18/2', '19/1', '20/0')
    need(now_calc is None and not now_marks, 'now marks')
    need(now_last.motion.target == attempted and not now_last.issued,
         'now attempted target')
    need(not now_last.result.made and now_remaining == 7, 'now refused by time')

    w.window()
    later_calc = w.calculate(M, 'later', (16, 4))
    later_marks = w.surfaces['later'].marks
    later_last = g.history[len(g.history)]
    need(later_calc == (20, 18), 'later calculation')
    need(later_last.motion.target == now_last.motion.target == attempted,
         'later target')
    need(later_last.issued == later_marks == attempted, 'later marks')
    need(later_last.result.made, 'later not made')

    observations = dict(
        first=first,
        second=second,
        probe=dict(calculation=probe_calc, marks=probe_marks,
                   receipt=_receipt(probe_last)),
        small_a=dict(small_a, step=_step(small_a['start']),
                     receipt=_receipt(small_a_last)),
        small_b=dict(small_b, step=_step(small_b['start']),
                     receipt=_receipt(small_b_last)),
        now=dict(calculation=now_calc, marks=now_marks,
                 remaining=now_remaining, receipt=_receipt(now_last)),
        later=dict(calculation=later_calc, marks=later_marks,
                   remaining=w.free[M], receipt=_receipt(later_last)),
    )
    return observations, replays(probe_w) + replays(w)
