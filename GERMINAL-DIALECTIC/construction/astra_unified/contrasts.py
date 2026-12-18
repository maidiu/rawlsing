from checks import check, cold
from fixture import A, B, F, N, center, prior, view
from germ import digest
from world import World


def contrasts():
    w = World(A, B)
    prior(w, A, compare=True)
    prior(w, B)
    for a in ('one','two'):
        for who in (A,B):
            w.step(who, view(place='desk', pulse=(a,)))
            r = w.step(who, view(place='desk', matter=(a,)+F+(a,)))
            check(r.issued == F, 'unequal return')
    check(len(center(w,A).contacts) == 2, 'no contingency')
    offers = [w.step(who, view(place='east',matter=('other',))).issued for who in (A,B)]
    check(offers == [(),('other',)+F+('other',)], 'contingency suffices')

    def listen(live, sound):
        s = World(A,N)
        prior(s,A)
        s.step(N, view(pulse=(sound,)), write='first')
        if live:
            s.step(A, view(), read='first', write='back')
        else:
            s.step(A, view(), read='first', write='back', substitution=('zu',)+F+('zu',))
        a = s.step(N, view(), read='back')
        return dict(local=digest(s.people[N].state()), uttered=a.issued, replay=cold(s))
    live, playback, varied, fixed = [listen(live, sound) for sound in ('zu','ya')
                                     for live in (True,False)]
    check(live['local'] == playback['local'] and varied['uttered'] == F[:1]
          and not fixed['uttered'], 'privileged authorship')
    return dict(offers=offers, after_mastery=cold(w), live=live, playback=playback,
                varied=varied, fixed=fixed)
