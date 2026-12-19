"""Continue the same household. Windows, outside examples and playback live here."""
import json
from pathlib import Path

import departure
import return_kernel
return_kernel.Participant = departure.Participant
from encounter import bank, follow
from bridge import M, R, PAGE, DESK
from material import point

SCENE = json.loads(Path(__file__).with_name('scene.json').read_bytes())
COST = SCENE['cost']


def external(w, site, words):
    s = w.surfaces[site]
    s.apply(tuple(words))
    w.events.append(dict(site=site, external=words, marks=s.marks))


def prepare(practice='practice', watch=True):
    w = bank()
    w.window()
    w.lay('again', PAGE, 15, 27)
    for actor, cost in ((R, 'start'), (M, 'offer'), (R, 'work'), (M, 'offer')):
        w.turn(actor, 'again', DESK, cost=COST[cost])
    for i, (x, y, d) in enumerate(SCENE[practice] if practice else ()):
        site = 'outside-' + str(i)
        w.window()
        w.lay(site, PAGE, x, y)
        w.turn(R, site, ('hush',), begin=True, cost=COST['start'])
        external(w, site, (point((x+d, y-d)),))
        w.turn(R, site, ('hush',), moving=watch, cost=COST['work'])
    return w


def exchange(w, site, *, pair=None, playback=None, visible=True, minutes=30):
    w.window({**w.free, M: minutes})
    s = w.lay(site, PAGE, *(pair or SCENE[site]))
    a = w.turn(M, site, DESK, cost=COST['offer'])
    if playback is None:
        reply = w.turn(R, site, DESK, cost=COST['work']).issued
    else:
        external(w, site, playback)
        reply = ()
    b = w.turn(M, site, DESK, moving=visible, cost=COST['work'])
    return dict(start=a.issued, reply=reply, seen=b.view.beside,
                attempt=b.motion.target, issued=b.issued, at=b.ref,
                marks=s.marks, remaining=w.free[M])


def alone(w):
    w.window()
    answer = w.calculate(M, 'alone', SCENE['alone'])
    return dict(answer=answer, marks=w.surfaces['alone'].marks)
