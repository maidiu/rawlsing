from copy import deepcopy
from checks import check, cold, without
from fixture import A, F, center, view
from germ import digest
from world import World


def focal():
    w = World(A)
    w.step(A, view(pulse=('so',)))
    w.step(A, view('brass', matter=('so',)+F+('so',)))
    w.step(A, view('play', matter=('la',)+F+('la',)))
    packet = w.people[A].packet()
    proposal = dict(packet=digest(packet), take=[[3,0,2],[1,0,1]])
    v = view(place='solo')

    def reject(item):
        before = digest(w.state())
        try:
            w.step(A, v, proposal=item)
        except ValueError:
            check(digest(w.state()) == before, 'changed on rejection')
            return
        raise RuntimeError('proposal accepted')
    reject(dict(proposal, take=[[3,0,2],[9,0,1]]))
    reject(dict(proposal, take=[[3,0,2],[3,0,1]]))
    reject(dict(proposal, gate=True))
    reject(dict(proposal, take=[[3,0,3],[1,0,1]]))
    generic = deepcopy(w)
    generic.step(A, v, write='desk', substitution=F)
    exhausted = deepcopy(w)
    exhausted.step(A, v, write='desk', proposal=proposal, busy=True)
    r = w.step(A, v, write='desk', proposal=proposal)
    check(w.traces == generic.traces and w.bodies == generic.bodies and
          r.issued == F and r.sources == (3,1), 'bypass comparison')
    reject(proposal)

    def later(s):
        a = s.step(A, view(place='elsewhere', matter=('oh',)))
        return dict(bid=a.motion.target, issued=a.issued)

    effect = without(w, lambda s:center(s,A).exercise, later)
    a, b, c = later(w), later(generic), later(exhausted)
    check(a['bid'] == b['bid'] and a['issued'] == ('oh',)+F+('oh',)
          and b == c == effect['cut'] and not b['issued'], 'consequence')
    return dict(packet=packet, proposal=proposal, public=w.traces['desk'].words,
                actual=a, generic=b, failed=c, effect=effect, replay=cold(w),
                substitute=cold(generic), exhausted=cold(exhausted))
