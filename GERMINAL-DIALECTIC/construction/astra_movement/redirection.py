from copy import deepcopy
from movement import A, B
from verify import check, fork


def redirection(w, view):
    # Guard marks keep both of Noor's comparisons unambiguous.
    z = deepcopy(w)
    raw = view('broken', 'f lo gu hi lo dune pear hi lo ti hi k')
    probe = view('broken', 'p north north dusk ice south south n')

    def respond(s, material):
        claim, = s.people[A].claims(raw)
        start, _ = s.beat(A, B, raw, None)
        _, other = s.beat(A, B, None, view('play', material))
        resumed, _ = s.beat(A, B, view('play'), None)
        check(other.words == resumed.words, 'missed the actual change')
        return dict(start=start.words, anticipated=claim.inner,
                    answer=other.words, resumed=resumed.words)

    def later(s):
        x, _ = s.beat(A, B, probe, None)
        return x.words if x else None

    check(not w.people[A].claims(probe), 'already open')
    altered = respond(w, 'gu hi lo jade hi lo ti')
    expected = respond(z, 'gu hi jade lo ti')
    check(altered['start'] == expected['start'] and
          altered['anticipated'] == expected['anticipated'] == (2, 2) and
          altered['answer'] == ('dune', 'pear') and
          expected['answer'] == ('lo', 'dune', 'pear', 'hi'), 'reply comparison')
    check(w.bodies == z.bodies and w.germs[A].powers() == z.germs[A].powers(),
          'changed powers or stamina')
    link = fork(w, lambda s: s.people[A].ruh.links.pop(),
                lambda s, i: s.people[A].ruh.links.append(i), later)
    check(link['whole'] == ('north', 'dusk', 'ice', 'south') and
          link['cut'] == later(z) is None, 'no redirection')
    return dict(altered=altered, expected=expected, link=link,
                powers=w.germs[A].powers())
