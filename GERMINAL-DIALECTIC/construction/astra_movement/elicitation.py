"""Starting at 66. The material supplies two free onsets and one strip."""
from copy import deepcopy
from dataclasses import asdict
import json
from pathlib import Path
import sys

from continuation import continuation
from germ import Breath, digest
from listening import compare
from movement import A, run
from participation import participation
from verify import check
from voicing_cuts import before_skill, next_voice, offering, old_field, undo
from world import Body

N, S = 'Rima', 'Sami'


def elicit(w, view, data, other):
    base = w.tick + 1
    w.arrive(N, Body())
    other.arrive(N, Body())
    start = deepcopy(w)
    strip = view('broken', data['strip'])

    def play(s, first, count, *, onset=data['onset'], busy=True):
        out = []
        for i in range(first, first+count):
            a, b = (A, N) if i < 10 else (N, S)
            left = strip if i == 0 else Breath()
            pulse = (onset,) if i == 0 and onset else (data['other'],) if i == 10 else ()
            paid = (A,) if i == 5 and busy else ()
            acts = s.beat(a, b, left, Breath(pulse), occupied=paid)
            out.append(tuple(act.words if act else None for act in acts))
        return out

    out = dict(first=base, earlier=old_field(w, A, play))
    out['offering'] = offering(w, other, A, play)
    bare = play(deepcopy(w), 0, 3, onset=None)
    out['without_onset'] = bare
    acts = play(w, 0, 2)
    out['first_reach'] = before_skill(w, N, play)
    check(bare[1][0] == out['first_reach']['motion']['target'] and not bare[2][1],
          'bare material')
    acts += play(w, 2, 3)
    out['continuous'] = play(deepcopy(w), 5, 2, busy=False)
    acts += play(w, 5, 1)
    out['initiation'] = undo(w, N, base+4, 'passage', lambda s: play(s, 6, 3))
    acts += play(w, 6, 1)
    out['answer'] = undo(w, A, base+5, 'passage', lambda s: play(s, 7, 2))
    acts += play(w, 7, 1)
    out['growth'] = undo(w, N, base+4, 'exercise', lambda s: play(s, 8, 1))
    acts += play(w, 8, 2)
    f = bare[1][0]
    check(acts[2][1] == f[:1] and acts[4][1] == f[:2] and acts[8][1] == f,
          'incremental exercise')
    check(out['continuous'][1][1] == f and not acts[5][0] and
          acts[6][1] == acts[2][1] and acts[7][0] == acts[3][0], 'no reopening')
    check(not out['initiation']['cut'][0][1] and not out['answer']['cut'][0][0]
          and out['growth']['cut'][0][1] == f[:2], 'bypass')
    out['listening'] = compare(start, w, A, N, data, play)
    w.arrive(S, Body())
    acts += play(w, 10, 1)
    out['transport'] = next_voice(w, N, base, play)
    acts += play(w, 11, 3)
    check(acts[11][0] == acts[10][1] + f + acts[10][1] and
          acts[12][1] == f[:1] and acts[13][0] == acts[3][0], 'no further participation')
    out['acts'] = acts
    out['passages'] = {p: {ref: asdict(q) for ref, q in w.people[p].ruh.passages.items()}
                       for p in (A, N, S)}
    return out


if __name__ == '__main__':
    root = Path(__file__).resolve().parent

    def load(name):
        return json.loads((root / (name+'.json')).read_bytes())

    def onward(w, view):
        other = deepcopy(w)
        before = continuation(w, view)['guides']
        after = continuation(other, view, guide_order=(0, 2, 1))['guides']
        for s in (w, other):
            participation(s, view, load('ruh_material'))
        check(w.bodies == other.bodies and w.germs[A].powers() == other.germs[A].powers()
              and w.people[A].ruh.links == other.people[A].ruh.links, 'unequal means')
        paths = [[e['used'] for e in seq] for seq in (before, after)]
        check(sorted(paths[0]) == sorted(paths[1]) and paths[0] != paths[1], 'inventory')
        result = elicit(w, view, load('sounds'), other)
        result['offering']['paths'] = paths
        return result

    def replay():
        result = run(load('life'), load('proposal'), onward=onward)
        return {k: result[k] for k in ('continuation', 'replay', 'final')}

    record = replay()
    check(record == replay(), 'different cold runs')
    raw = (json.dumps(record, sort_keys=True, indent=2)+'\n').encode()
    path = root / 'elicitation.json'
    if '--write' in sys.argv:
        path.write_bytes(raw)
    else:
        check(path.read_bytes() == raw, 'receipt differs')
    print(digest(record))
