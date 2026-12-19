from checks import check, cold, without
from fixture import A, B, C, F, center, data, prior, view
from world import World, Press

x, y, z = data['pub']


def hand(s):
    return s.press.operate(s, A, B, view(place='bench', pulse=(z,)))


def feed(s, word, name):
    p = s.press
    p.operate(s, A, B, view(place='bench', pulse=(word,)))
    i = len(p.sheets)-1
    check(p.print(s, B, i, view(place='type')).issued == (word,)+F+(word,), 'print')
    return p.read(s, A, i, view(name, 'bench'))


def sheets(reverse=False, stock=data['stock']):
    s = World(A, B, C)
    prior(s, B)
    s.press = Press(A, {A:stock, B:2}, {x:'commission', y:'open', z:'transfer'})
    if reverse:
        hand(s)
        feed(s, y, 'brass')
        feed(s, x, 'play')
    else:
        feed(s, x, 'brass')
        check(s.press.key == A and s.press.read(s, C, 0, view()) is None, 'custody')
        hand(s)
        feed(s, y, 'play')
    check(s.press.key == B and s.press.stock[A] == stock-2, 'means')
    return s


def begin(s, place='bench', milieu=('play',)):
    r = s.press.operate(s, A, B, view(place=place, milieu=milieu))
    return dict(made=r.issued, pending=r.motion.unmet, rivals=r.motion.rivals)


def press():
    s, reverse = sheets(), sheets(True)
    check(s.bodies == reverse.bodies and s.press.controls(A) == reverse.press.controls(A),
          'different endowment')
    opening = without(s, lambda w:center(w,A).contacts, begin)
    a, b = begin(s), begin(reverse)
    check(a['made'] == (y,) and b['made'] == (x,), 'same means')
    def reach(w):
        p = w.press
        p.print(w, B, 2, view(place='type'))
        return p.read(w, C, 2, view())
    check(reach(s) is not None and reach(reverse) is None, 'disposition')
    hold = sheets()
    hold.bodies[A].stamina = 0
    check(not begin(hold)['made'] and len(hold.press.sheets) == 2, 'free admission')
    return dict(opening=opening, a=a, b=b, public=cold(s), retained=cold(reverse))
