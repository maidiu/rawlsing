from copy import deepcopy
from checks import check, cold, fork, without
from fixture import A, B, F, center, prior, view
from germ import View
from world import World


def conditions():
    w = World(A, B)
    prior(w, A)
    w.step(A, view('brass', 'hold', matter=('zz',)), load=15)

    def approach(s, name='brass'):
        r = s.step(A, view(name, 'hold', matter=('oo',)))
        return dict(product=r.issued, via=r.motion.via, blocked=r.motion.blocked,
                    ongoing=r.motion.parents)

    closure = without(w, lambda s:center(s,A).gates, approach)
    check(closure['whole']['blocked'] and not closure['whole']['via']
          and closure['whole']['ongoing'] and closure['cut']['product'], 'closure')
    across = approach(deepcopy(w), 'song')
    check(across['product'] == ('oo',)+F+('oo',) and
          not approach(deepcopy(w), 'broken')['via'], 'shape')
    w.step(B, view(pulse=('x',)), write='arm')
    w.step(A, view('distant'), counter='arm')

    def exceptions(s):
        return center(s,A).gates[0].exceptions
    opened = fork(w, lambda s:exceptions(s).popitem(),
                  lambda s,t:exceptions(s).update([t]),
                  lambda s:approach(s,'distant'))
    check(opened['whole']['via'] and not opened['cut']['via']
          and not approach(deepcopy(w))['via'], 'selectivity')
    for surface,text,raw in [('linen','x',(0,2,8)), ('play','y',(2,5,14)),
                             ('print','z',(6,4,10))]:
        w.step(A, view(surface, 'new', matter=(text,), sample=raw))

    def measure(s):
        return center(s,A).measurements

    def remove(s):
        saved = measure(s)[:]
        measure(s).clear()
        return saved

    def distal(s):
        r = s.step(A, View((),(),(),sample=(1,2,15)))
        return (r.motion.via, r.motion.effort, r.result.after)

    calibration = fork(w, remove, lambda s,t:measure(s).extend(t), distal)
    check(calibration['whole'][1] == 6 and not calibration['cut'][1], 'distal')
    return dict(closure=closure, across=across, exception=opened,
                distance=calibration, replay=cold(w))
