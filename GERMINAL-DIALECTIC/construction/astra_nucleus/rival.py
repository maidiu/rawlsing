"""The observer can distinguish the live producer from exact playback."""
from life import M, R, ROOM, DATA, histories, circulate, turn, view
from germ import digest
from support import need, cut, replays


def passage(w, recording=None):
    for i, task in enumerate(DATA['tasks']):
        w.window()
        site = 'work-' + str(i)
        w.calculate(M, site, task)
        if recording is None:
            circulate(w, site)
        else:
            for entry in recording[i]['events']:
                mark = entry['mark']
                need(mark in w.surfaces[site].marks, 'foreign recording')
                w.step(M, view('play', site, milieu=ROOM, beside=(mark,),
                               matter=entry['issued']))
                w.advance(1)
    logs = {actor: digest(w.people[actor].log) for actor in (M, R)}
    return dict(logs=logs, end=turn(w, present=False))


def remove(w):
    g = w.people[R].germ
    links, = [c.contacts for c in g.centers.values() if c.gates]
    saved = links.pop()
    return lambda: links.append(saved)


def compare(meetings):
    w, copy = histories(), histories()
    full, played = passage(w), passage(copy, meetings)
    need(full['logs'][M] == played['logs'][M] and full['logs'][R] != played['logs'][R],
         'different producer, identical local history')
    need(full['end'] == played['end'], 'playback parity')
    record = cut(histories(), remove, passage)
    need(record['intact_observation'] == full, 'source arm')
    lost = record['cut_observation']['end']
    need(not lost['attempt'] and lost['sale'] and lost['old'] == full['end']['old'],
         'earlier contact in other participant')
    return dict(actual=full, copy=played), record, replays(w)+replays(copy)
