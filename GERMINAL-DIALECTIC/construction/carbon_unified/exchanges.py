from copy import deepcopy
from checks import check, cold, without
from fixture import A, B, C, N, S, F, center, pair, prior, view
from germ import digest
from world import World


def interruption(w):
    w.step(B, view(place='west', pulse=('xx',)), write='west')
    w.step(C, view(place='west'), read='west', write='west')


def exchanges():
    out = []
    for mode in range(3):
        w = World(A, B, C, N)
        other = deepcopy(w)
        trained = prior(w, A, mode=mode, load=3)
        copied = prior(other, A, mode=mode, load=3, compare=True)
        def forms(s):
            return s.people[A].germ.paths(center(s, A))
        check(forms(w) == forms(other) and w.bodies == other.bodies and
              [r.issued for r in trained] == [r.issued for r in copied], 'mismatched powers')
        check(not pair(other, N, A, end=2)[1], 'copy initiated')
        parallel = deepcopy(w)
        def local(s):
            return [digest(s.people[n].state()) for n in (A, N)]
        delayed = pair(parallel, N, A, gap=interruption)
        expired = pair(deepcopy(w), N, A, gap=lambda s:s.advance(1))
        first = pair(w, N, A, end=2)
        tired = deepcopy(w)
        tired.bodies[N].stamina = 0
        t = tired.step(N, view(place='room'), read=A)
        check(t.motion.target == F and not t.issued and not tired.people[N].germ.seeds,
              'power by expectation')
        denied = deepcopy(w)
        denied.bodies[N].sensing = False
        before = local(denied)
        denied.step(N, view(place='room'), read=A)
        check(local(denied) == before, 'nonreceipt')
        first += pair(w, N, A, first=2, end=6)
        def restart(s):
            return pair(s, N, A, first=6, end=9)
        renewal = without(w, lambda s:center(s,N).contacts, restart)
        check(not renewal['cut'][0], 'automatic restart')
        first += restart(w)
        check(first == delayed and local(parallel) == local(w) and not expired[-1], 'gap')
        check(first[2::2] == [F[:1], F[:2], F[:1], F], 'growth')
        w.arrive(S)
        def transfer(s):
            acts = pair(s, S, N, end=4, onset='oh')
            return dict(acts=acts, bid=s.people[N].germ.history[6].motion.target)
        relation = without(w, lambda s:center(s,N).contacts, transfer, 0)
        power = without(w, lambda s:center(s,N).exercise, transfer)
        check(not relation['cut']['bid'] and power['cut']['bid']
              and not power['cut']['acts'][1], 'means and solicitation')
        reentry = deepcopy(w)
        reentry.step(N, view(place='private', pulse=('oh',)), write='voice')
        echo = reentry.step(N, view(place='private'), read='voice')
        next_acts = transfer(w)
        check(echo.issued == next_acts['acts'][1] and next_acts['acts'][2] == F[:1],
              'acquired return')
        check(next_acts['acts'][3] == first[3], 'no adjustment')
        out.append(dict(training=[r.view.matter for r in trained], live=first,
                        delayed=delayed, expired=expired, before_skill=t.motion.target,
                        renewal=renewal, relation=relation, power=power, echo=echo.issued,
                        transmitted=next_acts, replay=cold(w), private=cold(reentry),
                        copied=cold(other), interleaved=cold(parallel)))
    check(len({s['echo'] for s in out}) == 3, 'fixed form')
    return out
