from copy import deepcopy
from checks import check, cold, fork, without
from field import A, B, F, center, sheets, view, y


def independent():
    # Spend only the last two sheets in the first two transactions.
    s = sheets(stock=2)
    p = s.press
    check(not p.controls(A) and p.key == B, 'supplier remaining')
    p.operate(s, B, A, view(place='store', pulse=(y,)))
    check(p.stock[B] == 1 and p.sheets[2].supplier == B, 'own stock')

    def carry(w):
        q = w.press
        r = q.print(w, B, 2, view(place='type'))
        if not r or not r.issued:
            return ()
        a = q.read(w, A, 2, view(place='bench'))
        b = w.step(A, view(place='east', matter=('ya',)))
        return (r.issued, a.issued, a.motion.parents, a.motion.compared, b.issued)

    def take(w):
        old, w.press.key = w.press.key, A
        return old

    key = fork(s, take, lambda w,k:setattr(w.press,'key',k), carry)
    # Three productive variations in this history. Any two suffice.
    def remove(w):
        refs = center(w,B).contacts
        first = refs[:2]
        del refs[:2]
        return first
    def put(w, first):
        center(w,B).contacts[:0] = first
    redundant = deepcopy(s)
    center(redundant,B).contacts.pop(0)
    check(carry(redundant) == key['whole'], 'single deletion')
    maker = fork(s, remove, put, carry)
    reader = without(s, lambda w:center(w,A).contacts, carry, 0)
    before = deepcopy(s)
    product, used, refs, indirect, passed = carry(s)
    check(product == p.sheets[1].product and used == F and indirect and len(refs) == 2
          and passed == ('ya',)+F+('ya',), 'partial recruitment')
    check(reader['cut'][0] == product and not reader['cut'][-1] and not maker['cut']
          and not key['cut'], 'unearned continuation')
    check(not before.step(A, view(place='east', matter=('ya',))).issued, 'already executable')
    return dict(key=key, maker=maker, reader=reader, replay=cold(s))
