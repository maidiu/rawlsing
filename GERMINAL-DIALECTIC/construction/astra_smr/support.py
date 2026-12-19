from copy import deepcopy
import json

from interval import Participant
from germ import digest


def need(test, label):
    if not test:
        raise ValueError(label)


def replays(world):
    out = []
    for p in world.people.values():
        log = json.loads(json.dumps(p.log))
        live = p.state()
        cold = Participant.replay(log).state()
        a, b = digest(live), digest(cold)
        need(a == b, 'replay digest differs')
        need(json.loads(json.dumps(live)) == json.loads(json.dumps(cold)),
             'replay state differs')
        out.append((a, b))
    return out


def cut(world, remove, act):
    start = digest(world.state())
    full, restored = deepcopy(world), deepcopy(world)
    undo = remove(restored)
    arm = deepcopy(restored)
    cut_start = digest(arm.state())
    need(cut_start != start, 'cut prestate unchanged')
    undo()
    need(restored.state() == world.state(), 'inverse did not restore prestate')
    before = act(full)
    removed = act(arm)
    after = act(restored)
    need(json.loads(json.dumps(before)) != json.loads(json.dumps(removed)),
         'cut observation unchanged')
    need(json.loads(json.dumps(before)) == json.loads(json.dumps(after)),
         'restored observation differs')
    finish = digest(full.state())
    restored_finish = digest(restored.state())
    need(finish == restored_finish, 'restored poststate differs')
    need(digest(world.state()) == start, 'original changed')
    return dict(before=digest(before), removed=digest(removed),
                restored=digest(after), start=start, cut_start=cut_start,
                finish=finish, restored_finish=restored_finish,
                intact_observation=before, cut_observation=removed)
