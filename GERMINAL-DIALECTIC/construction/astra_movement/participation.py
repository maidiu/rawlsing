"""Continue through the two different uses of the same second performance."""
from copy import deepcopy
from dataclasses import asdict
import json
from pathlib import Path
import sys

from aperture import aperture
from continuation import continuation
from germ import digest
from movement import A, B, run
from redirection import redirection
from verify import check, fork


def participation(w, view, data):
    for body in w.bodies.values():
        body.stamina = 32
    fresh = deepcopy(w)

    def prompt(line):
        return view('play', 'za '+line+' zo', 'za zz zo')

    def words(a):
        return a.words if a else None

    def practice(s, row, order):
        line = row['line']
        middle = ' '.join(line.split()[2:-2])
        beats = [(prompt(middle), None), (prompt(line), None),
                 (None, view('play', row['outer'])), (view('play'), None),
                 (None, view('play', row['inner'])), (view('play'), None)]
        return [tuple(map(words, s.beat(A, B, *beats[i]))) for i in order]

    out = {'practice': []}
    order = [1, 2, 3, 0, 4, 5]
    for row in data['practice']:
        linked = practice(w, row, range(6))
        copied = practice(fresh, row, order)
        line = tuple(row['line'].split())
        m, n = line[2:-2], line[3:-3]
        check(linked == [(m, None), (line, None), (None, m), (m, None),
                         (None, n), (n, None)], 'missing actual practice')
        check(copied == [linked[i] for i in order], 'different public materials')
        out['practice'].append(dict(linked=linked, copied=copied))
    powers = w.germs[A].powers()
    check(powers and powers == fresh.germs[A].powers() and w.bodies == fresh.bodies,
          'unequal powers or bodies')
    links, copies = w.people[A].ruh.links[:], fresh.people[A].ruh.links[:]
    check(links and len(links) == len(copies), 'unequal number of returns')
    out.update(powers=powers, links=links, copies=copies)
    row = data['crossing'][0]
    v = view('broken', row['line'])
    check(not w.germs[A].register(v) and not fresh.people[A].claims(v), 'old route')
    claim, = w.people[A].claims(v)
    check(claim.outer == (2, 2) and claim.inner == (3, 3) and not claim.ready,
          'no new unsupported opening')
    out['first'] = asdict(claim)
    out['redirect'] = redirection(deepcopy(w), view)
    out['aperture'] = aperture(deepcopy(w), fresh, view, row)

    def play(s, r, solo=False):
        x, _ = s.beat(A, B, view('broken', r['line']), None)
        _, y = s.beat(A, B, None, None if solo else view('play', r['inner']))
        z, _ = s.beat(A, B, view('broken'), None)
        return words(x), words(y), words(z)

    def remove(s):
        links = s.people[A].ruh.links
        old = links[:]
        links.clear()
        return old

    out['link'] = fork(w, remove, lambda s, old: s.people[A].ruh.links.extend(old),
                       lambda s: play(s, row))
    out['fresh'] = play(fresh, row)
    check(out['fresh'][0] is out['link']['cut'][0] is None, 'unearned start')
    tired, alone = deepcopy(w), deepcopy(w)
    tired.bodies[A].stamina = 0
    alone.bodies[B].access = False
    out['blocked'] = play(tired, row)
    out['absent'] = play(alone, row)
    check(tired.people[A].claims(v) == (claim,) and not out['blocked'][0], 'fatigue')
    check(out['absent'] == (out['link']['whole'][0], None, None), 'invented answer')
    out['learn'] = []
    for r in data['crossing']:
        observed = play(w, r)
        x = tuple(r['line'].split())[2:-2]
        check(observed == (x, x[3:-3], x[3:-3]), 'no mediated acquisition')
        out['learn'].append(observed)
    later = data['later']
    out['acquired'] = w.germs[A].powers()
    key, = set(out['acquired']) - set(powers)
    check(key[-2:] == (3, 3), 'wrong power')
    out['skill'] = fork(w, lambda s: s.germs[A].cuts.pop(key),
                        lambda s, old: s.germs[A].cuts.update({key: old}),
                        lambda s: play(s, later, True))
    out['solo'] = play(w, later, True)
    x = tuple(later['line'].split())[2:-2]
    check(out['solo'] == (x, None, x[3:-3]) and
          out['skill']['cut'] == (x, None, None), 'power and solicitation conflated')
    return out


if __name__ == '__main__':
    root = Path(__file__).resolve().parent

    def load(name):
        return json.loads((root / (name+'.json')).read_bytes())

    def onward(w, view):
        continuation(w, view)
        return participation(w, view, load('ruh_material'))

    def replay():
        result = run(load('life'), load('proposal'), onward=onward)
        return {k: result[k] for k in ('continuation', 'replay', 'final')}

    record = replay()
    check(record == replay(), 'different cold runs')
    raw = (json.dumps(record, sort_keys=True, indent=2)+'\n').encode()
    path = root / 'participation.json'
    if '--write' in sys.argv:
        path.write_bytes(raw)
    else:
        check(path.read_bytes() == raw, 'receipt differs')
    print(digest(record))
