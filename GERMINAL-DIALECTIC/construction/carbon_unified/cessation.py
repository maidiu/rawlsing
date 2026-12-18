from copy import deepcopy
from checks import check, cold, without
from field import A, B, F, begin, center, sheets, view, x, y


def cessation():
    s = sheets()
    cue = ('play','bar')
    other = deepcopy(s)

    def trial(w):
        v = view(place='elsewhere', handles=('new',))
        return w.step(A, v).issued
    trial_cut = without(s, lambda w:center(w,A).contacts, trial)
    check(trial_cut['whole'] == ('new',) and not trial_cut['cut'], 'untried')

    other.press.covered[:] = [x, y]
    loss = begin(other, milieu=cue)
    check(not loss['made'] and loss['pending'] == (y,), 'no means')
    other.press.covered.clear()
    check(begin(other, milieu=cue)['made'] == (y,), 'frustration by itself')
    s.press.covered[:] = [y]
    shifted = begin(s, milieu=cue)
    check(shifted['made'] == (x,) and shifted['pending'] == (y,), 'shift')
    silenced = deepcopy(s)
    silenced.bodies[B].sensing = False
    check(silenced.press.print(silenced, B, 2, view(place='type')) is None, 'unavailable')
    check(not center(silenced,A).exclusions, 'automatic defense')
    s.press.print(s, B, 2, view(place='type'))
    r = s.press.read(s, A, 2, view(place='bench'))
    check(r.issued == F, 'productive reorganization')

    def release(w):
        w.press.covered.clear()
        return begin(w, milieu=cue)
    defense = without(s, lambda w:center(w,A).exclusions, release)
    s.press.covered.clear()
    plain = begin(deepcopy(s))
    check(defense['whole']['made'] == (x,) and not defense['cut']['made'] and
          not plain['made'] and len(plain['rivals']) == 2, 'selective afterlife')
    return dict(new=trial_cut, loss=loss, shifted=shifted, defense=defense, plain=plain,
                replay=cold(s), loss_only=cold(other), no_answer=cold(silenced))
