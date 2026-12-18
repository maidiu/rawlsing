"""Equal first performances, equal return, different scope for acquisition."""
from copy import deepcopy

from movement import A, B
from verify import check, fork


def aperture(w, fresh, view, row):
    staged = deepcopy(fresh)

    def begin(s, v):
        a, _ = s.beat(A, B, v, None)
        _, b = s.beat(A, B, None, view('play', row['inner']))
        return [(x.words, x.delta) for x in (a, b)]

    # Identical prompts for both participants. The older Weave suffices
    # for both public gestures, independently of the ongoing relation.
    shared = view('play', row['line'], row['outer'])
    public = begin(w, shared)
    supplied = begin(staged, shared)
    check(public == supplied and w.bodies == staged.bodies and
          w.germs[A].powers() == staged.germs[A].powers(), 'unmatched first performances')

    def receive(s):
        act, _ = s.beat(A, B, view('broken'), None)
        heard = s.people[A].turns[s.tick].heard
        return dict(heard=(heard.words, heard.delta),
                    made=act.words if act else None,
                    first_use=any(k[-2:] == (3, 3) for k in s.germs[A].cuts),
                    mastered=any(k[-2:] == (3, 3) for k in s.germs[A].powers()))

    def remove(s):
        links = s.people[A].ruh.links
        old = links[:]
        links.clear()
        return old

    relation = fork(w, remove, lambda s, x: s.people[A].ruh.links.extend(x), receive)
    other = receive(staged)
    check(relation['whole']['heard'] == other['heard'] == public[1] and
          relation['whole']['made'] == public[1][0] and relation['whole']['first_use']
          and not relation['whole']['mastered'] and other == relation['cut']
          and other['made'] is None and not other['first_use'],
          'no independent aperture effect')
    return dict(public=public, supplied=supplied, link=relation, staged=other)
