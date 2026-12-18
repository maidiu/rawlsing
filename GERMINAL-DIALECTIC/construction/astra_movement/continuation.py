"""From the last sung turn of movement.py. No fresh actor or fitted state."""
from copy import deepcopy
import json
from pathlib import Path
import sys

from germ import View, digest
from movement import A, B, center, run
from verify import check, fork
from world import Carriage

EMPTY = View((), (), ())


def continuation(w, view, *, guide_order=None):
    # Next shift. Only the bodies rest. Both parties work on differing copy.
    for body in w.bodies.values():
        body.stamina = 32

    def copy_at(name, text):
        return view(name, 'we set ' + text + ' today', 'we set wait today')

    def turn(z, left, right, edges=(), taps=()):
        bed = Carriage(edges, taps)
        g = z.germs[A]
        seen = g.differences(bed.expose(left))
        x, y = z.pair(A, B, left, copy_at('linen', right), carriage=bed)
        r = g.receipts[z.tick]
        return dict(at=z.tick, before=r.view.samples, after=r.after,
                    seen=seen, displacement=x.delta if x else None,
                    made=x.words if x else None, independent=y.words if y else None,
                    received=r.else_return.words if r.else_return else None,
                    used=r.resumed.words if r.resumed and r.resumed.via else None,
                    stamina=z.bodies[A].stamina)

    def guided(z, returns):
        guides = [('linen', 'set aside', (0, 2, 8)),
                  ('play', 'make room', (2, 5, 14)),
                  ('print', 'one breath', (6, 4, 10))]
        pairs = list(zip(guides, returns))
        if guide_order is not None:
            pairs = [pairs[i] for i in guide_order]
        return [turn(z, copy_at(name, text), other, edges)
                for (name, text, edges), other in pairs]

    def last(z, response, other='wait'):
        left = view('linen', 'we set send everything sooner through today',
                    'we set ' + other + ' today')
        return turn(z, left, response, (2, 4, 10))

    def first(z):
        return turn(z, EMPTY, 'call hold red now again', (1, 2, 15), (4, 16))

    def second(z):
        return turn(z, EMPTY, 'hold blue now', (3, 12, 11), (17, 7))

    def final(z):
        return turn(z, EMPTY, 'yellow', taps=(2, 20))

    matched = deepcopy(w)
    out = dict(guides=guided(w, ['make room', 'one breath', 'set aside']),
               echo=guided(matched, ['set aside', 'make room', 'one breath']))
    out['learned'] = center(w).state()['relations']
    # Same hands and inventory, same motions, same physical passage.
    for key in ('before', 'after', 'made', 'stamina'):
        check([t[key] for t in out['guides']] == [t[key] for t in out['echo']], key)
    check(sorted(t['received'] for t in out['guides']) ==
          sorted(t['received'] for t in out['echo']), 'unequal returned inventory')

    still = deepcopy(w)
    phrase = 'send call lift slowly again through'
    out['last'] = last(w, phrase)
    out['matched_last'] = last(matched, phrase)
    out['still_last'] = last(still, phrase, 'call')
    for key in ('made', 'independent', 'received', 'before', 'after', 'stamina'):
        check(out['last'][key] == out['still_last'][key] == out['matched_last'][key],
              'last exchange differs')
    check(w.bodies == still.bodies == matched.bodies, 'unmatched capacity')
    out['unformed'] = first(matched)
    out['dormant'] = first(still)

    def follow(z):
        return [first(z), second(z), final(z)]

    out['first_cut'] = fork(w, lambda z: center(z).relations.pop((1, 0)),
                            lambda z, item: center(z).relations.update({(1, 0): item}), follow)
    out['first'] = first(w)
    out['second'] = second(w)
    out['later'] = center(w).state()['relations']
    out['second_cut'] = fork(w, lambda z: center(z).relations.pop((1, 1)),
                             lambda z, item: center(z).relations.update({(1, 1): item}), final)

    absent = deepcopy(w)
    absent.bodies[B].access = False
    out['unanswered'] = final(absent)
    out['final'] = final(w)
    check(not out['unformed']['seen'] and out['unformed']['made'] is None,
          'exposure substituted for appropriation')
    check(out['dormant']['seen'] == out['first']['seen'] and not out['dormant']['made'],
          'discrimination compels action')
    check(out['first']['displacement'] == 6 and out['second']['displacement'] == -5
          and out['final']['displacement'] == 9 and out['final']['made'] == ('blue',)
          and out['final']['used'] == ('blue', 'yellow'), 'no new exertion')
    check(out['unanswered']['made'] == out['final']['made'] and
          not out['unanswered']['received'] and not out['unanswered']['used']
          and out['unanswered']['stamina'] == out['second']['stamina']-1, 'false answer')
    check(all(not t['made'] for t in out['first_cut']['cut']) and
          not out['second_cut']['cut']['made'], 'bypassed relation')
    return out


if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    def replay():
        return run(*(json.loads((root / p).read_bytes()) for p in ('life.json', 'proposal.json')),
                   onward=continuation)
    result = replay()
    check(digest(result) == digest(replay()), 'cold discrepancy')
    record = dict(prior=digest(json.loads((root / 'evidence.json').read_bytes())),
                  **{k: result[k] for k in ('continuation', 'replay', 'final')})
    target = root / 'continuation.json'
    raw = (json.dumps(record, indent=2, sort_keys=True) + '\n').encode()
    if '--write' in sys.argv:
        target.write_bytes(raw)
    else:
        check(target.read_bytes() == raw, 'continuation evidence differs')
    print(digest(record))
