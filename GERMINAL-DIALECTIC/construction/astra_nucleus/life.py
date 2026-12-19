"""Printed workings can remain in use after the account has been settled.

A board exposes each recorded pair at either of two apertures. An audible
exchange and an unfurnished page are separate opportunities. Only DUNYĀ
knows who is present, the status of the job, and the prices of the hour.
"""
from pathlib import Path
import json
import sys

import nucleus
sys.path.extend(str(nucleus.ROOT / x) for x in ('astra_return', 'astra_departure'))
import departure
departure.Participant = nucleus.Participant
from encounters import prepare, exchange, M, R, PAGE
from fixture import view
from material import axes
from household import FAC

DATA = json.loads(Path(__file__).with_name('scene.json').read_bytes())
ROOM = (DATA['ambient'],)
SITES = DATA['sites']
F = tuple(DATA['phrase'])


def histories(pressure=0):
    w = prepare()
    exchange(w, 'first')
    exchange(w, 'second')
    # Earlier witnessed performances. A pulse gives a sound, never a response.
    for i, sound in enumerate(DATA['seeds']):
        slot = 'earlier-' + str(i)
        w.step(R, view('play', slot, pulse=(sound,), milieu=ROOM))
        w.step(R, view('brass' if i == 0 else 'play', slot,
                       matter=(sound, *F, sound), milieu=ROOM))
    for i, place in enumerate(SITES):
        w.step(R, view('play', 'visit', matter=('ah',), milieu=ROOM+(place,)),
               load=int(i == pressure))
    return w


def circulate(w, site, *, visible=True, respond=True, outside=False):
    shelf = w.surfaces[site]
    out = []
    for mark in shelf.marks:
        right = axes(mark)[1]
        if right not in DATA['rows']:
            continue
        slot = SITES[DATA['rows'].index(right)]
        where = 'other-' + site if outside else site
        r = w.step(R, view('play', where, matter=(mark,), milieu=ROOM+(slot,)),
                   write='air', busy=not respond)
        m = w.step(M, view('play', where, beside=(mark,), milieu=ROOM),
                   read='air' if visible else None)
        out.append(dict(mark=mark, possible=r.motion.target, issued=r.issued,
                        blocked=r.motion.blocked, seen=m.view.matter,
                        contribution=m.issued, at=m.ref))
        w.advance(1)
    return out


def form(pressure=0, **options):
    w = histories(pressure)
    meetings = []
    for i, task in enumerate(DATA['tasks']):
        site = 'work-' + str(i)
        w.window()
        due = w.calculate(M, site, task)
        events = circulate(w, site, **options)
        meetings.append(dict(job=due, work=w.surfaces[site].marks, events=events))
    return w, meetings


def turn(w, *, minutes=30, task=None, room=ROOM, private=False, present=True):
    task = task or DATA['test']
    w.window()
    completed = w.calculate(M, 'required', task)
    old = w.surfaces['required'].marks
    w.window({**w.free, M: minutes})
    s = w.lay('loose', PAGE, *task)
    r = w.turn(M, 'loose', room, private=private, cost=15)
    # Only the final position of the free card is displayed.
    answer = ()
    if present and s.marks:
        a = w.step(R, view('play', 'loose', matter=s.marks[-1:], milieu=room))
        answer = a.issued
    sale = w.piece(M, 'rush')
    w.wait(FAC['terms']['MARIAM']['lag'])
    return dict(job=completed, old=old, attempt=r.motion.target, issued=r.issued,
                through=r.motion.parents, rivals=r.motion.rivals, answer=answer,
                sale=sale, house=w.house, purse=w.purses[M])


def reopen(w, end, *, previous=False, visible=True):
    """Either of two actual sheets goes on the same stand, without the screens."""
    site = 'required' if previous else 'loose'
    last = w.surfaces[site].marks[-1:]
    if last != (end['old'] if previous else end['issued'])[-1:] or not last:
        raise ValueError('missing sheet')
    r = w.step(R, view('play', site, matter=last, milieu=ROOM), write='air')
    m = w.step(M, view('play', site, beside=last, milieu=ROOM),
               read='air' if visible else None)
    w.advance(1)
    w.window()
    w.lay('further', PAGE, 18, 48)
    next_move = w.turn(M, 'further', ROOM, cost=15)
    return dict(shown=last, sounded=r.issued, seen=m.view.matter,
                contribution=m.issued, attempt=next_move.motion.target,
                issued=next_move.issued, through=next_move.motion.parents)
