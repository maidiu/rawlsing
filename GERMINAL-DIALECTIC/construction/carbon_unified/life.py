from checks import check, cold, fork, without
from field import A, B, C, F, begin, center, sheets, view, x, y
from fixture import N, S, pair
from germ import digest


def life():
    w = sheets()
    p = w.press
    p.covered.append(y)
    shift = begin(w, milieu=('play','bar'))
    check(shift['made'] == (x,) and shift['pending'] == (y,), 'other route')
    p.print(w, B, 2, view(place='type'))
    check(p.read(w, A, 2, view(place='bench')).issued == F, 'through Else')
    w.step(A, view('brass', 'hold', matter=('zz',)), load=15)
    w.step(C, view(pulse=('x',)), write='arm')

    def distal(s):
        r = s.step(A, view('distant'), counter='arm', busy=True)
        check(not r.issued and not r.result.made and r.motion.blocked, 'involuntary')
        return s.step(A, view('distant', matter=('xx',))).issued

    aid = fork(w, lambda s:s.traces.pop('arm'),
               lambda s,t:s.traces.update(arm=t), distal)
    distal(w)
    check(aid['whole'] and not aid['cut'] and not w.step(
        A, view('brass',matter=('xx',))).motion.via, 'local exception')

    w.arrive(N)

    def cross(s):
        return pair(s, N, A, surface='song')
    passage = without(w, lambda s:center(s,A).exercise, cross, 5)
    check(cross(w)[-1] == F and not passage['cut'][-1], 'carried forward')
    p.fixtures['new'] = 'open'
    p.covered[:] = [x,y]

    def spend(s):
        q = s.press
        r = q.operate(s, A, B, view(place='elsewhere'))
        return (r.issued, q.stock[A], len(q.sheets))

    future = without(w, lambda s:center(s,A).contacts, spend, 1)
    check(spend(w) == (('new',),5,4) and future['cut'] == ((),6,3), 'expenditure')
    p.print(w, B, 3, view(place='type'))
    check(p.read(w, N, 3, view('song','far')).issued == F, 'through the product')
    w.arrive(S)
    onward = pair(w, S, N, end=5, onset='so', surface='song')
    packet = w.people[S].packet()
    proposal = dict(packet=digest(packet), take=[[3,0,2],[1,0,1]])
    tip = w.step(S, view('song','private'), proposal=proposal)
    check(tip.issued == F, 'new exercise')
    return dict(shift=shift, aid=aid, passage=passage, future=future,
                onward=onward, proposal=proposal, tip=tip.issued, replay=cold(w))
