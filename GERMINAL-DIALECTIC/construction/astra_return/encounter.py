from bridge import continuation, subsequent, M, R, PAGE, DESK, FAC, Participant


def need(value, label):
    if not value:
        raise ValueError(label)


def _issued(receipt):
    return tuple(receipt.issued) if receipt is not None else ()


def bank():
    w, original = continuation()
    sale = subsequent(w)
    need(tuple(original['calculation']) == (51, 8), 'original 51 in 8')
    need(sale['issued'] == ('5',), 'issued 5')
    need(sale['sold'] is False, 'no sale')
    need(sale['purse'] == 1800 and sale['house'] == 1200, 'purse house')
    return w


def encounter(w, *, pair=(18, 24), recording=None, visible=True, practice=True,
              saw=True):
    old = w.surfaces['shared'].marks[-1:]
    practice_words = ()
    if practice:
        w.window()
        w.lay('again', PAGE, 15, 27)
        r_first = w.turn(R, 'again', DESK, cost=3)
        r_second = w.turn(M, 'again', DESK, cost=15)
        r_third = w.turn(R, 'again', DESK, cost=8, moving=saw)
        r_fourth = w.turn(M, 'again', DESK, cost=15)
        practice_words = tuple(_issued(r) for r in
                               (r_first, r_second, r_third, r_fourth))
    w.window()
    changed = w.lay('changed', PAGE, *pair)
    start = _issued(w.turn(M, 'changed', DESK, cost=15))
    reply = ()
    if recording is None:
        reply = _issued(w.turn(R, 'changed', DESK, cost=8))
    else:
        words = old if recording == 'old' else tuple(recording)
        changed.apply(words)
        w.events.append(dict(site='changed', playback=list(words),
                             marks=list(changed.marks)))
    last = w.turn(M, 'changed', DESK, moving=visible)
    return dict(practice=practice_words, start=start, reply=reply,
                product=tuple(changed.marks), seen=tuple(last.view.beside),
                at=last.ref)


def follow(w, *, pair=(14, 10), minutes=30):
    w.window({**w.free, M: minutes})
    surface = w.lay('brief', PAGE, *pair)
    m = w.turn(M, 'brief', DESK, cost=15)
    r = w.turn(R, 'brief', DESK, cost=8)
    sold = w.piece(M, 'later-job')
    w.wait(FAC['terms']['MARIAM']['lag'])
    return dict(attempt=m.motion.target, issued=_issued(m),
                reply=_issued(r), product=tuple(surface.marks), sold=sold,
                purse=w.purses[M], house=w.house, remaining=w.free[M])
