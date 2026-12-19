"""Unseen material, author-specified test. Every movement is public."""
import json
from pathlib import Path
from copy import deepcopy
from dataclasses import dataclass

import life  # bind the common participant before the old studio is loaded
from fixture import view
from instrument import Strip
from studio import Studio
from material import Links
from support import need, replays

OBJECT = json.loads(Path(__file__).with_name('unseen').joinpath('object.json').read_bytes())


@dataclass
class Device(Strip):
    links: tuple = ()

    def sample(self):
        return self.links

    def put(self, words):
        space = Links(self.links)
        row = self.row + words
        if row and (row[0] != space.origin or any(
                space.change(a, b) is None for a, b in zip(row, row[1:]))):
            raise ValueError('not connected')
        self.row, self.moving = row, words


def device(index, extra=False, rename=False):
    path = OBJECT['paths'][index]
    exits = OBJECT['outlets'][index] + ([OBJECT['counter']] if extra else [])
    edges = [path[0]]
    for i, (a, b) in enumerate(zip(path, path[1:])):
        edges.extend((a, OBJECT['advance'], b))
        if i in exits:
            operation = OBJECT['branch'] + ('~' if rename else '')
            edges.extend((a, operation, a+'*'))
    return Device(path[0], links=tuple(edges))


def build(elsewhere, varied=False):
    w = Studio('p', 'q')
    need(all(type(p) is life.nucleus.Participant for p in w.people.values()),
         'common participant')
    # First practical means. The demonstration contains one step.
    example = Device('a', links=('a', 'a', OBJECT['advance'], 'b',
                                'b', OBJECT['advance'], 'c'))
    example.put(('a', 'b'))
    example.turn(w, 'p', 'learn', visible=False)
    voice = tuple(OBJECT['sound'])
    for start in ('i', 'u'):
        w.step('q', view('play', start, pulse=(start,)))
        pattern = 'play' if varied and start == 'u' else 'brass'
        w.step('q', view(pattern, start, matter=(start, *voice, start)))
    uses = []
    for index in (0, 1):
        item = device(index)
        place = item.start
        act = item.turn(w, 'p', place, alone=True)
        need(act.issued == tuple(OBJECT['paths'][index]), 'old movement')
        # The second participant can take up what reaches the side outlet.
        for word in item.row:
            if Links(item.links).move(word, OBJECT['branch']) is None:
                continue
            site = place+'*' if elsewhere else place
            r = w.step('q', view('play', site, matter=(word,)), write='public')
            b = w.step('p', view('play', site, beside=(word,), milieu=('room', 'breath')),
                       read='public')
            w.advance(1)
            uses.append((word, r.issued, b.issued))
    return w, uses


def run():
    out, pairs = {}, []
    for label, separate, extra, rename in (
            ('unvaried', False, False, False),
            ('one', False, False, False), ('two', False, True, False),
            ('elsewhere', True, False, False), ('renamed', False, False, True)):
        w, uses = build(separate, varied=label != 'unvaried')
        s = device(2, extra, rename)
        before = deepcopy(w)
        ordinary = deepcopy(s).turn(before, 'p', s.start, alone=True, sound='away')
        a = s.turn(w, 'p', s.start)
        out[label] = dict(uses=uses, attempt=a.motion.target, issued=a.issued,
                          through=a.motion.parents, private=ordinary.issued)
        pairs.extend(replays(w))
        pairs.extend(replays(before))
    full = tuple(OBJECT['paths'][2])
    early = full[:OBJECT['outlets'][2][0]+1]
    need(all(v['private'] == full for v in out.values()), 'private ability')
    need(all(not a and not b for _, a, b in out['unvaried']['uses']),
         'first run had no uptake')
    need(out['one']['attempt'] == out['one']['issued'] == early,
         'stop at new position')
    need(out['one']['uses'][-1][2] == tuple(OBJECT['sound']), 'participation')
    for name in ('two', 'renamed', 'elsewhere'):
        need(out[name]['uses'] == out['one']['uses'], name + ' history')
    for name in ('unvaried', 'two', 'renamed', 'elsewhere'):
        case = out[name]
        need(not case['attempt'] and not case['issued'], name + ' attempt')
        need(bool(case['through']) == (name in ('two', 'renamed')),
             name + ' historical constraint')
    return out, pairs
