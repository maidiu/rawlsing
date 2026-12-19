from life import form, turn, M, DATA
from nucleus import Participant
from support import replays,  need


def histories():
    cases, pairs = {}, []
    for name, load, options, probe in (
        ('live', 0, {}, {}),  ('switched', 1, {}, {}),
        ('outside', 0, dict(outside=True), {}),  ('unseen', 0, dict(visible=False), {}),
        ('no_reply', 0, dict(respond=False), {}),
        ('short', 0, {}, dict(minutes=14)),  ('ample', 0, {}, dict(minutes=40)),
        ('absent', 0, {}, dict(present=False)),  ('both', 0, {}, dict(private=True)),
        ('unreachable', 0, {}, dict(task=DATA['unreachable']))):
        w, meetings = form(load, **options)
        need(all(type(p) is Participant for p in w.people.values()),  'same participant')
        g = w.people[M].germ
        means = sorted(g.means(g.centers))
        cases[name] = dict(meetings=meetings, means=means, end=turn(w, **probe))
        pairs.extend(replays(w))
    return cases, pairs
