"""Counterhistories cut live material only. Preserve every local receipt."""
from copy import deepcopy
from dataclasses import asdict

from germ import digest
from verify import check, fork


def undo(w, who, at, member, exercise):
    def terms(s):
        p = s.people[who]
        return p.germ.phrasing if member == 'exercise' else p.ruh.passages

    def replace(s, item):
        d = terms(s)
        d[at] = item
        items = sorted(d.items())
        d.clear()
        d.update(items)
    return fork(w, lambda s: terms(s).pop(at), replace, exercise)


def old_field(w, a, play):
    def remove(s):
        links = s.people[a].ruh.links
        old = links[:]
        links.clear()
        return old
    result = fork(w, remove, lambda s, x: s.people[a].ruh.links.extend(x),
                  lambda s: play(s, 0, 3))
    check(result['whole'][2][1] and not result['cut'][2][1] and
          result['cut'][0][1] == result['whole'][0][1], 'field bypass')
    return result


def before_skill(w, n, play):
    tired, absent = deepcopy(w), deepcopy(w)
    tired.bodies[n].stamina = 0
    absent.bodies[n].sensing = False
    before = digest(absent.people[n].state())
    play(tired, 2, 1)
    play(absent, 2, 1)
    t = tired.people[n].turns[tired.tick]
    check(t.motion and not t.act and not tired.germs[n].phrasing,
          'unperformed sound became a power')
    check(before == digest(absent.people[n].state()), 'false reception')
    return dict(heard=t.heard.words, motion=asdict(t.motion), made=t.act,
                ungained=not tired.germs[n].phrasing, silent_state=before)


def next_voice(w, n, base, play):
    def encounter(s):
        acts = play(s, 11, 2)
        t = s.people[n].turns[base+11]
        return dict(acts=acts, motion=asdict(t.motion) if t.motion else None)

    variation = undo(w, n, base+2, 'passage', encounter)
    whole = undo(w, n, base+8, 'exercise', encounter)
    check(variation['whole'] == whole['whole'] and variation['whole']['acts'][1][1],
          'no further uptake')
    check(not variation['cut']['motion'] and whole['cut']['motion'] and
          not variation['cut']['acts'][0][0] and not whole['cut']['acts'][0][0],
          'transported relation and executable means collapsed')
    return dict(variation=variation, means=whole)


def offering(w, other, a, play):
    def first(s):
        acts = play(s, 0, 3)
        t = s.people[a].turns[s.tick-1]
        return dict(acts=acts, heard=t.heard.words, motion=asdict(t.motion))

    reordered = first(other)
    intact = first(deepcopy(w))
    when = intact['motion']['circuit'][1]

    group = next(k for k, c in w.germs[a].centers.items() if when in c.members)

    def members(s):
        return s.germs[a].centers[group].members

    index = members(w).index(when)
    result = fork(w, lambda s: members(s).pop(index),
                  lambda s, x: members(s).insert(index, x), first)
    check(result['cut'] == reordered and result['whole'] == intact
          and intact['heard'] == reordered['heard']
          and intact['acts'][0] == reordered['acts'][0]
          and reordered['acts'][1][0] == intact['motion']['target']
          and not reordered['acts'][2][1], 'automatic invitation')
    result['reordered'] = reordered
    return result
